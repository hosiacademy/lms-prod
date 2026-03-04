import os
import django
import sys
from django.utils import timezone
import traceback
import random
import string

# Setup Django
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.users.models import User
from apps.aicerts_courses.models import AiCertsCourse
from apps.masterclasses.models import Masterclass
from apps.aicerts_integration.services import EnrollmentSyncService, SSOService
from apps.aicerts_integration.models import AICertsEnrollment
from apps.enrollments.models import ProvisionalEnrollment

def create_richard():
    print("--- Starting Richard Masukume Setup ---")
    
    # 1. Create User
    email = "richard.masukume@gmail.com"
    username = "richardm"
    
    try:
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': username,
                'first_name': 'Richard',
                'last_name': 'Masukume',
                'name': 'Richard Masukume',
                'role_id': 3, # Student
                'email_verify': '1',
                'email_verified_at': timezone.now(),
            }
        )
        
        if created:
            user.set_password('Richard@2026')
            user.save()
            print(f"SUCCESS: Created local user: {user.email}")
        else:
            if not user.email_verified_at:
                user.email_verified_at = timezone.now()
                user.save()
            print(f"INFO: User {user.email} already exists")
    except Exception as e:
        print(f"ERROR: Creating user: {e}")
        traceback.print_exc()
        return

    # 2. Create AICerts account for him
    try:
        if not user.aicerts_user_id:
            print(f"PROMPT: Creating AICerts account for {user.email}...")
            result = SSOService.create_user(
                email=user.email,
                first_name=user.first_name,
                last_name=user.last_name
            )
            user.aicerts_user_id = result.get('id')
            user.save()
            print(f"SUCCESS: Created AICerts user ID: {user.aicerts_user_id}")
        else:
            print(f"INFO: Already has AICerts user ID: {user.aicerts_user_id}")
    except Exception as e:
        print(f"ERROR: Creating AICerts user: {e}")
        # traceback.print_exc()

    # 3. Enroll in AICerts Courses
    print("PROMPT: Enrolling in AICerts courses...")
    courses_to_enroll = [14800, 14801, 14802]
    for ext_id in courses_to_enroll:
        try:
            course = AiCertsCourse.objects.get(external_id=ext_id)
            if not AICertsEnrollment.objects.filter(user=user, course=course).exists():
                print(f"DEBUG: Attempting enrollment in {course.title}...")
                EnrollmentSyncService.enroll_user_in_course(user, course)
                print(f"SUCCESS: Enrolled {user.email} in course: {course.title}")
            else:
                print(f"INFO: Already enrolled in course: {course.title}")
        except AiCertsCourse.DoesNotExist:
            print(f"WARNING: Course {ext_id} not found in local DB")
        except Exception as e:
            print(f"ERROR: Enrolling in course {ext_id}: {e}")
            # traceback.print_exc()

    # 4. Enroll in Masterclasses
    print("PROMPT: Enrolling in Masterclasses...")
    masterclasses_to_enroll = [33, 34]
    for m_id in masterclasses_to_enroll:
        try:
            masterclass = Masterclass.objects.get(id=m_id)
            print(f"DEBUG: Checking masterclass enrollment for {masterclass.title}...")
            
            # Use filter instead of get_or_create to check existence manually to avoid complex lookup
            existing = ProvisionalEnrollment.objects.filter(
                user=user, 
                enrollment_type='masterclass', 
                metadata__masterclass_id=masterclass.id
            ).first()
            
            if not existing:
                # Generate unique ref code
                ref_code = f"CONF-{user.id}-{m_id}-" + ''.join(random.choices(string.ascii_uppercase, k=4))
                
                ProvisionalEnrollment.objects.create(
                    user=user,
                    enrollment_type='masterclass',
                    programme=None,
                    status='confirmed',
                    expires_at=timezone.now() + timezone.timedelta(days=365),
                    metadata={'masterclass_id': masterclass.id, 'masterclass_title': masterclass.title},
                    reference_code=ref_code
                )
                print(f"SUCCESS: Created masterclass enrollment record for: {masterclass.title}")
            else:
                print(f"INFO: Masterclass enrollment record already exists for: {masterclass.title}")
        except Masterclass.DoesNotExist:
            print(f"WARNING: Masterclass {m_id} not found")
        except Exception as e:
            print(f"ERROR: Enrolling in masterclass {m_id}: {e}")
            traceback.print_exc()

    print("--- Richard Masukume Setup Complete ---")

if __name__ == "__main__":
    create_richard()
