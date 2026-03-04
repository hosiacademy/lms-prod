#!/usr/bin/env python
"""
Test database connection and show loaded credentials
"""
import os
import sys
from pathlib import Path
from decouple import config

# Add project to path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

print("=" * 60)
print("Testing Database Connection")
print("=" * 60)
print()

# Test loading from .env
print("Loading credentials from .env...")
db_name = config('DB_NAME', default='NOT_SET')
db_user = config('DB_USER', default='NOT_SET')
db_password = config('DB_PASSWORD', default='NOT_SET')
db_host = config('DB_HOST', default='localhost')
db_port = config('DB_PORT', default='5432')

print(f"  DB_NAME: {db_name}")
print(f"  DB_USER: {db_user}")
print(f"  DB_PASSWORD: {'*' * len(db_password) if db_password != 'NOT_SET' else 'NOT_SET'}")
print(f"  DB_HOST: {db_host}")
print(f"  DB_PORT: {db_port}")
print()

# Test AICERTs credentials
print("AICERTs credentials:")
partner_id = config('AICERTS_PARTNER_ID', default='NOT_SET')
print(f"  AICERTS_PARTNER_ID: {partner_id}")
print()

# Test database connection
print("Testing PostgreSQL connection...")
try:
    import psycopg2
    conn = psycopg2.connect(
        dbname=db_name,
        user=db_user,
        password=db_password,
        host=db_host,
        port=db_port
    )
    print("  ✓ Connection successful!")
    
    # Test query
    cursor = conn.cursor()
    cursor.execute("SELECT version();")
    version = cursor.fetchone()[0]
    print(f"  ✓ PostgreSQL version: {version[:50]}...")
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"  ✗ Connection failed: {e}")
    sys.exit(1)

print()
print("=" * 60)
print("✓ All checks passed!")
print("=" * 60)
