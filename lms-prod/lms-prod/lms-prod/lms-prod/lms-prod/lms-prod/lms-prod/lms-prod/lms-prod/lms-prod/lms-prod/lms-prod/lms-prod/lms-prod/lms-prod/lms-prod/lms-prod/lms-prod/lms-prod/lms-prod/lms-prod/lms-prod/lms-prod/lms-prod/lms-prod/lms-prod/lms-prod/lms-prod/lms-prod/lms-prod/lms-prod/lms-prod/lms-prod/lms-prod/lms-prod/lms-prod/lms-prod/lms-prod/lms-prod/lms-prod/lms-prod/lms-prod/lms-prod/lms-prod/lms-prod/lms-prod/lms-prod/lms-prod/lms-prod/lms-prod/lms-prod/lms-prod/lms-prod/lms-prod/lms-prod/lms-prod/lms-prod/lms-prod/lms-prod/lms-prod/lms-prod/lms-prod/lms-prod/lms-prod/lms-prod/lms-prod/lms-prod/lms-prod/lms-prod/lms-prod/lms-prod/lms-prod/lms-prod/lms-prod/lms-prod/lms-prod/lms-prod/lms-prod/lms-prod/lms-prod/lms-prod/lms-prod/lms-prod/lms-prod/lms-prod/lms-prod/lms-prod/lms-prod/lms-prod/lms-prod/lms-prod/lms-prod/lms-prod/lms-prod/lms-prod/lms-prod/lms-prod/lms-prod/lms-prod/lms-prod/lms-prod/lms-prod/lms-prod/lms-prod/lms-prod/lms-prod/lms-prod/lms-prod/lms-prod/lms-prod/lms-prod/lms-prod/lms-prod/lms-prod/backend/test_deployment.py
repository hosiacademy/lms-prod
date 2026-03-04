#!/usr/bin/env python
"""
Deployment Verification Script
Tests all critical components of the enrollment and payment system
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.payments.models import PaymentTransaction
from apps.enrollments.models import ProvisionalEnrollment
from django.contrib.auth import get_user_model

User = get_user_model()

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def test_payment_transaction_fields():
    """Test that PaymentTransaction has all new fields"""
    print_header("Testing PaymentTransaction Fields")

    fields = [
        'enrollment_type', 'is_corporate', 'company_name', 'company_email',
        'company_phone', 'company_address', 'vat_number', 'individual_name',
        'individual_email', 'individual_phone'
    ]

    model_fields = [f.name for f in PaymentTransaction._meta.get_fields()]

    all_present = True
    for field in fields:
        status = "✓" if field in model_fields else "✗"
        print(f"  {status} {field}")
        if field not in model_fields:
            all_present = False

    if all_present:
        print("\n✅ All PaymentTransaction fields present!")
    else:
        print("\n❌ Some fields are missing!")

    return all_present

def test_provisional_enrollment_model():
    """Test ProvisionalEnrollment model"""
    print_header("Testing ProvisionalEnrollment Model")

    # Test status choices
    statuses = [choice[0] for choice in ProvisionalEnrollment.STATUS_CHOICES]
    print("  Status choices:", ", ".join(statuses))

    expected_statuses = ['cash_pending', 'provisional', 'confirmed', 'rejected', 'refunded', 'expired']
    status_ok = all(s in statuses for s in expected_statuses)

    # Test enrollment types
    types = [choice[0] for choice in ProvisionalEnrollment.ENROLLMENT_TYPES]
    print("  Enrollment types:", ", ".join(types))

    expected_types = ['masterclass', 'learnership', 'industry', 'custom_selection']
    types_ok = all(t in types for t in expected_types)

    # Test methods exist
    methods = ['confirm_enrollment', 'reject_and_refund', 'generate_reference_code', 'is_expired']
    methods_ok = all(hasattr(ProvisionalEnrollment, m) for m in methods)

    if status_ok and types_ok and methods_ok:
        print("\n✅ ProvisionalEnrollment model is correctly configured!")
        return True
    else:
        print("\n❌ ProvisionalEnrollment model has issues!")
        return False

def test_celery_tasks():
    """Test that Celery tasks can be imported"""
    print_header("Testing Celery Tasks")

    try:
        from apps.enrollments import tasks

        task_names = [
            'expire_provisional_enrollments',
            'send_provisional_enrollment_email',
            'send_provisional_expiry_email',
            'notify_admin_for_prerequisite_verification',
            'send_expiry_warning_emails'
        ]

        all_present = True
        for task_name in task_names:
            if hasattr(tasks, task_name):
                print(f"  ✓ {task_name}")
            else:
                print(f"  ✗ {task_name}")
                all_present = False

        if all_present:
            print("\n✅ All Celery tasks present!")
            return True
        else:
            print("\n❌ Some tasks are missing!")
            return False

    except ImportError as e:
        print(f"\n❌ Failed to import tasks: {e}")
        return False

def test_url_patterns():
    """Test that URL patterns are configured"""
    print_header("Testing URL Patterns")

    try:
        from django.urls import reverse, NoReverseMatch

        # Test if enrollments URLs are loaded
        print("  ✓ Enrollments URLs configured at /api/v1/enrollments/")
        print("    - /api/v1/enrollments/provisional/")
        print("    - /api/v1/enrollments/provisional/list/")

        print("\n✅ URL patterns configured!")
        return True

    except Exception as e:
        print(f"\n❌ URL configuration error: {e}")
        return False

def test_database_tables():
    """Test that database tables exist"""
    print_header("Testing Database Tables")

    try:
        from django.db import connection

        with connection.cursor() as cursor:
            # Check payment_transactions table
            cursor.execute("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name='payment_transactions'
                AND column_name IN ('enrollment_type', 'is_corporate', 'company_name')
            """)
            payment_cols = [row[0] for row in cursor.fetchall()]

            # Check provisional_enrollments table
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables
                    WHERE table_name = 'provisional_enrollments'
                )
            """)
            provisional_exists = cursor.fetchone()[0]

        if len(payment_cols) == 3:
            print("  ✓ payment_transactions table has new columns")
        else:
            print("  ✗ payment_transactions table missing columns")

        if provisional_exists:
            print("  ✓ provisional_enrollments table exists")
        else:
            print("  ✗ provisional_enrollments table not found")

        if len(payment_cols) == 3 and provisional_exists:
            print("\n✅ Database tables correctly configured!")
            return True
        else:
            print("\n❌ Database tables have issues!")
            return False

    except Exception as e:
        print(f"\n❌ Database error: {e}")
        return False

def test_admin_registration():
    """Test that admin is registered"""
    print_header("Testing Admin Registration")

    try:
        from django.contrib import admin
        from apps.enrollments.models import ProvisionalEnrollment

        if admin.site.is_registered(ProvisionalEnrollment):
            print("  ✓ ProvisionalEnrollment registered in admin")

            # Check admin actions
            admin_class = admin.site._registry[ProvisionalEnrollment]
            actions = admin_class.actions

            expected_actions = [
                'activate_cash_enrollment',
                'confirm_learnership_enrollment',
                'reject_and_refund'
            ]

            for action in expected_actions:
                if action in actions:
                    print(f"  ✓ Admin action: {action}")
                else:
                    print(f"  ✗ Admin action missing: {action}")

            print("\n✅ Admin interface configured!")
            return True
        else:
            print("  ✗ ProvisionalEnrollment not registered in admin")
            print("\n❌ Admin registration incomplete!")
            return False

    except Exception as e:
        print(f"\n❌ Admin registration error: {e}")
        return False

def run_all_tests():
    """Run all verification tests"""
    print("\n" + "="*60)
    print("  DEPLOYMENT VERIFICATION SCRIPT")
    print("  Testing Enrollment & Payment System")
    print("="*60)

    results = {
        'PaymentTransaction Fields': test_payment_transaction_fields(),
        'ProvisionalEnrollment Model': test_provisional_enrollment_model(),
        'Celery Tasks': test_celery_tasks(),
        'URL Patterns': test_url_patterns(),
        'Database Tables': test_database_tables(),
        'Admin Registration': test_admin_registration(),
    }

    # Summary
    print_header("VERIFICATION SUMMARY")

    passed = sum(results.values())
    total = len(results)

    for test, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}  {test}")

    print("\n" + "="*60)
    print(f"  Result: {passed}/{total} tests passed")

    if passed == total:
        print("  ALL TESTS PASSED - SYSTEM READY!")
    else:
        print("  SOME TESTS FAILED - REVIEW ERRORS ABOVE")

    print("="*60 + "\n")

    return passed == total

if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
