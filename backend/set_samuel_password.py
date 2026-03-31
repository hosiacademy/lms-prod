"""
Set Samuel Mokoena's password to Samuel@Hosi2026!
Usage: python set_samuel_password.py
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

email = 'samuel.mokoena@hosiacademy.africa'
password = 'Samuel@Hosi2026!'

try:
    user = User.objects.get(email=email)
    user.set_password(password)
    user.save()
    print(f'✅ SUCCESS: Password for {email} has been set to: {password}')
    print(f'   User ID: {user.id}')
    print(f'   Role: {user.role_id}')
    print(f'   Is Superuser: {user.is_superuser}')
    print(f'   Is Active: {user.is_active}')
except User.DoesNotExist:
    print(f'❌ ERROR: User {email} not found in database')
    print('\nCreating user...')
    user = User.objects.create_superuser(
        username='samuel.mokoena',
        email=email,
        password=password,
        first_name='Samuel',
        last_name='Mokoena',
        name='Samuel Mokoena',
        role_id=1,
        is_staff=True,
        is_active=True,
    )
    print(f'✅ CREATED: {email} with password: {password}')
    print(f'   User ID: {user.id}')
    print(f'   Role: Superuser (role_id=1)')
