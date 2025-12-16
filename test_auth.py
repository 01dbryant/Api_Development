# Test Authentication Without Database
# This script tests the JWT encoding/decoding functionality
# Run this to verify authentication works even before installing SQLAlchemy

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from auth import encode_token, decode_token

print("=== Testing JWT Authentication ===\n")

# Test encoding
customer_id = 1
print(f"Creating token for customer_id: {customer_id}")
token = encode_token(customer_id)
print(f"✓ Token created: {token[:50]}...\n")

# Test decoding
print("Decoding token...")
try:
    payload = decode_token(token)
    print(f"✓ Token decoded successfully!")
    print(f"  Customer ID: {payload['customer_id']}")
    print(f"  Issued at: {payload['iat']}")
    print(f"  Expires: {payload['exp']}")
    print("\n✅ Authentication system working correctly!")
except Exception as e:
    print(f"✗ Error: {e}")
    print("\n❌ Authentication test failed")
