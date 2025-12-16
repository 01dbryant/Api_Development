from flask import Blueprint

customer_bp = Blueprint('customers', __name__, url_prefix='/customers')

from . import routes
