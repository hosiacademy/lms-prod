#!/usr/bin/env python
"""
Enroll Sam Mokoena and Richard Masukume in Takawira Mazando's Learnership
Following the complete enrollment pathway with email and SMS notifications

Instructor: Takawira Mazando (user_id=1)
Programme: AI Developer / Machine Learning Engineer Learnership (ID:7)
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

from apps.learnerships.models import LearnershipProgramme
from apps.payments.models import Enrollment, PaymentTransaction, PaymentStatus, TransactionType, PaymentProvider
from apps.users.models import User

# ===== CONFIGURATION =====
LEARNERSHIP_ID = 7  # AI Developer / Machine Learning Engineer Learnership
INSTRUCTOR_ID = 1   # Takawira Mazando
CURRENCY = 'ZAR'
LEARNERSHIP_PRICE = 45000  # ZAR for South African learners

# Student details
STUDENTS = [
    {
        'first_name': 'Sam',
        'last_name': 'Mokoena',
        'email': 'sam@hosi.co.za',
        'phone': '+27123456789',
    },
    {
        'first_name': 'Richard',
        'last_name': 'Masukume',
        'email': 'richardm@hosi.co.za',
        'phone': '+27123456780',
    }
]

def get_or_create_user(student_data):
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
            is_active=True,
            email_verify='1',  # Verified
        )
        print(f"  ✓ User created: {user.first_name} {user.last_name} (ID: {user.id})")
        return user, True

def create_payment_transaction(user, learnership, amount, currency, instructor_id):
    """Create payment transaction"""
    provider_reference = f"LEARN-{timezone.now().strftime('%Y%m%d%H%M%S')}-{str(uuid.uuid4())[:8]}"

    payment = PaymentTransaction.objects.create(
        user=user,
        amount=amount,
        currency=currency,
        transaction_type=TransactionType.PURCHASE,
        provider=PaymentProvider.MANUAL,
        provider_reference=provider_reference,
        status=PaymentStatus.SUCCESSFUL,
        description=f"Learnership Enrollment: {learnership.title}",
        phone_number=user.phone,
        is_corporate=False,
        metadata={
            'learnership_id': learnership.id,
            'learnership_title': learnership.title,
            'instructor_id': instructor_id,
            'enrollment_type': 'learnership',
            'payment_method': 'manual',
            'start_date': str(learnership.start_date) if learnership.start_date else None,
        },
        completed_at=timezone.now(),
        webhook_received=True,
        reconciled=True,
        reconciliation_date=timezone.now().date(),
    )

    print(f"  ✓ Payment created: {payment.amount} {payment.currency}")
    print(f"    Reference: {payment.provider_reference}")
    return payment

def create_enrollment(user, learnership, payment, instructor_id):
    """Create central enrollment record"""
    from django.contrib.contenttypes.models import ContentType
    
    # Check for existing enrollment
    existing = Enrollment.objects.filter(
        user=user,
        enrollment_type='learnership',
        object_id=learnership.id,
    ).first()

    if existing:
        print(f"  ⚠ Enrollment already exists (ID: {existing.enrollment_id})")
        return existing

    # Get content type for LearnershipProgramme
    ctype = ContentType.objects.get(app_label='learnerships', model='learnershipprogramme')

    enrollment = Enrollment.objects.create(
        user=user,
        enrollment_type='learnership',
        content_type=ctype,
        object_id=learnership.id,
        status='enrolled',
        final_amount=payment.amount,
        currency=payment.currency,
        enrolled_at=timezone.now(),
        terms_accepted=True,
        terms_accepted_at=timezone.now(),
        data_protection_accepted=True,
        instructor_id=instructor_id,
        student_id=user.id,
        learner_full_name=user.get_full_name(),
        learner_email=user.email,
        learner_phone=user.phone or '',
        learner_country='ZA',
        metadata={
            'learnership_id': learnership.id,
            'learnership_title': learnership.title,
            'instructor_id': instructor_id,
            'payment_provider': 'Manual',
            'payment_reference': payment.provider_reference,
            'enrollment_pathway': 'individual',
            'is_corporate': False,
        }
    )

    print(f"  ✓ Enrollment created (ID: {enrollment.enrollment_id})")
    print(f"    Status: {enrollment.status}")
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
        reference=payment.provider_reference[-8:],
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

def send_enrollment_email(user, learnership, enrollment):
    """Send enrollment confirmation email"""
    from django.core.mail import send_mail
    from django.conf import settings

    subject = f"🎉 Enrollment Confirmed: {learnership.title}"

    message = f"""
Dear {user.first_name} {user.last_name},

Your enrollment in the following Learnership has been confirmed:

PROGRAMME DETAILS:
==================
Title: {learnership.title}
Instructor: Takawira Mazando
Start Date: {learnership.start_date.strftime('%B %d, %Y') if learnership.start_date else 'TBA'}
Location: {learnership.location}

ENROLLMENT DETAILS:
==================
Enrollment ID: {enrollment.id}
Status: {enrollment.status}
Payment: Confirmed ({enrollment.total_amount} {enrollment.currency})

NEXT STEPS:
==========
1. You will receive pre-programme materials via email
2. Join our student portal at https://hosiacademy.com
3. Prepare your questions and case studies for interactive sessions

For any queries, contact us at:
Email: {settings.DEFAULT_FROM_EMAIL}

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
            fail_silently=False,
        )
        print(f"  ✓ Enrollment email sent to {user.email}")
        return True
    except Exception as e:
        print(f"  ⚠ Email failed: {str(e)}")
        return False

def main():
    """Main enrollment process"""
    print("\n" + "="*70)
    print("ENROLLING SAM AND RICHARD IN TAKAWIRA'S LEARNERSHIP")
    print("="*70 + "\n")

    # Get learnership
    learnership = LearnershipProgramme.objects.get(id=LEARNERSHIP_ID)
    print(f"SELECTED LEARNERSHIP:")
    print(f"  Title: {learnership.title}")
    print(f"  Instructor: Takawira Mazando")
    print(f"  Location: {learnership.location}")
    print(f"  Price: {CURRENCY} {LEARNERSHIP_PRICE}")
    print()

    # Enroll each student
    for student_data in STUDENTS:
        print(f"\n{'='*70}")
        print(f"ENROLLING: {student_data['first_name']} {student_data['last_name']}")
        print(f"{'='*70}")

        # Step 1: Create/Get User
        print("\n1. Creating/Getting User Account...")
        user, created = get_or_create_user(student_data)

        # Step 2: Create Payment Transaction
        print("\n2. Processing Payment...")
        payment = create_payment_transaction(user, learnership, LEARNERSHIP_PRICE, CURRENCY, INSTRUCTOR_ID)

        # Step 3: Create Enrollment
        print("\n3. Creating Enrollment Record...")
        enrollment = create_enrollment(user, learnership, payment, INSTRUCTOR_ID)

        # Step 4: Send SMS Notification
        print("\n4. Sending Payment Confirmation SMS...")
        send_payment_sms(user, payment)

        # Step 5: Send Email Notification
        print("\n5. Sending Enrollment Confirmation Email...")
        send_enrollment_email(user, learnership, enrollment)

        print(f"\n{'='*70}")
        print(f"✓ ENROLLMENT COMPLETE FOR {user.first_name.upper()}")
        print(f"{'='*70}")

    # Summary
    print("\n" + "="*70)
    print("ENROLLMENT SUMMARY")
    print("="*70)

    for student_data in STUDENTS:
        user = User.objects.get(email=student_data['email'])
        enrollment = Enrollment.objects.filter(
            user=user,
            enrollment_type='learnership',
            object_id=LEARNERSHIP_ID
        ).first()

        if enrollment:
            print(f"\n{user.first_name} {user.last_name}:")
            print(f"  User ID: {user.id}")
            print(f"  Enrollment ID: {enrollment.enrollment_id}")
            print(f"  Status: {enrollment.status}")
            print(f"  Payment: {enrollment.final_amount} {enrollment.currency}")
            print(f"  Instructor: Takawira Mazando (ID: {INSTRUCTOR_ID})")

    print("\n" + "="*70)
    print("ALL ENROLLMENTS COMPLETE!")
    print("="*70 + "\n")

if __name__ == '__main__':
    main()
