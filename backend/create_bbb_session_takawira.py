#!/usr/bin/env python
"""
Create BBB Live Session for Takawira Mazando's AI Developer Program
Scheduled for today 4pm-5pm (16:00-17:00)
Students: Sam Mokoena & Richard Masukume
"""

import os
import sys
import django
import uuid
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
sys.path.insert(0, '/home/tk/lms-prod/backend')
django.setup()

from django.db import connection
from django.utils import timezone
from apps.bbb_integration.models import BBBServer, LiveSession, SessionInvitation
from apps.bbb_integration.services import InstructorSessionManager
from apps.bbb_integration.email_service import BBBSessionEmailService
from apps.payments.services.sms_service import sms_service

print('='*70)
print('CREATING BBB LIVE SESSION')
print('='*70)

# Get current date/time
now = timezone.localtime()
session_date = now.date()

# Schedule for 4pm-5pm today
scheduled_start = timezone.make_aware(datetime.combine(session_date, datetime.strptime('16:00', '%H:%M').time()))
scheduled_end = scheduled_start + timedelta(hours=1)

print(f'\nSession Time: {scheduled_start.strftime("%Y-%m-%d %H:%M")} - {scheduled_end.strftime("%H:%M")} SAST')

# Get instructor (Takawira Mazando)
from apps.users.models import User
instructor = User.objects.get(id=1)
print(f'Instructor: {instructor.get_full_name()} ({instructor.email})')

# Get students enrolled in Takawira's courses
students = []
with connection.cursor() as cursor:
    cursor.execute('''
        SELECT DISTINCT u.id, u.first_name, u.last_name, u.email, u.phone
        FROM enrollments e
        JOIN users u ON e.student_id = u.id
        WHERE e.instructor_id = 1
        AND e.student_id IN (89, 90)
        ORDER BY u.id
    ''')
    for row in cursor.fetchall():
        students.append({
            'id': row[0],
            'name': f'{row[1]} {row[2]}',
            'email': row[3],
            'phone': row[4],
        })

print(f'Students: {len(students)}')
for s in students:
    print(f'  - {s["name"]} ({s["email"]}, {s["phone"]})')

# Check if BBB server exists, create if not
bbb_server, created = BBBServer.objects.get_or_create(
    name='Hosi Academy BBB',
    defaults={
        'api_url': 'https://test.bbb.com/bigbluebutton/api/',
        'secret': 'test-secret-key',
        'is_active': True,
        'current_load': 0,
        'max_load': 100,
    }
)

if created:
    print(f'\n✓ Created BBB Server: {bbb_server.name}')
else:
    print(f'\n✓ Using BBB Server: {bbb_server.name}')

# Create Live Session
session_title = '🎓 Live Session: AI Developer Program with Takawira Mazando'
meeting_id = f'ai-dev-{uuid.uuid4().hex[:8]}'

session = LiveSession.objects.create(
    instructor=instructor,
    course_id=7,  # AI Developer Learnership
    course_type='learnership',
    title=session_title,
    description='Live interactive session covering AI Developer concepts, Q&A, and practical exercises.',
    scheduled_start=scheduled_start,
    scheduled_end=scheduled_end,
    bbb_server=bbb_server,
    status='scheduled',
    meeting_id=meeting_id,
    attendee_password='student123',
    moderator_password='instructor123',
    max_participants=50,
    record=True,
    auto_start_recording=True,
    welcome_message=f'Welcome to {session_title}!',
    metadata={
        'program': 'AI Developer Program',
        'instructor_name': instructor.get_full_name(),
        'student_count': len(students),
    }
)

print(f'\n✓ BBB Session Created!')
print(f'  Session ID: {session.id}')
print(f'  Meeting ID: {session.meeting_id}')
print(f'  Title: {session.title}')
print(f'  Start: {session.scheduled_start.strftime("%Y-%m-%d %H:%M")}')
print(f'  End: {session.scheduled_end.strftime("%H:%M")}')
print(f'  Status: {session.status}')

# Send invitations to students
print(f'\n--- Sending Invitations ---')

base_url = 'https://www.hosiacademy.africa'
session_join_url = f'{base_url}/bbb/session/{session.id}/'

for student in students:
    print(f'\nInviting: {student["name"]} ({student["email"]})')
    
    # Create invitation record
    invitation, created = SessionInvitation.objects.get_or_create(
        session=session,
        email=student['email'],
        defaults={
            'student_name': student['name'],
            'status': 'sent',
            'invitation_token': uuid.uuid4().hex,
        }
    )
    
    # Send Email Invitation
    try:
        BBBSessionEmailService.send_session_invitation(invitation, session)
        print(f'  ✓ Email invitation sent')
    except Exception as e:
        print(f'  ✗ Email failed: {e}')
    
    # Send WhatsApp Invitation
    try:
        whatsapp_message = f'''📺 Live Session Invitation!

Dear {student['name']},

You're invited to a live BBB session:

🎓 {session_title}
📅 Date: {session.scheduled_start.strftime("%A, %d %B %Y")}
🕐 Time: {session.scheduled_start.strftime("%H:%M")} - {session.scheduled_end.strftime("%H:%M")}
👨‍🏫 Instructor: {instructor.get_full_name()}

Join URL: {session_join_url}

Please join on time!

🌐 https://www.hosiacademy.africa/'''
        
        result = sms_service.send_sms(student['phone'], whatsapp_message)
        if result.get('success'):
            print(f'  ✓ WhatsApp sent! SID: {result["message_sid"]}')
        else:
            print(f'  ✗ WhatsApp failed: {result.get("error")}')
    except Exception as e:
        print(f'  ✗ WhatsApp failed: {e}')

# Send notification to instructor
print(f'\n--- Instructor Notification ---')
try:
    instructor_message = f'''📺 BBB Session Created!

Dear {instructor.get_full_name()},

Your live session has been scheduled:

🎓 {session_title}
📅 {session.scheduled_start.strftime("%A, %d %B %Y")}
🕐 {session.scheduled_start.strftime("%H:%M")} - {session.scheduled_end.strftime("%H:%M")}
👥 Students Invited: {len(students)}

Moderator Join URL will be available in your instructor dashboard.

🌐 https://www.hosiacademy.africa/instructor/dashboard'''
    
    result = sms_service.send_sms(instructor.phone or '+27672319200', instructor_message)
    if result.get('success'):
        print(f'✓ Instructor notification sent! SID: {result["message_sid"]}')
    else:
        print(f'✗ Instructor notification failed: {result.get("error")}')
except Exception as e:
    print(f'✗ Instructor notification failed: {e}')

print('\n' + '='*70)
print('BBB SESSION SETUP COMPLETE!')
print('='*70)
print(f'\nSession Details:')
print(f'  ID: {session.id}')
print(f'  Title: {session.title}')
print(f'  Time: {session.scheduled_start.strftime("%H:%M")} - {session.scheduled_end.strftime("%H:%M")} SAST')
print(f'  Instructor: {instructor.get_full_name()}')
print(f'  Students Invited: {len(students)}')
print(f'  Join URL: {session_join_url}')
print('='*70)
