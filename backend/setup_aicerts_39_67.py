#!/usr/bin/env python
"""
Setup AICERTS for Richard Masukume accounts (IDs 39 and 67)
Using the exact same approach that worked for ID 37
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.users.models import User
from apps.aicerts_integration.models import AICertsEnrollment
from apps.aicerts_courses.models import AiCertsCourse
from apps.aicerts_integration.services import SSOService
import traceback

def setup_user(user_id):
    """Setup AICERTS for a single user"""
    try:
        user = User.objects.get(id=user_id)
        print(f"\n--- Setup for ID {user_id}: {user.email} ---")
        
        # 1. Create AICERTS user account if needed (same as ID 37)
        if not user.aicerts_user_id:
            print("Creating AICERTS user account...")
            first_name = user.first_name or "Richard"
            last_name = user.last_name or "Masukume"
            
            try:
                result = SSOService.create_user(
                    email=user.email,
                    first_name=first_name,
                    last_name=last_name,
                    username=user.email
                )
                user.aicerts_user_id = result.get('id')
                user.save(update_fields=['aicerts_user_id'])
                print(f"✓ Created AICERTS User ID: {user.aicerts_user_id}")
            except Exception as e:
                print(f"✗ Failed to create user: {e}")
                return False
        else:
            print(f"AICERTS User ID already exists: {user.aicerts_user_id}")
        
        # 2. Get same course as ID 37 (AI+ Researcher™)
        try:
            course = AiCertsCourse.objects.get(lms_course_id=585)
            print(f"Course: {course.title} (Moodle ID: {course.lms_course_id})")
        except Exception as e:
            print(f"✗ Course not found: {e}")
            return False
        
        # 3. Create enrollment record
        enrollment, created = AICertsEnrollment.objects.get_or_create(
            user=user,
            course=course,
            defaults={'aicerts_enrollment_status': 'pending'}
        )
        
        if created:
            print(f"Created enrollment record (ID: {enrollment.id})")
        else:
            print(f"Existing enrollment (ID: {enrollment.id}, Status: {enrollment.aicerts_enrollment_status})")
        
        # 4. Enroll in course (same as ID 37)
        if enrollment.aicerts_enrollment_status != 'enrolled':
            print("Enrolling in course...")
            try:
                result = SSOService.enroll_user(
                    aicerts_user_id=user.aicerts_user_id,
                    course_id=course.lms_course_id,
                    email=user.email
                )
                
                if result.get('status') == 'success':
                    enrollment.mark_synced()
                    print(f"✓ Successfully enrolled!")
                    print(f"  Already enrolled on AICERTS: {result.get('isUserAlreadyEnrolled', False)}")
                else:
                    error_msg = result.get('message', 'Unknown error')
                    enrollment.mark_failed(error_msg)
                    print(f"✗ Enrollment failed: {error_msg}")
                    
            except Exception as e:
                error_msg = str(e)
                enrollment.mark_failed(error_msg)
                print(f"✗ Enrollment error: {error_msg}")
                return False
        else:
            print("Already enrolled in course")
        
        return True
        
    except User.DoesNotExist:
        print(f"✗ User ID {user_id} not found")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 80)
    print("SETTING UP AICERTS FOR RICHARD MASUKUME ACCOUNTS")
    print("=" * 80)
    
    target_ids = [39, 67]
    
    # Show current status
    print("\nCURRENT STATUS:")
    for user_id in [37] + target_ids:
        try:
            user = User.objects.get(id=user_id)
            status = f"AICERTS ID: {user.aicerts_user_id or 'None'}"
            print(f"ID {user_id}: {user.email} - {status}")
        except:
            print(f"ID {user_id}: Not found")
    
    print(f"\nWill setup {len(target_ids)} users...")
    
    success_count = 0
    for user_id in target_ids:
        if setup_user(user_id):
            success_count += 1
    
    print(f"\n{'='*80}")
    print(f"RESULTS: {success_count}/{len(target_ids)} users setup successfully")
    print(f"{'='*80}")
