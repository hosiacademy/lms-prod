#!/usr/bin/env python
import os
import sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
import django
django.setup()

from django.contrib.auth import get_user_model
from apps.bbb_integration.models import LiveSession, BBBServer
from apps.instructors.models import Instructor
from rest_framework.test import APIRequestFactory
from apps.bbb_integration.views import LiveSessionViewSet
from rest_framework.request import Request
from django.utils import timezone

User = get_user_model()

print("="*80)
print("BBB SESSIONS DIAGNOSTIC TEST")
print("="*80)

# TEST 1: BBB Server
print("\n" + "="*80)
print("TEST 1: BBB Server Configuration")
print("="*80)
bbb_servers = BBBServer.objects.all()
print(f"Found {bbb_servers.count()} BBB server(s)")
for server in bbb_servers:
    print(f"  - {server.name}: {server.api_url} (Active: {server.is_active})")

# TEST 2: Instructor User
print("\n" + "="*80)
print("TEST 2: Instructor User Configuration")
print("="*80)
instructor = User.objects.filter(email='takawira.mazando@hosiacademy.co.za').first()
if not instructor:
    instructor = User.objects.filter(role_id=2).first()
if instructor:
    print(f"User: {instructor.email}")
    print(f"  ID: {instructor.id}")
    print(f"  Role ID: {instructor.role_id}")
    instructor_id_attr = getattr(instructor, 'instructor_id', None)
    print(f"  instructor_id attr: {instructor_id_attr}")
    profile = Instructor.objects.filter(user=instructor).first()
    print(f"  Has Instructor Profile: {profile is not None}")
else:
    print("No instructor found!")
    sys.exit(1)

# TEST 3: Sessions
print("\n" + "="*80)
print("TEST 3: Live Sessions")
print("="*80)
sessions = LiveSession.objects.filter(instructor=instructor)
print(f"Total sessions: {sessions.count()}")
upcoming = sessions.filter(status='scheduled', scheduled_start__gte=timezone.now()).count()
live = sessions.filter(status='live').count()
past = sessions.filter(status='ended').count()
print(f"  Upcoming: {upcoming}")
print(f"  Live: {live}")
print(f"  Past: {past}")

# TEST 4: my_sessions endpoint
print("\n" + "="*80)
print("TEST 4: my_sessions Endpoint")
print("="*80)
factory = APIRequestFactory()
request = factory.get('/api/v1/bbb/sessions/my_sessions/')
request.user = instructor
drf_request = Request(request)
viewset = LiveSessionViewSet()
viewset.request = drf_request
response = viewset.my_sessions(drf_request)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.data
    print(f"  Upcoming: {len(data.get('upcoming', []))}")
    print(f"  Live: {len(data.get('live', []))}")
    print(f"  Past: {len(data.get('past', []))}")
else:
    print(f"Error: {response.data}")

# TEST 5: Permission Check
print("\n" + "="*80)
print("TEST 5: Permission Check")
print("="*80)
instructor_id = getattr(instructor, 'instructor_id', None)
has_sessions = LiveSession.objects.filter(instructor=instructor).exists()
print(f"  instructor_id: {instructor_id}")
print(f"  Has sessions: {has_sessions}")
print(f"  Check passes: {(instructor_id or has_sessions)}")

print("\n" + "="*80)
print("DIAGNOSTIC COMPLETE")
print("="*80)
