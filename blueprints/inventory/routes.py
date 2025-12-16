from flask import request, jsonify
from marshmallow import ValidationError
from . import inventory_bp
from models import db, Inventory
from schemas import inventory_schema, inventories_schema


@inventory_bp.route('/', methods=['GET'])
def get_inventory_items():
    """GET all inventory items"""
    items = Inventory.query.all()
    return jsonify(inventories_schema.dump(items)), 200


@inventory_bp.route('/<int:item_id>', methods=['GET'])
def get_inventory_item(item_id):
    """GET a single inventory item by ID"""
    item = Inventory.query.get_or_404(item_id)
    return jsonify(inventory_schema.dump(item)), 200


@inventory_bp.route('/', methods=['POST'])
def create_inventory_item():
    """CREATE a new inventory item"""
    try:
        # Validate and deserialize input
        item = inventory_schema.load(request.json)
        
        # Add to database
        db.session.add(item)
        db.session.commit()
        
        return jsonify(inventory_schema.dump(item)), 201
        
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400


@inventory_bp.route('/<int:item_id>', methods=['PUT'])
def update_inventory_item(item_id):
    """UPDATE an inventory item"""
    item = Inventory.query.get_or_404(item_id)
    
    try:
        data = request.json
        
        # Update allowed fields
        if 'name' in data:
            item.name = data['name']
        if 'price' in data:
            if data['price'] < 0:
                return jsonify({'error': 'Price must be non-negative'}), 400
            item.price = data['price']
        
        db.session.commit()
        return jsonify(inventory_schema.dump(item)), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@inventory_bp.route('/<int:item_id>', methods=['DELETE'])
def delete_inventory_item(item_id):
    """DELETE an inventory item"""
    item = Inventory.query.get_or_404(item_id)
    
    db.session.delete(item)
    db.session.commit()
    
    return jsonify({'message': 'Inventory item deleted successfully'}), 200
