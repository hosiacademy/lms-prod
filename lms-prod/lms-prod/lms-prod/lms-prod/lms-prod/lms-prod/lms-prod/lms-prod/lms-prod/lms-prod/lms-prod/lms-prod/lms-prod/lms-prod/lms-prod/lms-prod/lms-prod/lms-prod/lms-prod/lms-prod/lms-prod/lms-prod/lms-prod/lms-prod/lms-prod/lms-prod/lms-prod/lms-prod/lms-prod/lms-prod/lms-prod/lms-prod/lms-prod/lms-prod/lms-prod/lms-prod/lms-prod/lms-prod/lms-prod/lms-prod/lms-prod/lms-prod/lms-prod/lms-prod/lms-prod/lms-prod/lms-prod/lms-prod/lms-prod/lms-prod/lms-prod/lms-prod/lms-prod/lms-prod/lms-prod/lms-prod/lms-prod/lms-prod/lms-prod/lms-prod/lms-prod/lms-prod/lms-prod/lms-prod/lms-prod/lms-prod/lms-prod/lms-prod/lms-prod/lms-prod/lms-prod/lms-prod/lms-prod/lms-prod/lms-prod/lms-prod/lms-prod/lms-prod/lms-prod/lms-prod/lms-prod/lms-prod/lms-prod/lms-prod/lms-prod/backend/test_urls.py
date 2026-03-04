#!/usr/bin/env python
"""Quick script to test profile picture URLs"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.conf import settings

User = get_user_model()

print("\n=== TESTING PROFILE PICTURE URLS ===\n")

users = User.objects.all()[:5]

print(f"MEDIA_ROOT: {settings.MEDIA_ROOT}")
print(f"MEDIA_URL: {settings.MEDIA_URL}")
print()

for user in users:
    pic_url = user.get_profile_picture_url()
    print(f"User: {user.username}")
    print(f"  Gender: {user.gender}")
    print(f"  Image field: {user.image}")
    print(f"  URL returned: {pic_url}")

    # Check if file exists
    if user.image and not user.image.startswith('http'):
        file_path = os.path.join(settings.MEDIA_ROOT, user.image)
        exists = os.path.exists(file_path)
        print(f"  File exists: {exists}")
        if not exists:
            print(f"  [ERROR] File not found: {file_path}")
    print()

print("\n=== CHECKING DEFAULT IMAGES ===\n")
defaults_dir = os.path.join(settings.MEDIA_ROOT, 'profiles', 'defaults')
if os.path.exists(defaults_dir):
    files = os.listdir(defaults_dir)
    print(f"✓ Defaults directory exists: {defaults_dir}")
    print(f"  Files: {', '.join(files)}")
else:
    print(f"✗ Defaults directory NOT FOUND: {defaults_dir}")

print("\n=== TESTING WITH REQUEST CONTEXT ===\n")
# Simulate request
class FakeRequest:
    def build_absolute_uri(self, path):
        return f"http://localhost:8000{path}"

fake_request = FakeRequest()
test_user = users[0]
url_with_request = test_user.get_profile_picture_url(fake_request)
print(f"URL with request context: {url_with_request}")
