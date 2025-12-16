from flask import request, jsonify
from marshmallow import ValidationError
from sqlalchemy import func, desc
from flask_caching import Cache
from . import mechanic_bp
from models import db, Mechanic, ServiceTicket, service_mechanic
from schemas import mechanic_schema, mechanics_schema

cache = Cache()


@mechanic_bp.route('/', methods=['GET'])
def get_mechanics():
    """GET all mechanics"""
    mechanics = Mechanic.query.all()
    return jsonify(mechanics_schema.dump(mechanics)), 200


@mechanic_bp.route('/<int:mechanic_id>', methods=['GET'])
def get_mechanic(mechanic_id):
    """GET a single mechanic by ID"""
    mechanic = Mechanic.query.get_or_404(mechanic_id)
    return jsonify(mechanic_schema.dump(mechanic)), 200


@mechanic_bp.route('/', methods=['POST'])
def create_mechanic():
    """CREATE a new mechanic"""
    try:
        # Validate and deserialize input
        mechanic = mechanic_schema.load(request.json)
        
        # Add to database
        db.session.add(mechanic)
        db.session.commit()
        
        return jsonify(mechanic_schema.dump(mechanic)), 201
        
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400


@mechanic_bp.route('/<int:mechanic_id>', methods=['PUT'])
def update_mechanic(mechanic_id):
    """UPDATE a mechanic"""
    mechanic = Mechanic.query.get_or_404(mechanic_id)
    
    try:
        data = request.json
        
        # Update allowed fields
        if 'name' in data:
            mechanic.name = data['name']
        if 'specialty' in data:
            mechanic.specialty = data['specialty']
        if 'hourly_rate' in data:
            mechanic.hourly_rate = data['hourly_rate']
        
        db.session.commit()
        return jsonify(mechanic_schema.dump(mechanic)), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@mechanic_bp.route('/<int:mechanic_id>', methods=['DELETE'])
def delete_mechanic(mechanic_id):
    """DELETE a mechanic"""
    mechanic = Mechanic.query.get_or_404(mechanic_id)
    
    db.session.delete(mechanic)
    db.session.commit()
    
    return jsonify({'message': 'Mechanic deleted successfully'}), 200


@mechanic_bp.route('/top-workers', methods=['GET'])
@cache.cached(timeout=120)
def get_top_mechanics():
    """
    GET mechanics ordered by number of tickets worked on (most to least)
    Returns list of mechanics with ticket count
    CACHED for 120 seconds
    """
    # Query mechanics with count of service tickets, ordered by count descending
    mechanics_with_counts = db.session.query(
        Mechanic,
        func.count(service_mechanic.c.service_ticket_id).label('ticket_count')
    ).outerjoin(
        service_mechanic, Mechanic.id == service_mechanic.c.mechanic_id
    ).group_by(
        Mechanic.id
    ).order_by(
        desc('ticket_count')
    ).all()
    
    # Format the results
    result = []
    for mechanic, ticket_count in mechanics_with_counts:
        mechanic_data = mechanic_schema.dump(mechanic)
        mechanic_data['tickets_worked'] = ticket_count
        result.append(mechanic_data)
    
    return jsonify({
        'mechanics': result,
        'total': len(result)
    }), 200
