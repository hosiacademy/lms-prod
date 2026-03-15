#!/usr/bin/env python
"""
Test EFT Payment Notification Flow

This script tests the complete EFT payment notification system:
1. EFT Initiated (Email + SMS)
2. EFT Verified (Email + SMS)
3. EFT Rejected (Email + SMS)

Usage:
    python test_eft_notifications.py

Requirements:
    - Django environment configured
    - Celery worker running
    - Email/SMS credentials in .env
"""

import os
import sys
import django

# Setup Django environment
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from apps.payments.models import PaymentTransaction, PaymentStatus, PaymentMethod
from apps.users.models import User
from apps.payments.tasks import (
    send_eft_initiated_email,
    send_eft_initiated_sms,
    send_eft_verified_email,
    send_eft_verified_sms,
    send_eft_rejected_email,
    send_eft_rejected_sms,
    send_eft_notifications,
)


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text):
    """Print formatted header"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(60)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}\n")


def print_success(text):
    """Print success message"""
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")


def print_error(text):
    """Print error message"""
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def print_info(text):
    """Print info message"""
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")


def print_warning(text):
    """Print warning message"""
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")


def create_test_user():
    """Create or get test user"""
    email = 'test.eft@example.com'
    user, created = User.objects.get_or_create(
        email=email,
        defaults={
            'username': email,
            'first_name': 'Test',
            'last_name': 'EFT User',
            'phone': '+27123456789',
        }
    )
    if created:
        print_success(f"Created test user: {email}")
    else:
        print_info(f"Using existing user: {email}")
    return user


def create_test_transaction(user, status=PaymentStatus.PENDING):
    """Create test payment transaction"""
    transaction = PaymentTransaction.objects.create(
        user=user,
        amount=1500.00,
        currency='ZAR',
        country='ZA',
        provider='eft',
        provider_reference=f'EFT-TEST-{timezone.now().strftime("%Y%m%d-%H%M%S")}',
        transaction_type='PURCHASE',
        status=status,
        description='Test EFT Payment for Learnership',
        metadata={
            'program_id': '123',
            'program_type': 'learnership',
            'program_title': 'Advanced Business Management Learnership',
            'payment_flow': 'asynchronous',
            'verification_method': 'manual',
        },
        individual_name='Test EFT User',
        individual_email=user.email,
        individual_phone=user.phone,
    )
    print_success(f"Created test transaction: {transaction.provider_reference}")
    return transaction


def test_eft_initiated_notifications():
    """Test EFT initiated notifications (Email + SMS)"""
    print_header("TEST 1: EFT INITIATED NOTIFICATIONS")
    
    # Create test user and transaction
    user = create_test_user()
    transaction = create_test_transaction(user, PaymentStatus.PENDING)
    
    print_info(f"Transaction ID: {transaction.id}")
    print_info(f"Reference: {transaction.provider_reference}")
    print_info(f"Amount: {transaction.amount} {transaction.currency}")
    
    # Test email notification
    print("\n[1/2] Testing Email Notification...")
    try:
        result = send_eft_initiated_email(transaction.id)
        if result.get('success'):
            print_success(f"Email sent to: {result.get('email')}")
        else:
            print_error(f"Email failed: {result.get('error')}")
    except Exception as e:
        print_error(f"Email error: {str(e)}")
    
    # Test SMS notification
    print("\n[2/2] Testing SMS Notification...")
    try:
        result = send_eft_initiated_sms(transaction.id)
        if result.get('success'):
            print_success(f"SMS sent to: {result.get('phone')}")
        else:
            print_warning(f"SMS skipped: {result.get('error')}")
    except Exception as e:
        print_error(f"SMS error: {str(e)}")
    
    # Test combined notification task
    print("\n[3/3] Testing Combined Notification Task (Async)...")
    try:
        send_eft_notifications(transaction.id, 'initiated')
        print_success("Combined notification task queued successfully")
    except Exception as e:
        print_error(f"Combined task error: {str(e)}")
    
    return transaction


def test_eft_verified_notifications(transaction):
    """Test EFT verified notifications (Email + SMS)"""
    print_header("TEST 2: EFT VERIFIED NOTIFICATIONS")
    
    # Update transaction status to successful
    transaction.status = PaymentStatus.SUCCESSFUL
    transaction.completed_at = timezone.now()
    transaction.save(update_fields=['status', 'completed_at'])
    
    print_info(f"Transaction status updated to: {transaction.status}")
    
    # Test email notification
    print("\n[1/2] Testing Verified Email Notification...")
    try:
        result = send_eft_verified_email(transaction.id)
        if result.get('success'):
            print_success(f"Verified email sent to: {result.get('email')}")
        else:
            print_error(f"Verified email failed: {result.get('error')}")
    except Exception as e:
        print_error(f"Verified email error: {str(e)}")
    
    # Test SMS notification
    print("\n[2/2] Testing Verified SMS Notification...")
    try:
        result = send_eft_verified_sms(transaction.id)
        if result.get('success'):
            print_success(f"Verified SMS sent to: {result.get('phone')}")
        else:
            print_warning(f"Verified SMS skipped: {result.get('error')}")
    except Exception as e:
        print_error(f"Verified SMS error: {str(e)}")
    
    # Test combined notification task
    print("\n[3/3] Testing Combined Verified Notification Task (Async)...")
    try:
        send_eft_notifications(transaction.id, 'verified')
        print_success("Combined verified notification task queued successfully")
    except Exception as e:
        print_error(f"Combined verified task error: {str(e)}")


def test_eft_rejected_notifications(transaction):
    """Test EFT rejected notifications (Email + SMS)"""
    print_header("TEST 3: EFT REJECTED NOTIFICATIONS")
    
    # Update transaction status to failed
    transaction.status = PaymentStatus.FAILED
    transaction.save(update_fields=['status'])
    
    rejection_reason = "Amount mismatch: Expected R1500.00, received R1400.00"
    print_info(f"Transaction status updated to: {transaction.status}")
    print_info(f"Rejection reason: {rejection_reason}")
    
    # Test email notification
    print("\n[1/2] Testing Rejected Email Notification...")
    try:
        result = send_eft_rejected_email(transaction.id, rejection_reason)
        if result.get('success'):
            print_success(f"Rejected email sent to: {result.get('email')}")
        else:
            print_error(f"Rejected email failed: {result.get('error')}")
    except Exception as e:
        print_error(f"Rejected email error: {str(e)}")
    
    # Test SMS notification
    print("\n[2/2] Testing Rejected SMS Notification...")
    try:
        result = send_eft_rejected_sms(transaction.id, rejection_reason)
        if result.get('success'):
            print_success(f"Rejected SMS sent to: {result.get('phone')}")
        else:
            print_warning(f"Rejected SMS skipped: {result.get('error')}")
    except Exception as e:
        print_error(f"Rejected SMS error: {str(e)}")
    
    # Test combined notification task
    print("\n[3/3] Testing Combined Rejected Notification Task (Async)...")
    try:
        send_eft_notifications(transaction.id, 'rejected', rejection_reason)
        print_success("Combined rejected notification task queued successfully")
    except Exception as e:
        print_error(f"Combined rejected task error: {str(e)}")


def test_email_templates():
    """Test email template rendering"""
    print_header("TEST 4: EMAIL TEMPLATE RENDERING")
    
    from django.template.loader import render_to_string
    from django.utils.html import strip_tags
    
    # Test EFT initiated template
    print("\n[1/3] Testing eft_initiated.html template...")
    try:
        context = {
            'user_name': 'Test User',
            'reference': 'EFT-TEST-20260314-000001',
            'amount': 1500.00,
            'currency': 'ZAR',
            'bank_details': {
                'bank_name': 'FNB Business',
                'account_number': '123456789',
                'account_name': 'HosiTech LMS (Pty) Ltd',
                'branch_code': '250655',
                'account_type': 'Current Account',
                'reference': 'EFT-TEST-20260314-000001',
            },
            'program_type': 'learnership',
            'program_title': 'Advanced Business Management',
            'expires_at': timezone.now() + timedelta(hours=72),
            'support_email': 'support@hosiacademy.africa',
            'support_phone': '+27 11 234 5678',
        }
        
        html_content = render_to_string('notifications/emails/eft_initiated.html', context)
        text_content = strip_tags(html_content)
        
        print_success("eft_initiated.html rendered successfully")
        print_info(f"HTML size: {len(html_content)} bytes")
        print_info(f"Text size: {len(text_content)} bytes")
        
    except Exception as e:
        print_error(f"Template rendering failed: {str(e)}")
    
    # Test EFT verified template
    print("\n[2/3] Testing eft_verified.html template...")
    try:
        context = {
            'user_name': 'Test User',
            'reference': 'EFT-TEST-20260314-000001',
            'amount': 1500.00,
            'currency': 'ZAR',
            'verified_at': timezone.now(),
            'program_type': 'learnership',
            'program_title': 'Advanced Business Management',
            'support_email': 'support@hosiacademy.africa',
        }
        
        html_content = render_to_string('notifications/emails/eft_verified.html', context)
        text_content = strip_tags(html_content)
        
        print_success("eft_verified.html rendered successfully")
        print_info(f"HTML size: {len(html_content)} bytes")
        
    except Exception as e:
        print_error(f"Template rendering failed: {str(e)}")
    
    # Test EFT rejected template
    print("\n[3/3] Testing eft_rejected.html template...")
    try:
        context = {
            'user_name': 'Test User',
            'reference': 'EFT-TEST-20260314-000001',
            'amount': 1500.00,
            'currency': 'ZAR',
            'rejection_reason': 'Amount mismatch: Expected R1500.00, received R1400.00',
            'support_email': 'support@hosiacademy.africa',
            'support_phone': '+27 11 234 5678',
        }
        
        html_content = render_to_string('notifications/emails/eft_rejected.html', context)
        text_content = strip_tags(html_content)
        
        print_success("eft_rejected.html rendered successfully")
        print_info(f"HTML size: {len(html_content)} bytes")
        
    except Exception as e:
        print_error(f"Template rendering failed: {str(e)}")


def check_configuration():
    """Check email and SMS configuration"""
    print_header("CONFIGURATION CHECK")
    
    # Check email configuration
    print("\n[1/3] Checking Email Configuration...")
    if hasattr(settings, 'EMAIL_HOST') and settings.EMAIL_HOST:
        print_success(f"Email Host: {settings.EMAIL_HOST}")
    else:
        print_warning("Email host not configured")
    
    if hasattr(settings, 'DEFAULT_FROM_EMAIL') and settings.DEFAULT_FROM_EMAIL:
        print_success(f"From Email: {settings.DEFAULT_FROM_EMAIL}")
    else:
        print_warning("From email not configured")
    
    # Check SMS configuration
    print("\n[2/3] Checking SMS/Twilio Configuration...")
    twilio_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', None)
    twilio_token = getattr(settings, 'TWILIO_AUTH_TOKEN', None)
    twilio_number = getattr(settings, 'TWILIO_WHATSAPP_NUMBER', None)
    
    if twilio_sid and twilio_token:
        print_success(f"Twilio Account SID: {twilio_sid[:10]}...")
        print_success(f"Twilio Auth Token: {'*' * 10}")
        if twilio_number:
            print_success(f"Twilio Number: {twilio_number}")
        else:
            print_warning("Twilio phone number not configured")
    else:
        print_warning("Twilio credentials not configured - SMS disabled")
    
    # Check company bank details
    print("\n[3/3] Checking Company Bank Details...")
    bank_name = getattr(settings, 'COMPANY_BANK_NAME', None)
    account_number = getattr(settings, 'COMPANY_ACCOUNT_NUMBER', None)
    account_name = getattr(settings, 'COMPANY_ACCOUNT_NAME', None)
    
    if bank_name and account_number and account_name:
        print_success(f"Bank: {bank_name}")
        print_success(f"Account: {account_name}")
        print_info(f"Account Number: ***{account_number[-3:]}")
    else:
        print_warning("Company bank details not fully configured")


def cleanup_test_data():
    """Clean up test data"""
    print_header("CLEANUP")
    
    # Delete test transactions
    deleted, _ = PaymentTransaction.objects.filter(
        provider_reference__startswith='EFT-TEST-'
    ).delete()
    print_info(f"Deleted {deleted} test transactions")
    
    # Delete test user
    deleted, _ = User.objects.filter(email='test.eft@example.com').delete()
    print_info(f"Deleted test user")
    
    print_success("Cleanup completed")


def main():
    """Main test runner"""
    print_header("EFT PAYMENT NOTIFICATION FLOW TEST")
    print_info("Testing EFT payment notification system")
    print_info(f"Environment: {os.environ.get('DJANGO_SETTINGS_MODULE')}")
    print_info(f"Time: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check configuration first
    check_configuration()
    
    # Test email templates
    test_email_templates()
    
    # Test initiated notifications
    transaction = test_eft_initiated_notifications()
    
    # Test verified notifications
    test_eft_verified_notifications(transaction)
    
    # Test rejected notifications
    test_eft_rejected_notifications(transaction)
    
    # Cleanup
    cleanup_test_data()
    
    print_header("TEST SUMMARY")
    print_success("All EFT notification tests completed!")
    print_info("Check your email inbox and SMS for test messages")
    print_warning("Note: SMS will only be sent if Twilio is configured")
    
    print("\n" + "="*60)
    print("Next Steps:")
    print("1. Check email inbox for test notifications")
    print("2. Verify email content and formatting")
    print("3. Check SMS messages (if Twilio configured)")
    print("4. Review Celery worker logs for async task execution")
    print("="*60 + "\n")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.WARNING}Test interrupted by user{Colors.ENDC}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n{Colors.FAIL}Test failed with error: {str(e)}{Colors.ENDC}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)
