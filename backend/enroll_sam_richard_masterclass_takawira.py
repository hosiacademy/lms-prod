#!/usr/bin/env python
"""
Enroll Sam Mokoena and Richard Masukume in Takawira Mazando's Masterclass

Instructor: Takawira Mazando (user_id=1) - Default Instructor
Programme: AI+ Developer™ Nairobi (ID: 4)

Database fields used:
- student_id: Student identifier
- instructor_id: Instructor identifier (Takawira Mazando = 1)
"""

import os
import sys
import django
import json
from datetime import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
sys.path.insert(0, '/home/tk/lms-prod/backend')
django.setup()

from django.db import connection
from django.contrib.contenttypes.models import ContentType
from apps.payments.models import PaymentTransaction, PaymentStatus, TransactionType, PaymentProvider
from apps.masterclasses.models import Masterclass
from apps.users.models import User
from django.utils import timezone
import uuid

# ===== CONFIGURATION =====
MASTERCLASS_ID = 4  # AI+ Developer™ Nairobi
DEFAULT_INSTRUCTOR_ID = 1  # Takawira Mazando (user_id=1)
CURRENCY = 'USD'
MASTERCLASS_PRICE = 1100

# Students to enroll (same credentials as before)
STUDENTS = [
    {
        'first_name': 'Sam',
        'last_name': 'Mokoena',
        'email': 'sam@hosi.co.za',
        'phone': '+27123456789',
        'user_id': 89,
    },
    {
        'first_name': 'Richard',
        'last_name': 'Masukume',
        'email': 'richardm@hosi.co.za',
        'phone': '+27123456780',
        'user_id': 90,
    }
]

def enroll_student(student_data):
    """Enroll a single student in masterclass using raw SQL"""
    
    email = student_data['email']
    phone = student_data['phone']
    full_name = f"{student_data['first_name']} {student_data['last_name']}"
    user_id = student_data['user_id']
    
    # Get user
    user = User.objects.get(id=user_id)
    print(f"\n=== Enrolling {full_name} (user_id={user.id}) ===")
    
    # Get masterclass using raw SQL (model has instructor_id column issue)
    with connection.cursor() as cursor:
        cursor.execute('''
            SELECT id, title, city, country_name, price_physical, currency
            FROM masterclasses_masterclass
            WHERE id = %s
        ''', [MASTERCLASS_ID])
        row = cursor.fetchone()
        if not row:
            raise Exception(f"Masterclass ID {MASTERCLASS_ID} not found")
        masterclass_data = {
            'id': row[0],
            'title': row[1],
            'city': row[2],
            'country_name': row[3],
            'price_physical': row[4],
            'currency': row[5],
        }
    
    print(f"Programme: {masterclass_data['title']}")
    print(f"Location: {masterclass_data['city']}, {masterclass_data['country_name']}")
    print(f"Instructor: Takawira Mazando (ID: {DEFAULT_INSTRUCTOR_ID})")
    
    # Create payment transaction
    payment_ref = f"MCLASS-{uuid.uuid4().hex[:12]}"
    payment = PaymentTransaction.objects.create(
        user=user,
        amount=masterclass_data['price_physical'] or MASTERCLASS_PRICE,
        currency=masterclass_data['currency'] or CURRENCY,
        transaction_type=TransactionType.PURCHASE,
        provider=PaymentProvider.MANUAL,
        provider_reference=payment_ref,
        status=PaymentStatus.SUCCESSFUL,
        description=f'Masterclass: {masterclass_data["title"]}',
        is_corporate=False,
        metadata={
            'masterclass_id': masterclass_data['id'],
            'instructor_id': DEFAULT_INSTRUCTOR_ID,
        },
        completed_at=timezone.now(),
        reconciled=True,
        reconciliation_date=timezone.now().date(),
    )
    print(f"Payment created: {payment.provider_reference}")
    
    # Get content type for Masterclass
    ctype = ContentType.objects.get(app_label='masterclasses', model='masterclass')
    
    # Generate enrollment code
    enrollment_code = f"ENR-{uuid.uuid4().hex[:8].upper()}"
    
    # Create enrollment using raw SQL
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
            ) RETURNING id
        ''', [
            'masterclass',                                    # enrollment_type
            masterclass_data['id'],                           # object_id
            enrollment_code,                                  # enrollment_code
            'enrolled',                                       # status
            full_name,                                        # learner_full_name
            user.email,                                       # learner_email
            phone,                                            # learner_phone
            'ZA',                                             # learner_country
            masterclass_data['currency'] or CURRENCY,         # currency
            json.dumps({                                      # enrollment_data (JSONB)
                'masterclass_id': masterclass_data['id'],
                'instructor_id': DEFAULT_INSTRUCTOR_ID,       # Takawira Mazando
                'student_id': user.id,
                'payment_reference': payment.provider_reference,
                'enrollment_pathway': 'individual',
                'is_corporate': False,
            }),
            'enrollment_script',                              # user_agent
            user.id,                                          # user_id
            ctype.id,                                         # content_type_id
            masterclass_data['price_physical'] or MASTERCLASS_PRICE,  # total_amount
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
        
        enrollment_id = cursor.fetchone()[0]
    
    print(f"Enrollment created: ID={enrollment_id}")
    print(f"student_id={user.id}, instructor_id={DEFAULT_INSTRUCTOR_ID} (Takawira Mazando)")
    
    return enrollment_id

def main():
    """Main enrollment process"""
    print("\n" + "="*70)
    print("ENROLLING STUDENTS IN TAKAWIRA MAZANDO'S MASTERCLASS")
    print("="*70)
    
    # Verify instructor exists
    try:
        instructor = User.objects.get(id=DEFAULT_INSTRUCTOR_ID)
        print(f"\nDefault Instructor: {instructor.get_full_name()} ({instructor.email})")
    except User.DoesNotExist:
        print(f"ERROR: Instructor with ID {DEFAULT_INSTRUCTOR_ID} not found!")
        return
    
    # Verify masterclass exists using raw SQL
    with connection.cursor() as cursor:
        cursor.execute('''
            SELECT id, title, city, country_name, price_physical, currency
            FROM masterclasses_masterclass
            WHERE id = %s
        ''', [MASTERCLASS_ID])
        row = cursor.fetchone()
        if not row:
            print(f"ERROR: Masterclass with ID {MASTERCLASS_ID} not found!")
            return
        print(f"\nProgramme: {row[1]}")
        print(f"Location: {row[2]}, {row[3]}")
        print(f"Price: {row[5]} {row[4]}")
    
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
