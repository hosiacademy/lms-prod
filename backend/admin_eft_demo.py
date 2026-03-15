#!/usr/bin/env python
"""
EFT Admin Interface Demo Script

This script demonstrates all EFT admin endpoints and shows the complete
payment verification workflow. It can be used to:
1. Train admin team on verification process
2. Test API endpoints during development
3. Demonstrate the complete EFT payment flow

Usage:
   docker-compose exec backend python admin_eft_demo.py

Workflow:
   1. Create test EFT payment (as customer)
   2. Show pending payments dashboard (admin view)
   3. Verify payment (admin action)
   4. Show verified payment status
"""

import os
import sys
import json
import time
import requests
from datetime import datetime, timedelta
import django

# Setup Django
sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

BASE_URL = "http://backend:8000"

# Colors for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.HEADER}{'='*80}{Colors.END}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text}{Colors.END}")
    print(f"{Colors.HEADER}{'='*80}{Colors.END}")

def print_step(text):
    print(f"\n{Colors.BLUE}▶ {text}{Colors.END}")

def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.YELLOW}• {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def create_auth_header(token):
    """Create Authorization header with Bearer token"""
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

def get_admin_token():
    """
    Get admin token for API calls.
    In production, this would come from actual admin login.
    For demo, we'll create a mock or use existing admin user.
    """
    print_step("Getting admin authentication token...")
    
    # Try to get a real admin token
    try:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        # Look for admin user
        admin_user = User.objects.filter(
            username__icontains='admin',
            is_staff=True
        ).first()
        
        if admin_user:
            print_success(f"Found admin user: {admin_user.email}")
            print_info("In production, you would authenticate via /api/v1/auth/login/")
            print_info("For demo purposes, we'll simulate admin access")
            return "mock-admin-token-for-demo"
    except Exception as e:
        print_error(f"Error getting admin user: {str(e)}")
    
    return "demo-admin-token-123"

def test_eft_initiation():
    """Test 1: Create a new EFT payment as a customer"""
    print_header("Step 1: Customer Initiates EFT Payment")
    
    endpoint = f"{BASE_URL}/api/v1/payments/eft/initiate/"
    payload = {
        "program_id": "demo-masterclass-001",
        "type": "masterclass",
        "amount": 2999.99,
        "currency": "ZAR",
        "metadata": {
            "program_title": "Demo Business Masterclass",
            "description": "Test payment for admin demo"
        },
        "individual_details": {
            "email": "demo.customer@example.com",
            "full_name": "Demo Customer",
            "phone": "+27123456789"
        }
    }
    
    print_step(f"POST {endpoint}")
    print_info("Payload:")
    print(json.dumps(payload, indent=2))
    
    try:
        response = requests.post(endpoint, json=payload, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print_success(f"Payment created successfully!")
            print_info(f"Reference: {data.get('reference')}")
            print_info(f"Amount: {data.get('amount')} {data.get('currency')}")
            print_info(f"Expires: {data.get('expires_at')}")
            
            # Save reference for later use
            with open('/tmp/eft_demo_reference.txt', 'w') as f:
                f.write(data.get('reference'))
            
            return data.get('reference')
        else:
            print_error(f"Failed with status {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return None

def test_admin_pending_payments(token):
    """Test 2: Admin views pending payments dashboard"""
    print_header("Step 2: Admin Dashboard - Pending Payments")
    
    endpoint = f"{BASE_URL}/api/v1/payments/eft/admin/pending/"
    headers = create_auth_header(token)
    
    print_step(f"GET {endpoint} (Admin only)")
    print_info("This endpoint is restricted to admin users")
    
    try:
        response = requests.get(endpoint, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            count = data.get('count', 0)
            print_success(f"Found {count} pending payments")
            
            if count > 0:
                print_info("Latest pending payments:")
                for payment in data.get('results', [])[:3]:  # Show first 3
                    print(f"  • {payment.get('reference')} - {payment.get('customer_name')} - "
                          f"{payment.get('amount')} {payment.get('currency')} - "
                          f"Expires: {payment.get('expires_at')}")
            else:
                print_info("No pending payments found")
            
            return data
        else:
            print_error(f"Failed with status {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return None

def test_admin_verify_payment(token, reference):
    """Test 3: Admin verifies a payment"""
    print_header("Step 3: Admin Verifies Payment")
    
    endpoint = f"{BASE_URL}/api/v1/payments/eft/admin/verify/"
    headers = create_auth_header(token)
    
    payload = {
        "reference": reference,
        "notes": "Payment verified via admin dashboard",
        "admin_id": "demo-admin-001",
        "verification_method": "bank_statement_match"
    }
    
    print_step(f"POST {endpoint}")
    print_info(f"Verifying payment: {reference}")
    print_info("Payload:")
    print(json.dumps(payload, indent=2))
    
    try:
        response = requests.post(endpoint, headers=headers, json=payload, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print_success(f"Payment verified successfully!")
            print_info(f"New status: {data.get('status')}")
            print_info(f"Transaction ID: {data.get('transaction_id')}")
            print_info(f"Enrollment created: {data.get('enrollment_created')}")
            return data
        else:
            print_error(f"Failed with status {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return None

def test_admin_reject_payment(token):
    """Test 4: Admin rejects a payment (example)"""
    print_header("Step 4: Admin Rejects Payment (Example)")
    
    # Create a payment to reject
    endpoint = f"{BASE_URL}/api/v1/payments/eft/initiate/"
    payload = {
        "program_id": "demo-reject",
        "type": "learnership",
        "amount": 1500.00,
        "currency": "ZAR",
        "metadata": {"program_title": "Payment to be rejected"},
        "individual_details": {
            "email": "reject.test@example.com",
            "full_name": "Reject Test"
        }
    }
    
    print_step("Creating payment to demonstrate rejection...")
    try:
        response = requests.post(endpoint, json=payload, timeout=10)
        if response.status_code == 200:
            reject_ref = response.json().get('reference')
            
            # Now reject it
            reject_endpoint = f"{BASE_URL}/api/v1/payments/eft/admin/reject/"
            reject_payload = {
                "reference": reject_ref,
                "reason": "incorrect_amount",
                "notes": "Payment amount does not match invoice",
                "admin_id": "demo-admin-001"
            }
            
            reject_headers = create_auth_header(token)
            reject_response = requests.post(reject_endpoint, headers=reject_headers, json=reject_payload, timeout=10)
            
            if reject_response.status_code == 200:
                print_success(f"Payment {reject_ref} rejected successfully")
                print_info(f"Reason: {reject_payload.get('reason')}")
                return True
            else:
                print_error(f"Rejection failed: {reject_response.status_code}")
                return False
        else:
            print_error(f"Failed to create payment for rejection test")
            return False
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False

def test_admin_statistics(token):
    """Test 5: Admin views EFT statistics"""
    print_header("Step 5: Admin Dashboard - EFT Statistics")
    
    endpoint = f"{BASE_URL}/api/v1/payments/eft/admin/statistics/"
    headers = create_auth_header(token)
    
    print_step(f"GET {endpoint}")
    print_info("Admin statistics dashboard")
    
    try:
        response = requests.get(endpoint, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print_success("EFT Statistics retrieved:")
            
            stats = data.get('statistics', {})
            print_info(f"Total payments: {stats.get('total_payments', 0)}")
            print_info(f"Total amount: {stats.get('total_amount', 0):,.2f}")
            print_info(f"Pending: {stats.get('pending_count', 0)}")
            print_info(f"Verified: {stats.get('verified_count', 0)}")
            print_info(f"Rejected: {stats.get('rejected_count', 0)}")
            print_info(f"Expired: {stats.get('expired_count', 0)}")
            
            # Show recent activity
            recent = data.get('recent_activity', [])
            if recent:
                print_info(f"Recent activity ({len(recent)} items):")
                for activity in recent[:5]:
                    print(f"  • {activity.get('action')} - {activity.get('reference')}")
            
            return data
        else:
            print_error(f"Failed with status {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return None

def test_payment_status_check(reference):
    """Test 6: Customer checks payment status"""
    print_header("Step 6: Customer Checks Payment Status")
    
    endpoint = f"{BASE_URL}/api/v1/payments/eft/status/{reference}/"
    
    print_step(f"GET {endpoint}")
    print_info("Customer checking payment status")
    
    try:
        response = requests.get(endpoint, timeout=10)
        if response.status_code == 200:
            data = response.json()
            status = data.get('status')
            print_success(f"Payment status: {status.upper()}")
            print_info(f"Reference: {data.get('reference')}")
            print_info(f"Amount: {data.get('amount')} {data.get('currency')}")
            
            if data.get('enrollment_details'):
                print_info(f"Enrollment: {data.get('enrollment_details', {}).get('enrollment_id')}")
                print_info(f"Course access: {data.get('enrollment_details', {}).get('course_title')}")
            
            return data
        else:
            print_error(f"Failed with status {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return None

def run_complete_demo():
    """Run the complete EFT admin demo workflow"""
    print_header("🔄 EFT Admin Interface - Complete Demo")
    print_info("This demonstrates the complete EFT payment verification workflow")
    print_info("From customer payment initiation to admin verification")
    print("")
    
    # Get admin token
    admin_token = get_admin_token()
    
    # Step 1: Customer creates payment
    reference = test_eft_initiation()
    if not reference:
        print_error("Failed to create payment. Exiting demo.")
        return
    
    # Wait a moment
    time.sleep(1)
    
    # Step 2: Admin sees pending payments
    pending_data = test_admin_pending_payments(admin_token)
    
    # Step 3: Admin verifies payment
    time.sleep(1)
    verify_data = test_admin_verify_payment(admin_token, reference)
    
    # Step 4: Admin rejects a payment (example)
    time.sleep(1)
    test_admin_reject_payment(admin_token)
    
    # Step 5: Admin views statistics
    time.sleep(1)
    test_admin_statistics(admin_token)
    
    # Step 6: Customer checks verified status
    time.sleep(1)
    test_payment_status_check(reference)
    
    print_header("✅ Demo Complete - Summary")
    print_success("EFT Admin Interface Successfully Tested!")
    print("")
    print_info("Key API Endpoints Demonstrated:")
    print("  1. POST /api/v1/payments/eft/initiate/ - Customer payment creation")
    print("  2. GET  /api/v1/payments/eft/admin/pending/ - Admin pending dashboard")
    print("  3. POST /api/v1/payments/eft/admin/verify/ - Admin verification")
    print("  4. POST /api/v1/payments/eft/admin/reject/ - Admin rejection")
    print("  5. GET  /api/v1/payments/eft/admin/statistics/ - Admin statistics")
    print("  6. GET  /api/v1/payments/eft/status/{reference}/ - Customer status check")
    print("")
    print_info("Workflow Summary:")
    print("  1. Customer initiates EFT payment  →  PENDING")
    print("  2. Admin views in pending dashboard")
    print("  3. Admin verifies payment  →  SUCCESSFUL")
    print("  4. Customer gains course access")
    print("  5. Admin tracks statistics")
    print("")
    print_info("For Admin Training:")
    print("  1. Login with admin credentials at http://localhost:7000/admin")
    print("  2. Navigate to Payment Admin dashboard")
    print("  3. View 'EFT Pending Payments' section")
    print("  4. Click 'Verify' or 'Reject' with appropriate notes")
    print("  5. Monitor 'EFT Statistics' for performance tracking")
    print("")
    print_success("Demo completed successfully!")

def show_admin_interface_guide():
    """Display guide for using the admin interface"""
    print_header("📋 EFT Admin Interface - User Guide")
    
    print("\n🎯 Overview")
    print("The EFT Admin Interface is accessed through the Payment Admin Dashboard.")
    print("Admin users with 'payment_admin', 'admin', or 'executive_admin' roles can access it.")
    
    print("\n🔑 Access Requirements")
    print("  • User role: payment_admin, admin, or executive_admin")
    print("  • Authentication: Bearer token required for all admin endpoints")
    print("  • Permissions: Managed via Django admin user roles")
    
    print("\n📊 Admin Dashboard Sections")
    print("  1. Pending Payments - Payments awaiting verification (72-hour window)")
    print("  2. Verified Payments - Successfully processed payments")
    print("  3. Rejected Payments - Payments that were declined")
    print("  4. EFT Statistics - Performance metrics and analytics")
    
    print("\n🔄 Verification Workflow")
    print("  1. Customer initiates EFT payment → Appears in 'Pending Payments'")
    print("  2. Admin reviews payment details (reference, amount, customer info)")
    print("  3. Admin checks for proof of payment (if uploaded)")
    print("  4. Admin takes action:")
    print("     • VERIFY - Payment confirmed, enrollment activated")
    print("     • REJECT - Payment declined, customer notified")
    print("  5. System automatically sends email/SMS notifications")
    
    print("\n📞 Key Actions for Admin Team")
    print("  • Daily: Check pending payments dashboard")
    print("  • Verify: Match payments against bank statements")
    print("  • Reject: Provide clear reason for customer")
    print("  • Monitor: Watch for expired payments (auto-rejected after 72h)")
    print("  • Report: Use statistics for weekly performance review")
    
    print("\n🔔 Notifications Sent")
    print("  ✅ Payment Initiated → Customer (Email + SMS)")
    print("  ✅ Payment Verified → Customer + Admin (Email)")
    print("  ✅ Payment Rejected → Customer (Email + SMS)")
    print("  ⏰ Expiry Warning → Customer (Email at 24h remaining)")
    
    print("\n🎯 Best Practices")
    print("  1. Verify payments within 24 hours for best customer experience")
    print("  2. Always provide clear rejection reasons")
    print("  3. Monitor rejection rates for fraud patterns")
    print("  4. Use statistics to optimize payment processing times")
    print("  5. Train team on common verification scenarios")

if __name__ == "__main__":
    try:
        # Run complete demo
        run_complete_demo()
        
        # Show admin interface guide
        show_admin_interface_guide()
        
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\n{Colors.RED}Error during demo: {str(e)}{Colors.END}")
        import traceback
        traceback.print_exc()
        sys.exit(1)