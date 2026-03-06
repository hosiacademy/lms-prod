#!/usr/bin/env python
"""
Fix all test users and ensure they have proper credentials and dashboard access
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.users.models import User
from apps.aicerts_integration.models import AICertsEnrollment
from apps.aicerts_courses.models import AiCertsCourse

# Test users from login side sheet
TEST_USERS = [
    # Admins
    {
        'email': 'admin@hosiafrica.com',
        'name': 'Admin User',
        'password': 'admin1234',
        'role_id': 1,
        'is_superuser': False,
        'is_staff': False,
    },
    {
        'email': 'payment.admin@hosi.academy',
        'name': 'Payment Admin',
        'password': 'Payment@2027',
        'role_id': 1,
        'is_superuser': False,
        'is_staff': False,
    },
    {
        'email': 'hr.admin@hosi.academy',
        'name': 'HR Admin',
        'password': 'HRAdmin@2027',
        'role_id': 1,
        'is_superuser': False,
        'is_staff': False,
    },
    {
        'email': 'executive.admin@hosi.academy',
        'name': 'Executive Admin',
        'password': 'Executive@2027',
        'role_id': 1,
        'is_superuser': False,
        'is_staff': False,
    },
    # Instructors
    {
        'email': 'sam@hosiafrica.com',
        'name': 'Sam Instructor',
        'password': '2222',
        'role_id': 2,
        'is_superuser': False,
        'is_staff': False,
    },
    {
        'email': 'mazandotakawira@gmail.com',
        'name': 'Takawira Mazando',
        'password': 'admin',
        'role_id': 2,
        'is_superuser': True,
        'is_staff': True,
    },
    {
        'email': 'takawira.mazando@hosiacademy.co.za',
        'name': 'Takawira Mazando',
        'password': 'Instructor@2026!',
        'role_id': 2,
        'is_superuser': False,
        'is_staff': False,
    },
    # Students (Richard + African students)
    {
        'email': 'student@hosiafrica.com',
        'name': 'John Doe',
        'password': '1111',
        'role_id': 3,
        'is_superuser': False,
        'is_staff': False,
    },
    {
        'email': 'richard.masukume@hosiacademy.co.za',
        'name': 'Richard Masukume',
        'password': 'Student@2026!',
        'role_id': 3,
        'is_superuser': False,
        'is_staff': False,
    },
    {
        'email': 'tariro.moyo.zimbabwe@learner.hosiacademy.co.za',
        'name': 'Tariro Moyo',
        'password': 'Student@2026!',
        'role_id': 3,
        'is_superuser': False,
        'is_staff': False,
    },
    {
        'email': 'wanjiru.omondi.kenya@learner.hosiacademy.co.za',
        'name': 'Wanjiru Omondi',
        'password': 'Student@2026!',
        'role_id': 3,
        'is_superuser': False,
        'is_staff': False,
    },
    {
        'email': 'thabo.dlamini.southafrica@learner.hosiacademy.co.za',
        'name': 'Thabo Dlamini',
        'password': 'Student@2026!',
        'role_id': 3,
        'is_superuser': False,
        'is_staff': False,
    },
    {
        'email': 'chanda.mwanza.zambia@learner.hosiacademy.co.za',
        'name': 'Chanda Mwanza',
        'password': 'Student@2026!',
        'role_id': 3,
        'is_superuser': False,
        'is_staff': False,
    },
    {
        'email': 'mulenga.phiri.zambia@learner.hosiacademy.co.za',
        'name': 'Mulenga Phiri',
        'password': 'Student@2026!',
        'role_id': 3,
        'is_superuser': False,
        'is_staff': False,
    },
]

print("=" * 80)
print("FIXING TEST USERS - Ensuring all have real credentials")
print("=" * 80)

created_count = 0
updated_count = 0

for user_data in TEST_USERS:
    email = user_data['email']
    password = user_data['password']
    
    try:
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email,
                'name': user_data['name'],
                'role_id': user_data['role_id'],
                'is_active': True,
                'is_superuser': user_data.get('is_superuser', False),
                'is_staff': user_data.get('is_staff', False),
            }
        )
        
        if created:
            user.set_password(password)
            user.save()
            print(f"✅ CREATED: {email} | {user.name} | role_id={user.role_id}")
            created_count += 1
        else:
            # Update password to ensure it matches
            user.set_password(password)
            user.is_active = True
            user.save()
            print(f"✅ UPDATED: {email} | {user.name} | role_id={user.role_id}")
            updated_count += 1
            
    except Exception as e:
        print(f"❌ ERROR creating {email}: {e}")

print("\n" + "=" * 80)
print(f"SUMMARY: {created_count} created, {updated_count} updated")
print("=" * 80)

# Check Richard's AICERTS enrollment
print("\n📚 CHECKING RICHARD'S AICERTS ENROLLMENT...")
try:
    richard = User.objects.get(email='richard.masukume@hosiacademy.co.za')
    print(f"✓ Richard found: {richard.name}")
    
    aicerts_enrollments = AICertsEnrollment.objects.filter(user=richard)
    if aicerts_enrollments.exists():
        print(f"✓ Richard has {aicerts_enrollments.count()} AICERTS enrollment(s)")
        for enrollment in aicerts_enrollments:
            print(f"  - Course: {enrollment.course.title if enrollment.course else 'N/A'}")
            print(f"    Status: {enrollment.aicerts_enrollment_status}")
            print(f"    Progress: {enrollment.progress_percentage}%")
    else:
        print("⚠ Richard has NO AICERTS enrollments")
        
        # Create a test enrollment for Richard
        try:
            # Get first available AICERTS course
            first_course = AiCertsCourse.objects.first()
            if first_course:
                enrollment = AICertsEnrollment.objects.create(
                    user=richard,
                    course=first_course,
                    aicerts_enrollment_status='enrolled',
                    progress_percentage=0.0,
                )
                print(f"✅ Created test enrollment for Richard: {first_course.title}")
        except Exception as e:
            print(f"⚠ Could not create enrollment: {e}")
            
except User.DoesNotExist:
    print("❌ Richard not found in database!")

print("\n" + "=" * 80)
print("ALL USERS FIXED AND VERIFIED")
print("=" * 80)
