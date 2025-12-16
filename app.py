from flask import Flask, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache
from config import Config
from models import db
from schemas import ma

# Initialize extensions
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

cache = Cache()


def create_app(config_class=Config):
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions with app
    db.init_app(app)
    ma.init_app(app)
    limiter.init_app(app)
    cache.init_app(app)
    
    # Register blueprints
    from blueprints.customers import customer_bp
    from blueprints.service_tickets import service_ticket_bp
    from blueprints.mechanics import mechanic_bp
    from blueprints.inventory import inventory_bp
    
    app.register_blueprint(customer_bp)
    app.register_blueprint(service_ticket_bp)
    app.register_blueprint(mechanic_bp)
    app.register_blueprint(inventory_bp)
    
    # Initialize limiter and cache with blueprint routes
    from blueprints.customers.routes import limiter as customer_limiter, cache as customer_cache
    from blueprints.mechanics.routes import cache as mechanic_cache
    
    customer_limiter.init_app(app)
    customer_cache.init_app(app)
    mechanic_cache.init_app(app)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    # Root route
    @app.route('/')
    def index():
        return jsonify({
            'message': 'Welcome to the API Development Service',
            'version': '1.0',
            'endpoints': {
                'customers': '/customers',
                'login': '/customers/login',
                'my_tickets': '/customers/my-tickets',
                'service_tickets': '/service-tickets',
                'mechanics': '/mechanics',
                'top_mechanics': '/mechanics/top-workers',
                'inventory': '/inventory'
            }
        }), 200
    
    # Health check route
    @app.route('/health')
    def health():
        return jsonify({'status': 'healthy'}), 200
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
