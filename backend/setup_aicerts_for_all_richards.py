#!/usr/bin/env python
"""
Setup AICERTS access for all Richard Masukume accounts (IDs 39 and 67)
Mirrors the successful setup for ID 37 (richard.masukume@hosiacademy.co.za)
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

def setup_aicerts_for_user(user_id):
    """
    Setup AICERTS access for a single user, mirroring ID 37 setup
    """
    try:
        user = User.objects.get(id=user_id)
        print(f"\n{'='*80}")
        print(f"SETUP AICERTS FOR USER ID {user_id}: {user.email}")
        print(f"{'='*80}")
        
        # 1. Check and create AICERTS user account if needed
        if not user.aicerts_user_id:
            print(f"1. Creating AICERTS user account for {user.email}...")
            try:
                # Determine first_name and last_name from available fields
                first_name = user.first_name or (user.name.split()[0] if user.name else "Richard")
                last_name = user.last_name or (user.name.split()[-1] if user.name and len(user.name.split()) > 1 else "Masukume")
                
                result = SSOService.create_user(
                    email=user.email,
                    first_name=first_name,
                    last_name=last_name,
                    username=user.email
                )
                user.aicerts_user_id = result.get('id')
                user.save(update_fields=['aicerts_user_id'])
                print(f"   ✓ Created AICERTS User ID: {user.aicerts_user_id}")
            except Exception as e:
                print(f"   ✗ Failed to create AICERTS user: {e}")
                print(f"   Traceback: {traceback.format_exc()}")
                return False
        else:
            print(f"1. User already has AICERTS ID: {user.aicerts_user_id}")
        
        # 2. Get the same course that ID 37 is enrolled in (AI+ Researcher™)
        course = AiCertsCourse.objects.get(lms_course_id=585)  # Same as ID 37
        print(f"2. Target course: {course.title} (Moodle ID: {course.lms_course_id})")
        
        # 3. Check or create AICertsEnrollment record
        enrollment, created = AICertsEnrollment.objects.get_or_create(
            user=user,
            course=course,
            defaults={'aicerts_enrollment_status': 'pending'}
        )
        
        if created:
            print(f"3. Created enrollment record (ID: {enrollment.id})")
        else:
            print(f"3. Existing enrollment found (ID: {enrollment.id}, Status: {enrollment.aicerts_enrollment_status})")
        
        # 4. Sync enrollment to AICERTS if not already enrolled
        if enrollment.aicerts_enrollment_status != 'enrolled':
            print(f"4. Syncing enrollment to AICERTS...")
            try:
                result = SSOService.enroll_user(
                    aicerts_user_id=user.aicerts_user_id,
                    course_id=course.lms_course_id,
                    email=user.email
                )
                
                if result.get('status') == 'success':
                    enrollment.mark_synced()
                    print(f"   ✓ Successfully enrolled in {course.title}")
                    print(f"   - User already enrolled on AICERTS: {result.get('isUserAlreadyEnrolled', False)}")
                    print(f"   - Message: {result.get('message', 'Success')}")
                else:
                    error_msg = result.get('message', 'Unknown error')
                    enrollment.mark_failed(error_msg)
                    print(f"   ✗ Enrollment failed: {error_msg}")
                    
            except Exception as e:
                error_msg = str(e)
                enrollment.mark_failed(error_msg)
                print(f"   ✗ Enrollment error: {error_msg}")
                print(f"   Traceback: {traceback.format_exc()}")
        else:
            print(f"4. Enrollment already synced (Synced at: {enrollment.synced_at})")
        
        # 5. Update user profile with missing fields (if needed)
        updates = []
        if not user.first_name and user.name:
            user.first_name = user.name.split()[0] if user.name else "Richard"
            updates.append('first_name')
        
        if not user.last_name and user.name and len(user.name.split()) > 1:
            user.last_name = user.name.split()[-1]
            updates.append('last_name')
        
        if updates:
            user.save(update_fields=updates)
            print(f"5. Updated profile fields: {', '.join(updates)}")
        else:
            print(f"5. Profile fields already complete")
        
        return True
        
    except User.DoesNotExist:
        print(f"✗ User ID {user_id} not found")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return False

def main():
    print("SETUP AICERTS ACCESS FOR ALL RICHARD MASUKUME ACCOUNTS")
    print("=" * 80)
    print("Note: Will mirror setup from successful user ID 37")
    print("=" * 80)
    
    # Target user IDs (39 and 67)
    target_user_ids = [39, 67]
    
    # First, show current status
    print("\nCURRENT STATUS:")
    print("-" * 40)
    for user_id in [37] + target_user_ids:
        try:
            user = User.objects.get(id=user_id)
            enrollments = AICertsEnrollment.objects.filter(user=user).count()
            print(f"ID {user_id:3}: {user.email:40} - AICERTS ID: {user.aicerts_user_id or 'None':10} - Enrollments: {enrollments}")
        except:
            print(f"ID {user_id:3}: Not found")
    
    # Ask for confirmation
    print(f"\nWill setup AICERTS for {len(target_user_ids)} users:")
    for user_id in target_user_ids:
        try:
            user = User.objects.get(id=user_id)
            print(f"  - ID {user_id}: {user.email}")
        except:
            print(f"  - ID {user_id}: Not found")
    
    response = input("\nProceed with setup? (yes/no): ")
    if response.lower() != 'yes':
        print("Setup cancelled")
        return
    
    # Setup each user
    success_count = 0
    for user_id in target_user_ids:
        if setup_aicerts_for_user(user_id):
            success_count += 1
    
    print(f"\n{'='*80}")
    print(f"SETUP COMPLETE: {success_count}/{len(target_user_ids)} users configured")
    print(f"{'='*80}")
    
    # Show final status
    print("\nFINAL STATUS:")
    print("-" * 40)
    for user_id in [37] + target_user_ids:
        try:
            user = User.objects.get(id=user_id)
            aicerts_id = user.aicerts_user_id or 'None'
            enrollments = AICertsEnrollment.objects.filter(user=user)
            enrolled_courses = [e.course.title for e in enrollments if e.aicerts_enrollment_status == 'enrolled']
            print(f"ID {user_id:3}: {user.email:40}")
            print(f"     AICERTS ID: {aicerts_id}")
            print(f"     Enrolled courses: {', '.join(enrolled_courses) if enrolled_courses else 'None'}")
        except:
            print(f"ID {user_id:3}: Not found")

if __name__ == "__main__":
    main()
