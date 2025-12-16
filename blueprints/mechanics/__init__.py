from flask import Blueprint

mechanic_bp = Blueprint('mechanics', __name__, url_prefix='/mechanics')

from . import routes
