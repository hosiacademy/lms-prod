"""
Takawira Mazando - Instructor Setup
====================================
Creates instructor account and assigns to 4 Learnerships.
Test case similar to Richard Masukume (Student).
"""
import os
import django
from django.utils import timezone
from django.contrib.auth.hashers import make_password

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.users.models import User
from apps.learnerships.models import LearnershipProgramme, LearnershipEnrollment

def setup():
    email = 'takawira.mazando@hosiacademy.co.za'
    password = 'Instructor@2026!'
    
    print("=" * 70)
    print("TAKAWIRA MAZANDO - INSTRUCTOR SETUP")
    print("=" * 70)
    
    # Check if user exists
    user = User.objects.filter(email=email).first()
    
    if user:
        print(f"\n⚠️  User exists: {user.name} (role_id={user.role_id})")
        if user.role_id != 2:
            print(f"   Updating role to Instructor (role_id=2)...")
            user.role_id = 2
            user.save()
            print("   ✓ Role updated!")
    else:
        print("\n📝 Creating instructor account...")
        user = User.objects.create(
            username='takawira.mazando',
            email=email,
            password=make_password(password),
            first_name='Takawira',
            last_name='Mazando',
            name='Takawira Mazando',
            role_id=2,  # Instructor
            is_active=True,
            email_verify='1',
            phone='+27 11 123 4567',
            headline='Senior AI & Machine Learning Instructor',
            about='Experienced instructor specializing in AI, Machine Learning, and Data Science.',
        )
        print(f"   ✓ User created with ID: {user.id}")
    
    # Assign to 4 Learnerships
    learnership_ids = [1, 2, 3, 4]
    print(f"\n📚 Assigning to {len(learnership_ids)} Learnerships...")
    
    for lp_id in learnership_ids:
        lp = LearnershipProgramme.objects.filter(id=lp_id, active=True).first()
        if lp:
            enrollment, created = LearnershipEnrollment.objects.get_or_create(
                user=user,
                programme=lp,
                defaults={'active': True}
            )
            if created:
                print(f"   ✓ Assigned to: {lp.title}")
            else:
                print(f"   ⚠️  Already assigned to: {lp.title}")
        else:
            print(f"   ⚠️  Learnership ID {lp_id} not found")
    
    print("\n" + "=" * 70)
    print("✅ SETUP COMPLETE!")
    print("=" * 70)
    print(f"\n📋 Login Credentials:")
    print(f"   Email:    {email}")
    print(f"   Password: {password}")
    print(f"   Role:     Instructor (role_id=2)")
    print(f"\n🎓 Takawira can now sign in to the Instructor Portal!")
    print("=" * 70 + "\n")

if __name__ == '__main__':
    setup()
