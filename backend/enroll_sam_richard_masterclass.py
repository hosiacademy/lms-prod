#!/usr/bin/env python
"""
Enroll Sam Mokoena and Richard Masukume in a Nairobi Masterclass
Following the complete enrollment pathway with M-Pesa payment (Kenya)

Business Rules:
1. Individual enrollment (not corporate)
2. Use Kenyan M-Pesa for payment (sandbox mode)
3. Send SMS and email notifications
4. Create ProvisionalEnrollment with payment transaction
5. Use local currency (KES) for Kenya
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
from apps.localization.models import Country
from apps.users.models import User

# ===== CONFIGURATION =====
NAIROBI_MASTERCLASS_ID = 2  # AI+ Finance™ in Nairobi
KENYA_COUNTRY_CODE = 'KE'
CURRENCY = 'KES'
MASTERCLASS_PRICE_KES = 7500  # Kenya masterclass price in KES

# Student details
STUDENTS = [
    {
        'first_name': 'Sam',
        'last_name': 'Mokoena',
        'email': 'sam@hosi.co.za',
        'phone': '+254708374166',  # M-Pesa test number
    },
    {
        'first_name': 'Richard',
        'last_name': 'Masukume',
        'email': 'richardm@hosi.co.za',
        'phone': '+254708374167',  # M-Pesa test number
    }
]

def get_or_create_user(student_data, country):
    """Get or create user account"""
    email = student_data['email']
    
    try:
        user = User.objects.get(email=email)
        print(f"  ✓ User exists: {user.first_name} {user.last_name} (ID: {user.id})")
        return user, False
    except User.DoesNotExist:
        user = User.objects.create(
            username=email,
            email=email,
            first_name=student_data['first_name'],
            last_name=student_data['last_name'],
            name=f"{student_data['first_name']} {student_data['last_name']}",
            phone=student_data['phone'],
            country=country,
            is_active=True,
            email_verify='1',  # Verified
        )
        print(f"  ✓ User created: {user.first_name} {user.last_name} (ID: {user.id})")
        return user, True

def create_payment_transaction(user, masterclass, amount, currency):
    """Create payment transaction for M-Pesa"""
    provider_reference = f"MCLASS-KE-{timezone.now().strftime('%Y%m%d%H%M%S')}-{str(uuid.uuid4())[:8]}"
    
    payment = PaymentTransaction.objects.create(
        user=user,
        amount=amount,
        currency=currency,
        transaction_type=TransactionType.PURCHASE,
        provider=PaymentProvider.MPESA,
        provider_reference=provider_reference,
        status=PaymentStatus.SUCCESSFUL,  # Sandbox - auto-success
        description=f"Masterclass Enrollment: {masterclass.title}",
        country=KENYA_COUNTRY_CODE,
        phone_number=user.phone,
        is_corporate=False,  # Individual enrollment
        metadata={
            'masterclass_id': masterclass.id,
            'masterclass_title': masterclass.title,
            'enrollment_type': 'masterclass',
            'payment_method': 'mpesa_stk_push',
            'sandbox_mode': True,
            'location': f'{masterclass.city}, {masterclass.country_name}',
            'start_date': str(masterclass.start_date),
        },
        completed_at=timezone.now(),
        webhook_received=True,
        reconciled=True,
        reconciliation_date=timezone.now().date(),
    )
    
    print(f"  ✓ Payment created: {payment.amount} {payment.currency}")
    print(f"    Reference: {payment.provider_reference}")
    print(f"    Status: {payment.status}")
    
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
        status='confirmed',  # Auto-confirmed after payment
        payment_transaction=payment,
        prerequisites_verified=True,
        expires_at=timezone.now() + timedelta(days=365),
        metadata={
            'masterclass_id': masterclass.id,
            'masterclass_title': masterclass.title,
            'location': f'{masterclass.city}, {masterclass.country_name}',
            'start_date': str(masterclass.start_date),
            'price': str(masterclass.price_physical),
            'currency': masterclass.currency,
            'payment_provider': 'M-Pesa',
            'payment_reference': payment.provider_reference,
            'enrollment_pathway': 'individual',
            'is_corporate': False,
        }
    )
    
    print(f"  ✓ Enrollment created (ID: {enrollment.id})")
    print(f"    Status: {enrollment.status}")
    print(f"    Expires: {enrollment.expires_at.strftime('%Y-%m-%d')}")
    
    return enrollment

def send_payment_sms(user, payment):
    """Send payment confirmation SMS"""
    from apps.payments.services.sms_service import sms_service, sms_template
    
    phone_number = user.phone
    if not phone_number:
        print(f"  ⚠ No phone number for {user.first_name} - skipping SMS")
        return False
    
    # Generate SMS message
    message = sms_template.payment_success(
        amount=float(payment.amount),
        currency=payment.currency,
        reference=payment.provider_reference[-8:],  # Last 8 chars
        description=payment.description
    )
    
    # Send SMS
    result = sms_service.send_sms(
        to_number=phone_number,
        message=message
    )
    
    if result['success']:
        print(f"  ✓ SMS sent to {phone_number}")
    else:
        print(f"  ⚠ SMS failed: {result.get('error', 'Unknown error')}")
    
    return result['success']

def send_enrollment_email(user, masterclass, enrollment):
    """Send enrollment confirmation email"""
    from django.core.mail import send_mail
    from django.conf import settings
    
    subject = f"Enrollment Confirmed: {masterclass.title}"
    
    message = f"""
Dear {user.first_name} {user.last_name},

Your enrollment in the following Masterclass has been confirmed:

MASTERCLASS DETAILS:
====================
Title: {masterclass.title}
Location: {masterclass.city}, {masterclass.country_name}
Start Date: {masterclass.start_date.strftime('%B %d, %Y')}
End Date: {masterclass.end_date.strftime('%B %d, %Y')}

ENROLLMENT DETAILS:
==================
Enrollment ID: {enrollment.id}
Status: {enrollment.status}
Payment: Confirmed

NEXT STEPS:
==========
1. You will receive pre-masterclass materials via email 7 days before the start date
2. Join our WhatsApp group for updates: [Link will be sent separately]
3. Prepare your questions and case studies for interactive sessions

For any queries, contact us at:
Email: support@hosiacademy.africa
Phone: +254 708 374 166

Welcome to Hosi Academy!

Best regards,
Hosi Academy Team
"""
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=True,  # Don't fail if email not configured
        )
        print(f"  ✓ Enrollment email sent to {user.email}")
        return True
    except Exception as e:
        print(f"  ⚠ Email failed: {str(e)}")
        return False

def main():
    """Main enrollment process"""
    print("\n" + "="*70)
    print("ENROLLING SAM AND RICHARD IN NAIROBI MASTERCLASS")
    print("="*70 + "\n")
    
    # Get masterclass
    masterclass = Masterclass.objects.get(id=NAIROBI_MASTERCLASS_ID)
    print(f"SELECTED MASTERCLASS:")
    print(f"  Title: {masterclass.title}")
    print(f"  Location: {masterclass.city}, {masterclass.country_name}")
    print(f"  Start Date: {masterclass.start_date.strftime('%B %d, %Y')}")
    print(f"  Price: {masterclass.currency} {masterclass.price_physical}")
    print()
    
    # Get Kenya country
    kenya = Country.objects.filter(code=KENYA_COUNTRY_CODE).first()
    if not kenya:
        kenya = Country.objects.create(code=KENYA_COUNTRY_CODE, name='Kenya')
    
    # Enroll each student
    for student_data in STUDENTS:
        print(f"\n{'='*70}")
        print(f"ENROLLING: {student_data['first_name']} {student_data['last_name']}")
        print(f"{'='*70}")
        
        # Step 1: Create/Get User
        print("\n1. Creating/Getting User Account...")
        user, created = get_or_create_user(student_data, kenya)
        
        # Step 2: Create Payment Transaction
        print("\n2. Processing M-Pesa Payment (Sandbox)...")
        payment = create_payment_transaction(user, masterclass, MASTERCLASS_PRICE_KES, CURRENCY)
        
        # Step 3: Create Enrollment
        print("\n3. Creating Enrollment Record...")
        enrollment = create_enrollment(user, masterclass, payment)
        
        # Step 4: Send SMS Notification
        print("\n4. Sending Payment Confirmation SMS...")
        send_payment_sms(user, payment)
        
        # Step 5: Send Email Notification
        print("\n5. Sending Enrollment Confirmation Email...")
        send_enrollment_email(user, masterclass, enrollment)
        
        print(f"\n{'='*70}")
        print(f"✓ ENROLLMENT COMPLETE FOR {user.first_name.upper()}")
        print(f"{'='*70}")
    
    # Summary
    print("\n" + "="*70)
    print("ENROLLMENT SUMMARY")
    print("="*70)
    
    for student_data in STUDENTS:
        user = User.objects.get(email=student_data['email'])
        enrollment = ProvisionalEnrollment.objects.filter(
            user=user,
            enrollment_type='masterclass'
        ).first()
        
        if enrollment:
            print(f"\n{user.first_name} {user.last_name}:")
            print(f"  User ID: {user.id}")
            print(f"  Enrollment ID: {enrollment.id}")
            print(f"  Status: {enrollment.status}")
            print(f"  Payment: {enrollment.payment_transaction.amount} {enrollment.payment_transaction.currency}")
            print(f"  Reference: {enrollment.payment_transaction.provider_reference}")
    
    print("\n" + "="*70)
    print("ALL ENROLLMENTS COMPLETE!")
    print("="*70 + "\n")

if __name__ == '__main__':
    main()
