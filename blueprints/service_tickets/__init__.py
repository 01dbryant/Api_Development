from flask import Blueprint

service_ticket_bp = Blueprint('service_tickets', __name__, url_prefix='/service-tickets')

from . import routes
