#!/usr/bin/env python
"""
Enroll Musi Mazando and Sam Mokoena in a Masterclass
and send welcome emails using the EmailService
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
sys.path.insert(0, '/home/tk/lms-prod/backend')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
import uuid

from apps.masterclasses.models import Masterclass
from apps.enrollments.models import ProvisionalEnrollment
from apps.payments.models import PaymentTransaction, PaymentStatus, TransactionType, PaymentProvider
from apps.users.models import User
from apps.users.services.email_service import EmailService

# ===== CONFIGURATION =====
MASTERCLASS_ID = 1  # AI+ Finance™
CURRENCY = 'USD'
MASTERCLASS_PRICE = 150  # USD price for masterclass

# Student details
STUDENTS = [
    {
        'first_name': 'Musi',
        'last_name': 'Mazando',
        'email': 'mazandotakawira01@gmail.com',  # User provided email
        'phone': '+263771234567',  # Zimbabwe number
    },
    {
        'first_name': 'Sam',
        'last_name': 'Mokoena',
        'email': 'sam@hosi.co.za',  # Existing user
        'phone': '+27711234567',  # South Africa number
    }
]


def get_or_create_user(student_data):
    """Get or create user account"""
    email = student_data['email']
    
    # First try with the exact email provided
    user = User.objects.filter(email=email).first()
    
    # If not found, try variant without "01"
    if not user and '01' in email:
        variant_email = email.replace('01@gmail.com', '@gmail.com')
        user = User.objects.filter(email=variant_email).first()
        if user:
            print(f"  ✓ Found user with variant email: {variant_email}")
    
    if user:
        print(f"  ✓ User exists: {user.name} (ID: {user.id})")
        # Update name if needed
        if not user.name or user.name == user.email:
            user.name = f"{student_data['first_name']} {student_data['last_name']}"
            user.first_name = student_data['first_name']
            user.last_name = student_data['last_name']
            user.save()
        return user, False
    
    # Create new user
    user = User.objects.create(
        username=email,
        email=email,
        first_name=student_data['first_name'],
        last_name=student_data['last_name'],
        name=f"{student_data['first_name']} {student_data['last_name']}",
        phone=student_data.get('phone', ''),
        is_active=True,
        email_verify='1',  # Verified
    )
    print(f"  ✓ User created: {user.first_name} {user.last_name} (ID: {user.id})")
    return user, True


def create_payment_transaction(user, masterclass, amount, currency):
    """Create payment transaction (sandbox - auto-success)"""
    provider_reference = f"MCLASS-{timezone.now().strftime('%Y%m%d%H%M%S')}-{str(uuid.uuid4())[:8]}"
    
    payment = PaymentTransaction.objects.create(
        user=user,
        amount=amount,
        currency=currency,
        transaction_type=TransactionType.PURCHASE,
        provider=PaymentProvider.MANUAL,  # Manual payment for now
        provider_reference=provider_reference,
        status=PaymentStatus.SUCCESSFUL,  # Auto-success in sandbox
        description=f"Masterclass Enrollment: {masterclass.title}",
        phone_number=user.phone,
        is_corporate=False,
        metadata={
            'masterclass_id': masterclass.id,
            'masterclass_title': masterclass.title,
            'enrollment_type': 'masterclass',
            'payment_method': 'manual',
            'sandbox_mode': True,
        },
        completed_at=timezone.now(),
        webhook_received=True,
        reconciled=True,
        reconciliation_date=timezone.now().date(),
    )
    
    print(f"  ✓ Payment created: {payment.amount} {payment.currency}")
    print(f"    Reference: {payment.provider_reference}")
    return payment


def create_enrollment(user, masterclass, payment):
    """Create provisional enrollment"""
    # Check for existing enrollment
    existing = ProvisionalEnrollment.objects.filter(
        user=user,
        enrollment_type='masterclass',
        metadata__masterclass_id=masterclass.id
    ).first()
    
    if existing:
        print(f"  ⚠ Enrollment already exists (ID: {existing.id})")
        return existing
    
    enrollment = ProvisionalEnrollment.objects.create(
        user=user,
        enrollment_type='masterclass',
        status='confirmed',
        payment_transaction=payment,
        prerequisites_verified=True,
        expires_at=timezone.now() + timedelta(days=365),
        metadata={
            'masterclass_id': masterclass.id,
            'masterclass_title': masterclass.title,
            'location': f'{masterclass.city}, {masterclass.country_name}' if masterclass.city else 'TBA',
            'start_date': str(masterclass.start_date),
            'price': str(masterclass.price_physical),
            'currency': masterclass.currency,
            'payment_provider': 'Manual',
            'payment_reference': payment.provider_reference,
            'enrollment_pathway': 'individual',
            'is_corporate': False,
        }
    )
    
    print(f"  ✓ Enrollment created (ID: {enrollment.id})")
    return enrollment


def send_welcome_email(user, masterclass, enrollment):
    """Send masterclass invitation using EmailService"""
    print(f"\n  Sending welcome email to {user.email}...")
    
    # Prepare masterclass details for email
    masterclass_details = {
        'title': masterclass.title,
        'start_date': masterclass.start_date.strftime('%d %B %Y') if masterclass.start_date else 'TBA',
        'end_date': masterclass.end_date.strftime('%d %B %Y') if masterclass.end_date else 'TBA',
        'duration_days': masterclass.duration_days or '3',
        'delivery_mode': 'Online' if masterclass.has_online_option else 'Physical',
        'venue_platform': masterclass.venue or 'Virtual Classroom',
        'instructor_name': 'Hosi Academy Team',
        'client_company_name': 'Self-Sponsored',
        'portal_url': 'https://www.hosiacademy.africa/',
        'certification': 'AICerts® Certified',
        'target_audience': 'Professionals & Students',
        'daily_schedule': [
            {'time': '08:30 - 09:00', 'activity': 'Arrival & Registration'},
            {'time': '09:00 - 10:30', 'activity': 'Morning Session'},
            {'time': '10:30 - 10:45', 'activity': 'Tea Break'},
            {'time': '10:45 - 13:00', 'activity': 'Practical Exercises'},
            {'time': '13:00 - 14:00', 'activity': 'Lunch Break'},
            {'time': '14:00 - 16:00', 'activity': 'Afternoon Session'},
            {'time': '16:00 - 16:30', 'activity': 'Q&A & Wrap-up'},
        ],
        'curriculum': {
            'Phase 1': 'Foundation & Fundamentals',
            'Phase 2': 'Practical Applications',
            'Phase 3': 'Advanced Concepts & Certification',
        },
    }
    
    # Add schedule text
    schedule_lines = []
    for item in masterclass_details.get('daily_schedule', []):
        schedule_lines.append(f"{item['time']}: {item['activity']}")
    masterclass_details['daily_schedule_text'] = '\n'.join(schedule_lines)
    
    # Add curriculum text
    curriculum_lines = []
    for phase, topic in masterclass_details.get('curriculum', {}).items():
        curriculum_lines.append(f"  • {phase}: {topic}")
    masterclass_details['curriculum_text'] = '\n'.join(curriculum_lines)
    
    # Create a mock enrollment object for EmailService
    class MockEnrollment:
        def __init__(self, user_obj):
            self.user = user_obj
    
    mock_enrollment = MockEnrollment(user)
    
    # Send email
    try:
        result = EmailService.send_masterclass_invitation(mock_enrollment, masterclass_details)
        if result:
            print(f"  ✓ Welcome email sent successfully!")
        else:
            print(f"  ⚠ Email service returned False")
        return result
    except Exception as e:
        print(f"  ⚠ Email failed: {str(e)}")
        return False


def main():
    """Main enrollment process"""
    print("\n" + "="*70)
    print("ENROLLING MUSI MAZANDO AND SAM MOKOENA IN MASTERCLASS")
    print("="*70 + "\n")
    
    # Get masterclass
    try:
        masterclass = Masterclass.objects.get(id=MASTERCLASS_ID)
        print(f"SELECTED MASTERCLASS:")
        print(f"  Title: {masterclass.title}")
        print(f"  Status: {masterclass.status}")
        print(f"  Location: {masterclass.city}, {masterclass.country_name}" if masterclass.city else "  Location: TBA")
        print(f"  Start Date: {masterclass.start_date.strftime('%B %d, %Y')}")
        print(f"  Price: {masterclass.currency} {masterclass.price_physical}")
        print()
    except Masterclass.DoesNotExist:
        print(f"ERROR: Masterclass ID {MASTERCLASS_ID} not found!")
        return
    
    # Enroll each student
    enrolled_users = []
    for student_data in STUDENTS:
        print(f"\n{'='*70}")
        print(f"ENROLLING: {student_data['first_name']} {student_data['last_name']}")
        print(f"  Email: {student_data['email']}")
        print(f"{'='*70}")
        
        try:
            # Step 1: Create/Get User
            print("\n1. Creating/Getting User Account...")
            user, created = get_or_create_user(student_data)
            enrolled_users.append(user)
            
            # Step 2: Create Payment Transaction
            print("\n2. Processing Payment (Sandbox - Auto Success)...")
            payment = create_payment_transaction(user, masterclass, MASTERCLASS_PRICE, CURRENCY)
            
            # Step 3: Create Enrollment
            print("\n3. Creating Enrollment Record...")
            enrollment = create_enrollment(user, masterclass, payment)
            
            # Step 4: Send Welcome Email
            print("\n4. Sending Welcome Email...")
            send_welcome_email(user, masterclass, enrollment)
            
            print(f"\n{'='*70}")
            print(f"✓ ENROLLMENT COMPLETE FOR {user.name.upper()}")
            print(f"{'='*70}")
            
        except Exception as e:
            print(f"\n  ✗ ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
    
    # Summary
    print("\n" + "="*70)
    print("ENROLLMENT SUMMARY")
    print("="*70)
    
    for user in enrolled_users:
        enrollment = ProvisionalEnrollment.objects.filter(
            user=user,
            enrollment_type='masterclass',
            metadata__masterclass_id=masterclass.id
        ).first()
        
        if enrollment:
            print(f"\n✓ {user.name}:")
            print(f"  Email: {user.email}")
            print(f"  Enrollment ID: {enrollment.id}")
            print(f"  Status: {enrollment.status}")
            print(f"  Masterclass: {masterclass.title}")
    
    print("\n" + "="*70)
    print("ALL ENROLLMENTS COMPLETE!")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()
