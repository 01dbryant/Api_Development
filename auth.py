from functools import wraps
from flask import request, jsonify
from jose import jwt, JWTError
from datetime import datetime, timedelta
import os


SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
ALGORITHM = 'HS256'
TOKEN_EXPIRATION_HOURS = 24


def encode_token(customer_id):
    """
    Create a JWT token for a specific customer
    
    Args:
        customer_id: The ID of the customer to create token for
        
    Returns:
        str: JWT token string
    """
    payload = {
        'customer_id': customer_id,
        'exp': datetime.utcnow() + timedelta(hours=TOKEN_EXPIRATION_HOURS),
        'iat': datetime.utcnow()
    }
    
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


def decode_token(token):
    """
    Decode and validate a JWT token
    
    Args:
        token: JWT token string
        
    Returns:
        dict: Decoded payload with customer_id
        
    Raises:
        JWTError: If token is invalid or expired
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise


def token_required(f):
    """
    Decorator to require valid JWT token for route access.
    Extracts customer_id from token and passes it to the decorated function.
    
    Usage:
        @token_required
        def my_route(customer_id):
            # customer_id is automatically provided by decorator
            pass
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        
        # Get token from Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                # Expected format: "Bearer <token>"
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({'error': 'Invalid authorization header format. Use: Bearer <token>'}), 401
        
        if not token:
            return jsonify({'error': 'Authorization token is missing'}), 401
        
        try:
            # Decode and validate token
            payload = decode_token(token)
            customer_id = payload.get('customer_id')
            
            if not customer_id:
                return jsonify({'error': 'Invalid token payload'}), 401
            
            # Pass customer_id to the decorated function
            return f(customer_id=customer_id, *args, **kwargs)
            
        except JWTError:
            return jsonify({'error': 'Invalid or expired token'}), 401
        except Exception as e:
            return jsonify({'error': f'Token validation failed: {str(e)}'}), 401
    
    return decorated_function
