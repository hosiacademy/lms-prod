#!/usr/bin/env python
"""
Quick test script to verify admin system is working
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from django.contrib.auth import get_user_model
from apps.payments.models import AdminRole

User = get_user_model()

def test_admin_roles():
    print("\n" + "="*60)
    print("Testing Admin Role System")
    print("="*60 + "\n")

    # Test each admin user
    test_users = [
        ('payment_admin_test', 'payment_admin'),
        ('hr_admin_test', 'hr_admin'),
        ('executive_admin_test', 'executive_admin'),
    ]

    for username, expected_role in test_users:
        try:
            user = User.objects.get(username=username)
            roles = list(AdminRole.get_user_roles(user))

            print(f"User: {username}")
            print(f"  Email: {user.email}")
            print(f"  Expected Role: {expected_role}")
            print(f"  Actual Roles: {roles}")
            print(f"  Role Check: {'[PASS]' if expected_role in roles else '[FAIL]'}")

            # Test role-specific methods
            if expected_role == 'payment_admin':
                is_admin = AdminRole.is_payment_admin(user)
                print(f"  is_payment_admin(): {is_admin}")
            elif expected_role == 'hr_admin':
                is_admin = AdminRole.is_hr_admin(user)
                print(f"  is_hr_admin(): {is_admin}")
            elif expected_role == 'executive_admin':
                is_admin = AdminRole.is_executive_admin(user)
                print(f"  is_executive_admin(): {is_admin}")

            print()

        except User.DoesNotExist:
            print(f"[!] User {username} not found!")
            print()

    print("="*60)
    print("Admin Endpoints Available:")
    print("="*60)
    print("  GET  /api/payments/admin/payments/")
    print("  POST /api/payments/admin/payments/<id>/verify/")
    print("  GET  /api/payments/admin/hr/")
    print("  GET  /api/payments/admin/executive/analytics/")
    print("\n" + "="*60)
    print("Test Complete!")
    print("="*60 + "\n")

if __name__ == '__main__':
    test_admin_roles()
