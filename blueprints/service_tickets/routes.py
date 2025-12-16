from flask import request, jsonify
from marshmallow import ValidationError
from . import service_ticket_bp
from models import db, ServiceTicket, Mechanic, Customer, Inventory
from schemas import service_ticket_schema, service_tickets_schema
from auth import token_required


@service_ticket_bp.route('/', methods=['GET'])
def get_service_tickets():
    """GET all service tickets"""
    tickets = ServiceTicket.query.all()
    return jsonify(service_tickets_schema.dump(tickets)), 200


@service_ticket_bp.route('/<int:ticket_id>', methods=['GET'])
def get_service_ticket(ticket_id):
    """GET a single service ticket by ID"""
    ticket = ServiceTicket.query.get_or_404(ticket_id)
    return jsonify(service_ticket_schema.dump(ticket)), 200


@service_ticket_bp.route('/', methods=['POST'])
@token_required
def create_service_ticket(customer_id):
    """CREATE a new service ticket (requires token)"""
    try:
        data = request.json
        
        # Ensure the ticket is created for the authenticated customer
        data['customer_id'] = customer_id
        
        # Validate customer exists
        customer = Customer.query.get(customer_id)
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404
        
        # Validate and deserialize input
        ticket = service_ticket_schema.load(data)
        
        # Add to database
        db.session.add(ticket)
        db.session.commit()
        
        return jsonify(service_ticket_schema.dump(ticket)), 201
        
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400


@service_ticket_bp.route('/<int:ticket_id>', methods=['PUT'])
@token_required
def update_service_ticket(ticket_id, customer_id):
    """UPDATE a service ticket (requires token)"""
    ticket = ServiceTicket.query.get_or_404(ticket_id)
    
    # Ensure customer owns this ticket
    if ticket.customer_id != customer_id:
        return jsonify({'error': 'Unauthorized to update this ticket'}), 403
    
    try:
        data = request.json
        
        # Update allowed fields
        if 'description' in data:
            ticket.description = data['description']
        if 'status' in data:
            ticket.status = data['status']
        
        db.session.commit()
        return jsonify(service_ticket_schema.dump(ticket)), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@service_ticket_bp.route('/<int:ticket_id>', methods=['DELETE'])
@token_required
def delete_service_ticket(ticket_id, customer_id):
    """DELETE a service ticket (requires token)"""
    ticket = ServiceTicket.query.get_or_404(ticket_id)
    
    # Ensure customer owns this ticket
    if ticket.customer_id != customer_id:
        return jsonify({'error': 'Unauthorized to delete this ticket'}), 403
    
    db.session.delete(ticket)
    db.session.commit()
    
    return jsonify({'message': 'Service ticket deleted successfully'}), 200


@service_ticket_bp.route('/<int:ticket_id>/edit', methods=['PUT'])
def update_ticket_mechanics(ticket_id):
    """
    UPDATE a service ticket to add/remove mechanics
    PUT /<int:ticket_id>/edit
    Request body: {
        "remove_ids": [1, 2],  # List of mechanic IDs to remove
        "add_ids": [3, 4]      # List of mechanic IDs to add
    }
    """
    ticket = ServiceTicket.query.get_or_404(ticket_id)
    
    try:
        data = request.json
        remove_ids = data.get('remove_ids', [])
        add_ids = data.get('add_ids', [])
        
        # Remove mechanics
        if remove_ids:
            for mechanic_id in remove_ids:
                mechanic = Mechanic.query.get(mechanic_id)
                if mechanic and mechanic in ticket.mechanics:
                    ticket.mechanics.remove(mechanic)
        
        # Add mechanics
        if add_ids:
            for mechanic_id in add_ids:
                mechanic = Mechanic.query.get(mechanic_id)
                if not mechanic:
                    return jsonify({'error': f'Mechanic with ID {mechanic_id} not found'}), 404
                if mechanic not in ticket.mechanics:
                    ticket.mechanics.append(mechanic)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Mechanics updated successfully',
            'ticket': service_ticket_schema.dump(ticket)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@service_ticket_bp.route('/<int:ticket_id>/add-part', methods=['POST'])
def add_part_to_ticket(ticket_id):
    """
    Add a single inventory part to an existing service ticket
    POST /<int:ticket_id>/add-part
    Request body: {
        "inventory_id": 5
    }
    """
    ticket = ServiceTicket.query.get_or_404(ticket_id)
    
    try:
        data = request.json
        inventory_id = data.get('inventory_id')
        
        if not inventory_id:
            return jsonify({'error': 'inventory_id is required'}), 400
        
        # Find the inventory item
        inventory_item = Inventory.query.get(inventory_id)
        if not inventory_item:
            return jsonify({'error': f'Inventory item with ID {inventory_id} not found'}), 404
        
        # Check if part is already added
        if inventory_item in ticket.inventory_items:
            return jsonify({'error': 'Part already added to this ticket'}), 400
        
        # Add the part to the ticket
        ticket.inventory_items.append(inventory_item)
        db.session.commit()
        
        return jsonify({
            'message': 'Part added successfully',
            'ticket': service_ticket_schema.dump(ticket)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
