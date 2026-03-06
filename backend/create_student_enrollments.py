#!/usr/bin/env python
"""
Create payment enrollments for all students
"""
import os
import django
import uuid

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.contrib.contenttypes.models import ContentType
from apps.users.models import User
from apps.learnerships.models import LearnershipProgramme
from apps.payments.models import Enrollment as PaymentEnrollment

# Get all students
students = User.objects.filter(role_id=3)
print(f"Total students: {students.count()}")

# Get first learnership (AI Developer)
learnership = LearnershipProgramme.objects.filter(title__icontains='AI Developer').first()
if not learnership:
    print("❌ No learnership found!")
    exit(1)

print(f"Learnership: {learnership.title}")

# Get content type for LearnershipProgramme
content_type = ContentType.objects.get_for_model(LearnershipProgramme)
print(f"Content type: {content_type}")

created_count = 0
for student in students:
    # Check if already has payment enrollment
    enrollment = PaymentEnrollment.objects.filter(user=student).first()
    if enrollment:
        print(f"✓ {student.name}: Already has enrollment")
    else:
        # Create payment enrollment
        try:
            enrollment_code = f"ENROLL-{uuid.uuid4().hex[:8].upper()}"
            enrollment = PaymentEnrollment.objects.create(
                user=student,
                enrollment_type='learnership',
                content_type=content_type,
                object_id=learnership.id,
                enrollment_code=enrollment_code,
                status='enrolled',
                learner_full_name=student.name or student.email,
                learner_email=student.email,
                learner_phone=student.phone or '',
                enrollment_fee=0.00,
                currency='USD',
                final_amount=0.00,
            )
            print(f"✅ {student.name}: Created enrollment")
            created_count += 1
        except Exception as e:
            print(f"❌ {student.name}: Error - {e}")

print(f"\n{'='*60}")
print(f"Created {created_count} new enrollments")
print(f"{'='*60}")

# Verify
print("\nVerification:")
for student in students:
    enrollments = PaymentEnrollment.objects.filter(user=student)
    print(f"{student.name}: {enrollments.count()} enrollments")
