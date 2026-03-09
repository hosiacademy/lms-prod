#!/usr/bin/env python
"""
FIX: Instructor Dashboard - Load real students from masterclass enrollments
"""

import os
import sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
sys.path.insert(0, '/home/tk/lms-prod/backend')

import django
django.setup()

from apps.facilitators.views import FacilitatorProfileViewSet
from apps.facilitators.models import FacilitatorProfile
from apps.users.models import User
from apps.enrollments.models import ProvisionalEnrollment
from apps.masterclasses.models import Masterclass
from apps.communication.models import ChatRoom, Message as CommMessage
from apps.communication.services import ChatRoomService
from django.utils import timezone

print("="*70)
print("FIXING INSTRUCTOR DASHBOARD")
print("="*70)

# Get Takawira
takawira = User.objects.get(email='takawira.mazando@hosiacademy.co.za')
print(f"\nInstructor: {takawira.first_name} {takawira.last_name}")

# Get profile
profile = FacilitatorProfile.objects.get(user=takawira)
print(f"Facilitator ID: {profile.facilitator_id}")

# Get all masterclass enrollments
enrollments = ProvisionalEnrollment.objects.filter(
    enrollment_type='masterclass',
    status__in=['confirmed', 'provisional']
).select_related('user').distinct('user')

print(f"\nTotal enrolled students: {enrollments.count()}")

for e in enrollments:
    student = e.user
    print(f"  - {student.first_name} {student.last_name} ({student.email})")
    
    # Ensure chat room exists
    try:
        room = ChatRoomService.get_or_create_instructor_student_chat(
            instructor=takawira,
            student=student
        )
        print(f"    Chat room: {room.id if room else 'Created'}")
    except Exception as ex:
        print(f"    Chat room error: {ex}")

# Verify chat rooms
print("\nVerifying chat rooms...")
for e in enrollments:
    student = e.user
    rooms = ChatRoom.objects.filter(
        participants__user=student,
        chat_type='one_on_one'
    ).filter(
        participants__user=takawira
    )
    print(f"  {student.first_name}: {rooms.count()} chat room(s)")

print("\n" + "="*70)
print("DASHBOARD FIX COMPLETE")
print("="*70)

# Test the dashboard endpoint
print("\nTesting dashboard endpoint...")
from rest_framework.test import APIRequestFactory
from rest_framework.request import Request

factory = APIRequestFactory()
request = factory.get('/api/v1/facilitators/profiles/dashboard/')
request.user = takawira

drf_request = Request(request)

viewset = FacilitatorViewSet()
viewset.request = drf_request
viewset.format_kwarg = None

try:
    response = viewset.dashboard(drf_request)
    data = response.data
    
    print(f"\nDashboard Response:")
    print(f"  Courses: {len(data.get('courses', []))}")
    print(f"  Students: {len(data.get('students', []))}")
    print(f"  Unread messages: {data.get('stats', {}).get('unread_messages', 0)}")
    
    if data.get('students'):
        print(f"\nStudents in dashboard:")
        for s in data['students'][:10]:
            print(f"  - {s.get('name')} ({s.get('email')})")
            print(f"    Chat room: {s.get('chat_room_id')}")
            print(f"    Unread: {s.get('unread_count')}")
    
    print("\n✓ Dashboard working!")
except Exception as e:
    print(f"\n✗ Dashboard error: {e}")
    import traceback
    traceback.print_exc()
