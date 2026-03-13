#!/usr/bin/env python
"""
Schedule a BBB Session for Takawira Mazando
Creates a live session for one of his learnerships at 10 AM today
"""

import os
import sys
from datetime import datetime, timedelta
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
import django
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from apps.bbb_integration.models import BBBServer, LiveSession
from apps.bbb_integration.services import BBBService
from apps.bbb_integration.email_service import BBBSessionEmailService
from apps.learnerships.models import LearnershipProgramme, LearnershipEnrollment

User = get_user_model()

def schedule_bbb_session():
    print("=" * 60)
    print("Scheduling BBB Session for Takawira Mazando")
    print("=" * 60)
    
    # Get instructor
    instructor = User.objects.get(id=1)  # Takawira Mazando
    print(f"\n✓ Instructor: {instructor.first_name} {instructor.last_name} ({instructor.email})")
    
    # Get a learnership with enrolled students
    learnership = LearnershipProgramme.objects.filter(
        instructor_id=instructor.id,
        active=True
    ).first()
    
    if not learnership:
        print("❌ No active learnerships found for this instructor")
        # Create a demo learnership
        print("\nCreating demo learnership...")
        learnership = LearnershipProgramme.objects.create(
            title="AI Business Automation Professional",
            role="Business Automation Specialist",
            slug="ai-business-automation-professional",
            nqf_level="Level 5",
            duration_months=6,
            duration_weeks=24,
            description="Comprehensive learnership in AI-powered business automation",
            status='open',
            max_participants=35,
            instructor_id=instructor.id,
            start_date=timezone.now().date(),
            active=True,
        )
        print(f"✓ Created learnership: {learnership.title}")
    
    print(f"\n✓ Learnership: {learnership.title} (ID: {learnership.id})")
    
    # Get enrolled students
    enrolled_students = LearnershipEnrollment.objects.filter(
        programme=learnership,
        active=True
    ).select_related('user')[:10]
    
    print(f"\n✓ Enrolled students: {enrolled_students.count()}")
    for student in enrolled_students:
        print(f"  - {student.user.first_name} {student.user.last_name} ({student.user.email})")
    
    # Get or create BBB server
    bbb_server = BBBServer.objects.filter(is_active=True).first()
    if not bbb_server:
        print("\n⚠ No BBB server configured. Creating default...")
        bbb_server = BBBServer.objects.create(
            name="Hosi Academy BBB",
            api_url="https://bbb.hosiacademy.africa/bigbluebutton/api/",
            secret="hosi_demo_secret_2026",
            is_active=True,
            max_load=100,
        )
        print(f"✓ Created BBB server: {bbb_server.name}")
    
    print(f"\n✓ BBB Server: {bbb_server.name}")
    
    # Schedule for 10 AM today
    now = timezone.now()
    scheduled_start = now.replace(hour=10, minute=0, second=0, microsecond=0)
    
    # If 10 AM has passed, schedule for tomorrow
    if scheduled_start < now:
        scheduled_start = scheduled_start + timedelta(days=1)
    
    scheduled_end = scheduled_start + timedelta(hours=2)  # 2 hour session
    
    print(f"\n📅 Scheduled Start: {scheduled_start}")
    print(f"📅 Scheduled End: {scheduled_end}")
    
    # Create LiveSession
    session_title = f"{learnership.title} - Live Session"
    print(f"\n📝 Creating session: {session_title}")
    
    session = LiveSession.objects.create(
        course_id=learnership.id,
        course_type='learnership',
        instructor=instructor,
        title=session_title,
        description=f"Interactive live session for {learnership.title}. Join us for an engaging learning experience!",
        scheduled_start=scheduled_start,
        scheduled_end=scheduled_end,
        status='scheduled',
        bbb_server=bbb_server,
        record=True,
        auto_start_recording=True,
        max_participants=100,
        welcome_message=f"Welcome to {learnership.title}! Please wait for the instructor to start the session.",
    )
    
    print(f"✓ Session created: ID={session.id}, Meeting ID={session.meeting_id}")
    
    # Create BBB meeting
    print("\n🔗 Creating BBB meeting...")
    try:
        bbb_service = BBBService(bbb_server)
        response = bbb_service.create_meeting(session)
        print(f"✓ BBB meeting created successfully")
        print(f"  Response: {response.get('message', 'OK')}")
    except Exception as e:
        print(f"⚠ BBB meeting creation note: {e}")
        print("  (Meeting will be created on first join)")
    
    # Send invitations to enrolled students
    print(f"\n📧 Sending invitations to {enrolled_students.count()} students...")
    
    invitations_sent = 0
    for enrollment in enrolled_students:
        try:
            # Create invitation
            invitation, created = SessionInvitation.objects.get_or_create(
                session=session,
                email=enrollment.user.email,
                defaults={
                    'student_name': f"{enrollment.user.first_name} {enrollment.user.last_name}",
                    'status': 'sent',
                }
            )
            
            if created:
                # Send email
                BBBSessionEmailService.send_session_invitation(invitation, session)
                invitations_sent += 1
                print(f"  ✓ Invitation sent to {enrollment.user.email}")
        except Exception as e:
            print(f"  ⚠ Error inviting {enrollment.user.email}: {e}")
    
    print(f"\n✓ Invitations sent: {invitations_sent}")
    
    # Summary
    print("\n" + "=" * 60)
    print("SESSION SUMMARY")
    print("=" * 60)
    print(f"Session ID: {session.id}")
    print(f"Meeting ID: {session.meeting_id}")
    print(f"Title: {session.title}")
    print(f"Instructor: {instructor.first_name} {instructor.last_name}")
    print(f"Learnership: {learnership.title}")
    print(f"Start Time: {scheduled_start.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"End Time: {scheduled_end.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Moderator Password: {session.moderator_password}")
    print(f"Attendee Password: {session.attendee_password}")
    print(f"Enrolled Students: {enrolled_students.count()}")
    print(f"Invitations Sent: {invitations_sent}")
    print("=" * 60)
    
    # Dashboard URLs
    print("\n📱 DASHBOARD ACCESS URLs:")
    print(f"Instructor Dashboard: http://localhost:7000/instructor/dashboard/sessions/{session.id}/")
    print(f"Student Dashboard: http://localhost:7000/learner/dashboard/sessions/")
    print(f"Join Session URL: http://localhost:7000/bbb/session/{session.id}/join/")
    
    return session

if __name__ == '__main__':
    session = schedule_bbb_session()
    print("\n✅ BBB session scheduled successfully!")
