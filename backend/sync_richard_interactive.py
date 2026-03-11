
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.users.models import User
from apps.aicerts_integration.services import SSOService, EnrollmentSyncService
from apps.aicerts_courses.models import AiCertsCourse

def sync_richard():
    try:
        user = User.objects.get(id=37)  # Richard Masukume's actual ID
        print(f"Syncing user: {user.email}")
        
        # 1. Create user on AICerts if needed
        if not user.aicerts_user_id:
            print("Creating user on AICERTs...")
            result = SSOService.create_user(
                email=user.email,
                first_name=user.first_name or "Richard",
                last_name=user.last_name or "Masukume"
            )
            user.aicerts_user_id = result.get('id')
            user.save()
            print(f"Created AICerts User ID: {user.aicerts_user_id}")
        else:
            print(f"User already has AICerts ID: {user.aicerts_user_id}")
            
        # 2. Check enrollments
        from apps.aicerts_integration.models import AICertsEnrollment
        enrollments = AICertsEnrollment.objects.filter(user=user)
        for e in enrollments:
            print(f"Processing enrollment: {e.course.title}")
            # Ensure it's synced on AICerts
            try:
                res = SSOService.enroll_user(
                    aicerts_user_id=user.aicerts_user_id,
                    course_id=e.course.lms_course_id,  # Use Moodle course ID, not WordPress product ID
                    email=user.email
                )
                e.mark_synced()
                print(f"Successfully synced enrollment for {e.course.title}")
            except Exception as ex:
                print(f"Failed to sync enrollment {e.course.title}: {ex}")
                
    except Exception as e:
        print(f"Overall sync failed: {e}")

if __name__ == "__main__":
    sync_richard()
