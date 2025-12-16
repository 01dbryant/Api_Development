from flask_marshmallow import Marshmallow
from marshmallow import fields, validate
from models import Customer, Mechanic, ServiceTicket, Inventory

ma = Marshmallow()


class CustomerSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Customer
        load_instance = True
        exclude = ('password',)  # Don't expose password in general schema
    
    name = fields.String(required=True, validate=validate.Length(min=1, max=100))
    email = fields.Email(required=True)
    phone = fields.String(validate=validate.Length(max=20))


class CustomerWithPasswordSchema(ma.SQLAlchemyAutoSchema):
    """Schema for creating customers that includes password"""
    class Meta:
        model = Customer
        load_instance = True
    
    name = fields.String(required=True, validate=validate.Length(min=1, max=100))
    email = fields.Email(required=True)
    password = fields.String(required=True, validate=validate.Length(min=6), load_only=True)
    phone = fields.String(validate=validate.Length(max=20))


class LoginSchema(ma.Schema):
    """Schema for login - only email and password"""
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)


class MechanicSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Mechanic
        load_instance = True
    
    name = fields.String(required=True, validate=validate.Length(min=1, max=100))
    specialty = fields.String(validate=validate.Length(max=100))
    hourly_rate = fields.Float()


class ServiceTicketSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = ServiceTicket
        load_instance = True
        include_fk = True
    
    customer_id = fields.Integer(required=True)
    description = fields.String(required=True, validate=validate.Length(min=1))
    status = fields.String(validate=validate.Length(max=50))
    mechanics = fields.Nested(MechanicSchema, many=True, dump_only=True)
    inventory_items = fields.Nested('InventorySchema', many=True, dump_only=True)


class InventorySchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Inventory
        load_instance = True
    
    name = fields.String(required=True, validate=validate.Length(min=1, max=100))
    price = fields.Float(required=True, validate=validate.Range(min=0))


# Schema instances
customer_schema = CustomerSchema()
customers_schema = CustomerSchema(many=True)
customer_with_password_schema = CustomerWithPasswordSchema()
login_schema = LoginSchema()

mechanic_schema = MechanicSchema()
mechanics_schema = MechanicSchema(many=True)

service_ticket_schema = ServiceTicketSchema()
service_tickets_schema = ServiceTicketSchema(many=True)

inventory_schema = InventorySchema()
inventories_schema = InventorySchema(many=True)
