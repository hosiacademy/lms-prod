#!/usr/bin/env python
"""
Enroll Sam Mokoena and Richard Masukume in Takawira Mazando's Learnership

Instructor: Takawira Mazando (user_id=1)
Programme: AI Developer / Machine Learning Engineer Learnership (ID:7)

Database fields used:
- Required NOT NULL: id(auto), enrollment_type, object_id, enrollment_code, status,
  learner_full_name, learner_email, learner_phone, learner_country, enrollment_data,
  user_agent, currency, user_id, content_type_id, total_amount
- Required NOT NULL (boolean with default false): terms_accepted, has_id_copy,
  has_qualification_certificates, has_proof_of_residence, has_cv, has_motivational_letter,
  data_protection_accepted, certification_declaration_accepted, seta_declaration_accepted,
  prerequisites_verified
- Custom fields: student_id, instructor_id (for Takawira as default instructor)
"""

import os
import sys
import django
from datetime import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
sys.path.insert(0, '/home/tk/lms-prod/backend')
django.setup()

from django.db import connection
from django.contrib.contenttypes.models import ContentType
import json
from apps.payments.models import PaymentTransaction, PaymentStatus, TransactionType, PaymentProvider
from apps.learnerships.models import LearnershipProgramme
from apps.users.models import User
from django.utils import timezone
import uuid

# ===== CONFIGURATION =====
LEARNERSHIP_ID = 7
DEFAULT_INSTRUCTOR_ID = 1  # Takawira Mazando (user_id=1)
CURRENCY = 'ZAR'
LEARNERSHIP_PRICE = 45000

# Students to enroll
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

def enroll_student(student_data):
    """Enroll a single student using raw SQL to match database schema exactly"""
    
    email = student_data['email']
    phone = student_data['phone']
    full_name = f"{student_data['first_name']} {student_data['last_name']}"
    
    # Get user
    user = User.objects.get(email=email)
    print(f"\n=== Enrolling {full_name} (user_id={user.id}) ===")
    
    # Get learnership
    learnership = LearnershipProgramme.objects.get(id=LEARNERSHIP_ID)
    print(f"Programme: {learnership.title}")
    print(f"Instructor: Takawira Mazando (ID: {DEFAULT_INSTRUCTOR_ID})")
    
    # Create payment transaction
    payment_ref = f"LEARN-{uuid.uuid4().hex[:12]}"
    payment = PaymentTransaction.objects.create(
        user=user,
        amount=LEARNERSHIP_PRICE,
        currency=CURRENCY,
        transaction_type=TransactionType.PURCHASE,
        provider=PaymentProvider.MANUAL,
        provider_reference=payment_ref,
        status=PaymentStatus.SUCCESSFUL,
        description=f'Learnership: {learnership.title}',
        is_corporate=False,
        metadata={
            'learnership_id': LEARNERSHIP_ID,
            'instructor_id': DEFAULT_INSTRUCTOR_ID,
        },
        completed_at=timezone.now(),
        reconciled=True,
        reconciliation_date=timezone.now().date(),
    )
    print(f"Payment created: {payment.provider_reference}")
    
    # Get content type for LearnershipProgramme
    ctype = ContentType.objects.get(app_label='learnerships', model='learnershipprogramme')
    
    # Generate enrollment code
    enrollment_code = f"ENR-{uuid.uuid4().hex[:8].upper()}"
    
    # Create enrollment using raw SQL (to match exact DB schema)
    now = timezone.now()
    with connection.cursor() as cursor:
        cursor.execute('''
            INSERT INTO enrollments (
                enrollment_type,
                object_id,
                enrollment_code,
                status,
                learner_full_name,
                learner_email,
                learner_phone,
                learner_country,
                currency,
                enrollment_data,
                user_agent,
                user_id,
                content_type_id,
                total_amount,
                terms_accepted,
                terms_accepted_at,
                created_at,
                updated_at,
                enrolled_at,
                student_id,
                instructor_id,
                has_id_copy,
                has_qualification_certificates,
                has_proof_of_residence,
                has_cv,
                has_motivational_letter,
                data_protection_accepted,
                certification_declaration_accepted,
                seta_declaration_accepted,
                prerequisites_verified
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s
            ) RETURNING id, enrollment_id
        ''', [
            'learnership',                                    # enrollment_type
            learnership.id,                                   # object_id
            enrollment_code,                                  # enrollment_code
            'enrolled',                                       # status
            full_name,                                        # learner_full_name
            user.email,                                       # learner_email
            phone,                                            # learner_phone
            'ZA',                                             # learner_country
            CURRENCY,                                         # currency
            json.dumps({                                      # enrollment_data (JSONB)
                'learnership_id': learnership.id,
                'instructor_id': DEFAULT_INSTRUCTOR_ID,       # Takawira Mazando
                'student_id': user.id,
                'payment_reference': payment.provider_reference,
                'enrollment_pathway': 'individual',
                'is_corporate': False,
            }),
            'enrollment_script',                              # user_agent
            user.id,                                          # user_id
            ctype.id,                                         # content_type_id
            LEARNERSHIP_PRICE,                                # total_amount
            True,                                             # terms_accepted
            now,                                              # terms_accepted_at
            now,                                              # created_at
            now,                                              # updated_at
            now,                                              # enrolled_at
            user.id,                                          # student_id
            DEFAULT_INSTRUCTOR_ID,                            # instructor_id (Takawira)
            False,                                            # has_id_copy
            False,                                            # has_qualification_certificates
            False,                                            # has_proof_of_residence
            False,                                            # has_cv
            False,                                            # has_motivational_letter
            False,                                            # data_protection_accepted
            False,                                            # certification_declaration_accepted
            False,                                            # seta_declaration_accepted
            False,                                            # prerequisites_verified
        ])
        
        result = cursor.fetchone()
        enrollment_id = result[0]
        enrollment_code_id = result[1]
    
    print(f"Enrollment created: DB_id={enrollment_id}, enrollment_id={enrollment_code_id}")
    print(f"student_id={user.id}, instructor_id={DEFAULT_INSTRUCTOR_ID} (Takawira Mazando)")
    
    # Send email notification
    send_enrollment_email(user, learnership, enrollment_code)
    
    # Send SMS notification
    send_enrollment_sms(user, payment, learnership)
    
    return enrollment_id

def send_enrollment_email(user, learnership, enrollment_code):
    """Send enrollment confirmation email"""
    from django.core.mail import send_mail
    from django.conf import settings
    
    subject = f'🎉 Enrollment Confirmed: {learnership.title}'
    
    message = f'''
Dear {user.first_name} {user.last_name},

Your enrollment in the following Learnership has been confirmed:

PROGRAMME DETAILS:
==================
Title: {learnership.title}
Instructor: Takawira Mazando
Start Date: {learnership.start_date.strftime('%B %d, %Y') if learnership.start_date else 'TBA'}
Location: {learnership.location if learnership.location else 'Online'}

ENROLLMENT DETAILS:
==================
Enrollment Code: {enrollment_code}
Status: Enrolled
Payment: Confirmed ({LEARNERSHIP_PRICE} {CURRENCY})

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
'''
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        print(f"✓ Email sent to {user.email}")
    except Exception as e:
        print(f"✗ Email failed: {str(e)}")

def send_enrollment_sms(user, payment, learnership):
    """Send enrollment confirmation SMS"""
    from apps.payments.services.sms_service import sms_service, sms_template
    
    if not user.phone:
        print(f"⚠ No phone number - skipping SMS")
        return
    
    message = sms_template.payment_success(
        amount=float(payment.amount),
        currency=payment.currency,
        reference=payment.provider_reference[-8:],
        description=learnership.title
    )
    
    result = sms_service.send_sms(user.phone, message)
    
    if result.get('success'):
        print(f"✓ SMS sent to {user.phone}")
    else:
        print(f"⚠ SMS failed: {result.get('error', 'Unknown error')}")

def main():
    """Main enrollment process"""
    print("\n" + "="*70)
    print("ENROLLING STUDENTS IN TAKAWIRA MAZANDO'S LEARNERSHIP")
    print("="*70)
    
    # Verify instructor exists
    try:
        instructor = User.objects.get(id=DEFAULT_INSTRUCTOR_ID)
        print(f"\nDefault Instructor: {instructor.get_full_name()} ({instructor.email})")
    except User.DoesNotExist:
        print(f"ERROR: Instructor with ID {DEFAULT_INSTRUCTOR_ID} not found!")
        return
    
    # Verify learnership exists
    try:
        learnership = LearnershipProgramme.objects.get(id=LEARNERSHIP_ID)
        print(f"Programme: {learnership.title}")
    except LearnershipProgramme.DoesNotExist:
        print(f"ERROR: Learnership with ID {LEARNERSHIP_ID} not found!")
        return
    
    enrolled_count = 0
    
    for student_data in STUDENTS:
        try:
            enroll_student(student_data)
            enrolled_count += 1
            print(f"\n✓ ENROLLMENT COMPLETE FOR {student_data['first_name'].upper()}")
        except Exception as e:
            print(f"\n✗ ENROLLMENT FAILED: {str(e)}")
    
    # Summary
    print("\n" + "="*70)
    print("ENROLLMENT SUMMARY")
    print("="*70)
    print(f"Total attempted: {len(STUDENTS)}")
    print(f"Successfully enrolled: {enrolled_count}")
    print(f"Instructor: Takawira Mazando (ID: {DEFAULT_INSTRUCTOR_ID})")
    print("="*70 + "\n")

if __name__ == '__main__':
    main()
