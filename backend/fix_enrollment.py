
import os
import django
import sys
from django.utils import timezone
import random
import string
import traceback

# Setup Django
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.enrollments.models import ProvisionalEnrollment
from apps.users.models import User
from apps.masterclasses.models import Masterclass
from apps.aicerts_courses.models import AiCertsCourse
from apps.aicerts_integration.services import EnrollmentSyncService, SSOService
from apps.aicerts_integration.models import AICertsEnrollment

def fix_enrollment():
    log_file = open("fix_log.txt", "w", encoding="utf-8")
    
    def log(msg):
        print(msg)
        log_file.write(str(msg) + "\n")

    log("--- User Setup & Enrollment Fix for Richard ---")
    
    # 1. Create User
    log("Step 1: Get or Create User...")
    email = "richard.masukume@gmail.com"
    username = "richardm"
    
    try:
        user = User.objects.get(email=email)
        log(f"User Exists: {user.id}")
    except User.DoesNotExist:
        log("User not found. Creating via create_user...")
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password='Richard@2026',
                # Let defaults handle everything else initially to isolate issue
                # first_name='Richard',
                # last_name='Masukume',
                # role_id=3,
                # email_verify='1',
                # email_verified_at=timezone.now()
            )
            # Update fields separately if needed
            user.first_name = 'Richard'
            user.last_name = 'Masukume'
            user.name = 'Richard Masukume'
            user.role_id = 3
            user.email_verify = '1'
            user.email_verified_at = timezone.now()
            user.save()
            
            log(f"User Created: {user.id}")
        except Exception as e:
            log(f"User Creation Error: {e}")
            traceback.print_exc(file=log_file) # Write full traceback to log file
            log_file.close()
            return

    # 2. Cleanup existing provisional enrollments
    log("Step 2: Cleanup Provisional Enrollments...")
    try:
        qs = ProvisionalEnrollment.objects.filter(user=user, enrollment_type='masterclass')
        count = qs.count()
        if count > 0:
            qs.delete()
            log(f"Deleted {count} existing enrollments.")
        else:
            log("No existing enrollments found.")
    except Exception as e:
        log(f"Cleanup Error: {e}")
        traceback.print_exc(file=log_file)

    # 3. Create fresh enrollment for Masterclass 33
    log("Step 3: Create Masterclass Enrollment...")
    masterclass_id = 33
    try:
        masterclass = Masterclass.objects.get(id=masterclass_id)
        
        # Generate ref code - ensure not empty
        ref_code = f"CONF-{user.id}-{masterclass_id}-" + ''.join(random.choices(string.ascii_uppercase, k=6))
        
        pe = ProvisionalEnrollment.objects.create(
            user=user,
            enrollment_type='masterclass',
            programme=None, # Explicitly NONE
            status='confirmed',
            expires_at=timezone.now() + timezone.timedelta(days=365),
            metadata={'masterclass_id': masterclass.id, 'masterclass_title': masterclass.title},
            reference_code=ref_code
        )
        log(f"SUCCESS: Enrollment Created ID {pe.id} with Ref {ref_code}")
        
    except Masterclass.DoesNotExist:
        log(f"Error: Masterclass {masterclass_id} not found.")
    except Exception as e:
        log(f"Enrollment Error: {e}")
        traceback.print_exc(file=log_file)

    # 4. Enroll in AICerts Courses
    log("Step 4: Enroll in AICerts Courses...")
    courses_to_enroll = [14800, 14801, 14802]
    # Check current enrollments first
    
    for ext_id in courses_to_enroll:
        try:
            course = AiCertsCourse.objects.get(external_id=ext_id)
            if not AICertsEnrollment.objects.filter(user=user, course=course).exists():
                EnrollmentSyncService.enroll_user_in_course(user, course)
                log(f"Enrolled in AICerts Course: {course.title}")
            else:
                log(f"Already enrolled in AICerts Course: {course.title}")
        except AiCertsCourse.DoesNotExist:
            log(f"Warning: AICerts Course {ext_id} not found.")
        except Exception as e:
            log(f"AICerts Enrollment Error: {e}")
            traceback.print_exc(file=log_file)

    # 5. Set AICerts User ID
    log("Step 5: Set AICerts User ID...")
    try:
        if not user.aicerts_user_id:
            log("Creating AICerts user...")
            result = SSOService.create_user(
                email=user.email,
                first_name=user.first_name,
                last_name=user.last_name
            )
            # SSOService.create_user returns dict with 'id'
            user.aicerts_user_id = result.get('id')
            user.save()
            log(f"Set AICerts User ID: {user.aicerts_user_id}")
        else:
             log(f"AICerts User ID exists: {user.aicerts_user_id}")
    except Exception as e:
        log(f"AICerts User Setup Error: {e}")
        traceback.print_exc(file=log_file)

    log_file.close()

if __name__ == "__main__":
    fix_enrollment()
