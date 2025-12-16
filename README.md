# API Development Service

A comprehensive Flask REST API with JWT authentication, rate limiting, caching, and full CRUD operations.

## Features

✅ **Token Authentication** (JWT with python-jose)
✅ **Rate Limiting** (Flask-Limiter)
✅ **Caching** (Flask-Caching)
✅ **Pagination** (Customer endpoint)
✅ **Many-to-Many Relationships** (Tickets ↔ Mechanics, Tickets ↔ Inventory)
✅ **Advanced Queries** (Top mechanics by tickets worked)
✅ **Complete CRUD Operations** for all resources

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables in `.env`:
```
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///api_development.db
```

3. Run the application:
```bash
python app.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### Health & Info
- `GET /` - API information
- `GET /health` - Health check

### Customers
- `GET /customers` - Get all customers (paginated & cached)
  - Query params: `page`, `per_page`
- `GET /customers/<id>` - Get customer by ID
- `POST /customers` - Create new customer
- `PUT /customers/<id>` - Update customer (requires token)
- `DELETE /customers/<id>` - Delete customer (requires token)
- `POST /customers/login` - Login (rate limited: 5 per minute)
- `GET /customers/my-tickets` - Get authenticated customer's tickets (requires token)

### Service Tickets
- `GET /service-tickets` - Get all tickets
- `GET /service-tickets/<id>` - Get ticket by ID
- `POST /service-tickets` - Create ticket (requires token)
- `PUT /service-tickets/<id>` - Update ticket (requires token)
- `DELETE /service-tickets/<id>` - Delete ticket (requires token)
- `PUT /service-tickets/<id>/edit` - Add/remove mechanics from ticket

### Mechanics
- `GET /mechanics` - Get all mechanics
- `GET /mechanics/<id>` - Get mechanic by ID
- `POST /mechanics` - Create mechanic
- `PUT /mechanics/<id>` - Update mechanic
- `DELETE /mechanics/<id>` - Delete mechanic
- `GET /mechanics/top-workers` - Get mechanics by tickets worked (cached)

### Inventory
- `GET /inventory` - Get all inventory items
- `GET /inventory/<id>` - Get item by ID
- `POST /inventory` - Create inventory item
- `PUT /inventory/<id>` - Update inventory item
- `DELETE /inventory/<id>` - Delete inventory item

## Authentication

Most endpoints that modify data require a Bearer token. To authenticate:

1. Create a customer account via `POST /customers`
2. Login via `POST /customers/login` to receive a token
3. Include the token in the Authorization header:
   ```
   Authorization: Bearer <your-token>
   ```

## Rate Limiting & Caching

**Rate Limited Endpoints:**
- `POST /customers/login` - 5 requests per minute
- All endpoints have default limits: 200/day, 50/hour

**Cached Endpoints:**
- `GET /customers` - 60 seconds (query string aware)
- `GET /mechanics/top-workers` - 120 seconds

## Database Models

### Customer
- id, name, email, password, phone, created_at
- One-to-Many with ServiceTicket

### Mechanic
- id, name, specialty, hourly_rate, created_at
- Many-to-Many with ServiceTicket

### ServiceTicket
- id, customer_id, description, status, created_at, updated_at
- Many-to-One with Customer
- Many-to-Many with Mechanic
- Many-to-Many with Inventory

### Inventory
- id, name, price, created_at
- Many-to-Many with ServiceTicket

## Testing with Postman

Import the `API_Development.postman_collection.json` file into Postman to test all endpoints.

The collection includes:
- All CRUD operations for each resource
- Authentication examples
- Rate limiting tests
- Cached endpoint tests
- Pagination examples

The token from login is automatically saved to the collection variable `auth_token` for use in protected routes.

## Project Structure

```
Api_Development/
├── app.py                          # Main application factory
├── config.py                       # Configuration settings
├── models.py                       # SQLAlchemy models
├── schemas.py                      # Marshmallow schemas
├── auth.py                         # JWT authentication utilities
├── requirements.txt                # Python dependencies
├── .env                           # Environment variables
├── API_Development.postman_collection.json  # Postman test collection
└── blueprints/                    # Application blueprints
    ├── customers/                 # Customer routes
    │   ├── __init__.py
    │   └── routes.py
    ├── service_tickets/           # Service ticket routes
    │   ├── __init__.py
    │   └── routes.py
    ├── mechanics/                 # Mechanic routes
    │   ├── __init__.py
    │   └── routes.py
    └── inventory/                 # Inventory routes
        ├── __init__.py
        └── routes.py
```

## Example Usage

### Create a customer and login:
```bash
# Create customer
curl -X POST http://localhost:5000/customers \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","email":"john@example.com","password":"password123","phone":"555-0123"}'

# Login
curl -X POST http://localhost:5000/customers/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"password123"}'
```

### Create a service ticket (requires token):
```bash
curl -X POST http://localhost:5000/service-tickets \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{"description":"Car won'\''t start","status":"Open"}'
```

### Add mechanics to a ticket:
```bash
curl -X PUT http://localhost:5000/service-tickets/1/edit \
  -H "Content-Type: application/json" \
  -d '{"add_ids":[1,2],"remove_ids":[]}'
```

## Notes

- The database is automatically created when the application starts
- Passwords are hashed using werkzeug.security
- JWT tokens expire after 24 hours
- All timestamps are in UTC
- The API uses JSON for all request/response bodies
