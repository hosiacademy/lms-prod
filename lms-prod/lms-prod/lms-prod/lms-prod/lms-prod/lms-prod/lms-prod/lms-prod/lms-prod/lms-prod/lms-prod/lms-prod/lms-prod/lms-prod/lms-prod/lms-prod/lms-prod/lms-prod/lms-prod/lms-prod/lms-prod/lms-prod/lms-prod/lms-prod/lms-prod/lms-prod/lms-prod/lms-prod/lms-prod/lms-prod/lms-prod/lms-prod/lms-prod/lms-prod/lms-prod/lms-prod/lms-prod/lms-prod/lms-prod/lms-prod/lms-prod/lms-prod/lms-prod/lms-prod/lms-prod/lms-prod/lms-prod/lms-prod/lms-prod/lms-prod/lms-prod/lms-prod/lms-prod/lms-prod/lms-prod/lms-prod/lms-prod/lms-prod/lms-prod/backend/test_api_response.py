#!/usr/bin/env python
"""Test what the API actually returns"""
import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.test import RequestFactory
from django.contrib.auth import get_user_model
from apps.users.serializers import UserSerializer

User = get_user_model()

# Create fake request
factory = RequestFactory()
request = factory.get('/api/v1/profiles/')
request.META['HTTP_HOST'] = 'localhost:8000'
request.META['wsgi.url_scheme'] = 'http'

print("\n=== TESTING API SERIALIZER OUTPUT ===\n")

# Get a user
user = User.objects.first()

# Serialize with request context
serializer = UserSerializer(user, context={'request': request})
data = serializer.data

print(f"User: {user.username}")
print(f"Gender: {user.gender}")
print(f"Image field in DB: {user.image}")
print()
print("=== SERIALIZED OUTPUT ===")
print(json.dumps({
    'id': data['id'],
    'username': data['username'],
    'gender': data['gender'],
    'profile_picture': data['profile_picture'],
    'intro_video_url': data.get('intro_video_url'),
}, indent=2))

print("\n=== TESTING MULTIPLE USERS ===\n")

users = User.objects.all()[:3]
serializer = UserSerializer(users, many=True, context={'request': request})

for user_data in serializer.data:
    print(f"{user_data['username']:30} -> {user_data['profile_picture']}")
