from flask import request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from marshmallow import ValidationError
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache
from . import customer_bp
from models import db, Customer, ServiceTicket
from schemas import (customer_schema, customers_schema, customer_with_password_schema, 
                     login_schema, service_tickets_schema)
from auth import encode_token, token_required

# Create limiter and cache instances for this blueprint
limiter = Limiter(key_func=get_remote_address)
cache = Cache()


@customer_bp.route('/', methods=['GET'])
@cache.cached(timeout=60, query_string=True)
def get_customers():
    """
    GET all customers with pagination support
    Query params: page (default=1), per_page (default=10)
    CACHED for 60 seconds
    """
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    # Validate pagination parameters
    if page < 1:
        return jsonify({'error': 'Page must be >= 1'}), 400
    if per_page < 1 or per_page > 100:
        return jsonify({'error': 'Per page must be between 1 and 100'}), 400
    
    # Paginate results
    pagination = Customer.query.paginate(page=page, per_page=per_page, error_out=False)
    
    result = {
        'customers': customers_schema.dump(pagination.items),
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total_pages': pagination.pages,
            'total_items': pagination.total,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev
        }
    }
    
    return jsonify(result), 200


@customer_bp.route('/<int:customer_id>', methods=['GET'])
def get_customer(customer_id):
    """GET a single customer by ID"""
    customer = Customer.query.get_or_404(customer_id)
    return jsonify(customer_schema.dump(customer)), 200


@customer_bp.route('/', methods=['POST'])
def create_customer():
    """CREATE a new customer"""
    try:
        # Validate and deserialize input
        customer_data = customer_with_password_schema.load(request.json)
        
        # Check if email already exists
        if Customer.query.filter_by(email=customer_data.email).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Hash password
        customer_data.password = generate_password_hash(customer_data.password)
        
        # Add to database
        db.session.add(customer_data)
        db.session.commit()
        
        return jsonify(customer_schema.dump(customer_data)), 201
        
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400


@customer_bp.route('/<int:customer_id>', methods=['PUT'])
@token_required
def update_customer(customer_id, customer_id_from_token):
    """UPDATE a customer (requires token)"""
    customer = Customer.query.get_or_404(customer_id)
    
    # Ensure customer can only update their own info
    if customer.id != customer_id_from_token:
        return jsonify({'error': 'Unauthorized to update this customer'}), 403
    
    try:
        data = request.json
        
        # Don't allow password updates through this route
        if 'password' in data:
            del data['password']
        
        # Update allowed fields
        if 'name' in data:
            customer.name = data['name']
        if 'phone' in data:
            customer.phone = data['phone']
        if 'email' in data:
            # Check if new email is already taken by another customer
            existing = Customer.query.filter_by(email=data['email']).first()
            if existing and existing.id != customer_id:
                return jsonify({'error': 'Email already in use'}), 400
            customer.email = data['email']
        
        db.session.commit()
        return jsonify(customer_schema.dump(customer)), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@customer_bp.route('/<int:customer_id>', methods=['DELETE'])
@token_required
def delete_customer(customer_id, customer_id_from_token):
    """DELETE a customer (requires token)"""
    customer = Customer.query.get_or_404(customer_id)
    
    # Ensure customer can only delete their own account
    if customer.id != customer_id_from_token:
        return jsonify({'error': 'Unauthorized to delete this customer'}), 403
    
    db.session.delete(customer)
    db.session.commit()
    
    return jsonify({'message': 'Customer deleted successfully'}), 200


@customer_bp.route('/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    """
    POST /login - Authenticate a customer and return JWT token
    Request body: {"email": "user@example.com", "password": "password123"}
    RATE LIMITED: 5 attempts per minute
    """
    try:
        # Validate input using login_schema
        credentials = login_schema.load(request.json)
        
        # Find customer by email
        customer = Customer.query.filter_by(email=credentials['email']).first()
        
        if not customer:
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Verify password
        if not check_password_hash(customer.password, credentials['password']):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Generate token using encode_token function
        token = encode_token(customer.id)
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'customer_id': customer.id,
            'customer_name': customer.name
        }), 200
        
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400


@customer_bp.route('/my-tickets', methods=['GET'])
@token_required
def get_my_tickets(customer_id):
    """
    GET /my-tickets - Get all service tickets for the authenticated customer
    Requires Bearer Token authorization
    The customer_id is automatically extracted from the token by @token_required
    """
    # Query service tickets for this customer
    tickets = ServiceTicket.query.filter_by(customer_id=customer_id).all()
    
    return jsonify({
        'customer_id': customer_id,
        'ticket_count': len(tickets),
        'tickets': service_tickets_schema.dump(tickets)
    }), 200
