import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.users.models import User
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import make_password

# Get the user
user = User.objects.get(email='tariro.moyo.zimbabwe@learner.hosiacademy.co.za')
print(f"User found: {user.name}")
print(f"Email: {user.email}")
print(f"Is active: {user.is_active}")
print(f"Password hash (first 60 chars): {user.password[:60]}")

# Try to authenticate
authenticated_user = authenticate(username='tariro.moyo.zimbabwe@learner.hosiacademy.co.za', password='teststudent')
if authenticated_user:
    print("\n✅ Authentication SUCCESS")
    print(f"Authenticated user: {authenticated_user.name}")
else:
    print("\n❌ Authentication FAILED")
    print("\nGenerating new password hash...")
    new_hash = make_password('teststudent')
    print(f"New hash: {new_hash[:60]}...")
    
    # Update the password
    user.set_password('teststudent')
    user.save()
    print("✅ Password updated using Django's set_password method")
    
    # Try again
    authenticated_user2 = authenticate(username='tariro.moyo.zimbabwe@learner.hosiacademy.co.za', password='teststudent')
    if authenticated_user2:
        print("✅ Authentication now SUCCESS")
    else:
        print("❌ Still FAILED after update")
