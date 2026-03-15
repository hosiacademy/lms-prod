#!/usr/bin/env python
"""
Test AICERTS API connectivity and credentials
"""
import os
import django
import time
import hmac
import hashlib
import requests
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

print("=" * 80)
print("AICERTS API CONFIGURATION TEST")
print("=" * 80)

# Check configuration
print("\n1. CONFIGURATION CHECK:")
print(f"   AICERTS_SECRET_KEY: {'✓ SET' if settings.AICERTS_SECRET_KEY else '✗ MISSING'}")
print(f"   AICERTS_WSTOKEN: {'✓ SET' if settings.AICERTS_WSTOKEN else '✗ MISSING'}")
print(f"   AICERTS_PARTNER_ID: {settings.AICERTS_PARTNER_ID}")
print(f"   AICERTS_SSO_BASE_URL: {settings.AICERTS_SSO_BASE_URL}")
print(f"   AICERTS_STUDENT_ROLE_ID: {settings.AICERTS_STUDENT_ROLE_ID}")

# Test HMAC signature generation
print("\n2. HMAC SIGNATURE TEST:")
try:
    timestamp = int(time.time())
    test_email = "test@example.com"
    data = f"{test_email}:{timestamp}"
    
    signature = hmac.new(
        settings.AICERTS_SECRET_KEY.encode('utf-8'),
        data.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    print(f"   ✓ HMAC signature generated successfully")
    print(f"   Data: {data}")
    print(f"   Signature (first 16 chars): {signature[:16]}...")
    print(f"   Full signature length: {len(signature)}")
except Exception as e:
    print(f"   ✗ HMAC signature failed: {e}")

# Test Moodle API connectivity
print("\n3. MOODLE API CONNECTIVITY TEST:")
try:
    # Simple test: get site info (requires valid wstoken)
    params = {
        'wstoken': settings.AICERTS_WSTOKEN,
        'wsfunction': 'core_webservice_get_site_info',
        'moodlewsrestformat': 'json'
    }
    
    print(f"   Testing API call to: {settings.AICERTS_SSO_BASE_URL}")
    response = requests.get(
        settings.AICERTS_SSO_BASE_URL,
        params=params,
        timeout=10
    )
    
    print(f"   HTTP Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        if 'errorcode' in result:
            print(f"   ✗ API Error: {result.get('errorcode')} - {result.get('message', 'Unknown error')}")
        else:
            print(f"   ✓ API Connection Successful!")
            print(f"   Site Name: {result.get('sitename', 'N/A')}")
            print(f"   Site URL: {result.get('siteurl', 'N/A')}")
            print(f"   Username: {result.get('username', 'N/A')}")
    else:
        print(f"   ✗ HTTP Error: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
        
except requests.exceptions.Timeout:
    print("   ✗ Request Timeout - API server may be down")
except requests.exceptions.ConnectionError:
    print("   ✗ Connection Error - Cannot reach AICERTS server")
except Exception as e:
    print(f"   ✗ API Test Error: {e}")

# Test user lookup (if site info was successful)
print("\n4. USER EXISTENCE CHECK (for IDs 39 and 67):")
from apps.users.models import User
test_users = [37, 39, 67]
for user_id in test_users:
    try:
        user = User.objects.get(id=user_id)
        print(f"   ID {user_id}: {user.email}")
        print(f"      AICERTS ID: {user.aicerts_user_id or 'None'}")
        print(f"      First: '{user.first_name or '(empty)'}', Last: '{user.last_name or '(empty)'}'")
    except User.DoesNotExist:
        print(f"   ID {user_id}: User not found")

print("\n" + "=" * 80)
print("RECOMMENDATIONS:")
print("=" * 80)
print("1. If HMAC test fails: Check AICERTS_SECRET_KEY in .env file")
print("2. If API connectivity fails: Check AICERTS_WSTOKEN validity")
print("3. To setup users 39 and 67: Run setup_aicerts_for_all_richards.py")
print("4. Always test with one user first before batch operations")
