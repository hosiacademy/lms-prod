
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

def debug_enrollments():
    print("--- Debugging ProvisionalEnrollment ---")
    
    # 1. Inspect Model Fields
    print("Fields:")
    try:
        for field in ProvisionalEnrollment._meta.get_fields():
            print(f"- {field.name}: {field.get_internal_type()}")
    except Exception as e:
        print(f"Error inspecting fields: {e}")

    # 2. Check existing with empty ref code
    try:
        empty_refs = ProvisionalEnrollment.objects.filter(reference_code='').count()
        print(f"Rows with empty reference_code: {empty_refs}")
        
        null_refs = ProvisionalEnrollment.objects.filter(reference_code__isnull=True).count()
        print(f"Rows with NULL reference_code: {null_refs}")
    except Exception as e:
        print(f"Error checking existing rows: {e}")

    # 3. List existing users
    print("Existing Users:")
    try:
        users = User.objects.filter(email__icontains="richard")
        if users.exists():
            for u in users:
                print(f"User: {u.id} - {u.email}")
        else:
            print("No users found matching 'richard'")
            
            # Create user if missing
            print("Creating Richard Masukume...")
            try:
                user, created = User.objects.get_or_create(
                    email="richard.masukume@gmail.com",
                    defaults={
                        'username': 'richardm',
                        'first_name': 'Richard',
                        'last_name': 'Masukume',
                        'name': 'Richard Masukume',
                        'role_id': 3,
                        'email_verify': '1',
                        'email_verified_at': timezone.now()
                    }
                )
                if created:
                    user.set_password('Richard@2026')
                    user.save()
                    print(f"Created user ID: {user.id}")
                else:
                    print(f"User already exists ID: {user.id}")
            except Exception as e:
                print(f"Error creating user: {e}")
                traceback.print_exc()
    except Exception as e:
        print(f"Error listing users: {e}")

    # 4. List existing masterclasses
    print("Existing Masterclasses:")
    try:
        mcs = Masterclass.objects.all()[:5]
        for m in mcs:
            print(f"Masterclass: {m.id} - {m.title}")
            
        m33 = Masterclass.objects.filter(id=33).first()
        if m33:
            print(f"Masterclass 33 Found: {m33.title}")
        else:
            print("Masterclass 33 NOT FOUND")
    except Exception as e:
        print(f"Error listing masterclasses: {e}")

    # 5. Try creation
    print("Trying Creation...")
    try:
        user = User.objects.get(email="richard.masukume@gmail.com")
        masterclass = Masterclass.objects.filter(id=33).first()
        
        if not masterclass:
            print("Cannot proceed without Masterclass 33")
            return
            
        ref_code = f"TEST-{random.randint(1000,9999)}"
        print(f"Attempting with ref_code: {ref_code}")
        
        pe = ProvisionalEnrollment.objects.create(
            user=user,
            enrollment_type='masterclass',
            programme=None, # Explicitly None for masterclass
            # payment_transaction=None, # Assuming nullable
            status='confirmed',
            expires_at=timezone.now() + timezone.timedelta(days=365),
            metadata={'masterclass_id': masterclass.id},
            reference_code=ref_code
        )
        print(f"SUCCESS: Created ID {pe.id}")
    except Exception as e:
        print(f"ERROR creating provisional enrollment: {e}")
        # print sql if possible
        traceback.print_exc()

if __name__ == "__main__":
    debug_enrollments()
