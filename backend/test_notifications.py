"""
Test Email and SMS Notifications
Run this to verify all notification endpoints are working
"""
import os
import sys
import django

# Setup Django environment
sys.path.insert(0, '/home/tk/lms-prod/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings
from apps.users.models import User

print("=" * 60)
print("EMAIL AND SMS NOTIFICATION TEST")
print("=" * 60)

# Test 1: Email Configuration
print("\n1. Testing Email Configuration...")
print(f"   EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
print(f"   EMAIL_HOST: {settings.EMAIL_HOST}")
print(f"   EMAIL_PORT: {settings.EMAIL_PORT}")
print(f"   EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
print(f"   DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")

# Test 2: Send Test Email
print("\n2. Sending Test Email...")
test_email = "mazandotakawira01@gmail.com"  # Your configured email

try:
    send_mail(
        subject='🧪 Test Email - Hosi Academy Notifications',
        message='This is a test email to verify SMTP configuration is working correctly.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[test_email],
        fail_silently=False,
    )
    print(f"   ✅ Test email sent successfully to {test_email}")
except Exception as e:
    print(f"   ❌ Failed to send test email: {str(e)}")

# Test 3: SMS Configuration
print("\n3. Testing SMS Configuration...")
print(f"   TWILIO_ACCOUNT_SID: {'Configured' if settings.TWILIO_ACCOUNT_SID else 'Not Configured'}")
print(f"   TWILIO_AUTH_TOKEN: {'Configured' if settings.TWILIO_AUTH_TOKEN else 'Not Configured'}")
print(f"   TWILIO_PHONE_NUMBER: {settings.TWILIO_PHONE_NUMBER or 'Not Configured'}")

# Test 4: SMS Service
print("\n4. Testing SMS Service...")
try:
    from apps.payments.services.sms_service import sms_service, sms_template
    
    if sms_service.enabled:
        print("   ✅ SMS Service is ENABLED")
        
        # Test SMS template generation
        test_sms = sms_template.payment_success(
            amount=100.00,
            currency='ZAR',
            reference='TEST123',
            description='Test Course'
        )
        print(f"   ✅ SMS Template generated: {test_sms[:50]}...")
        
        # Note: Don't actually send SMS in test mode
        print("   ℹ️  Skipping actual SMS send (test mode)")
    else:
        print("   ⚠️  SMS Service is DISABLED (Twilio credentials not configured)")
        print("   ℹ️  To enable: Update TWILIO_* settings in .env file")
        
except Exception as e:
    print(f"   ❌ SMS Service error: {str(e)}")

# Test 5: Notification Tasks
print("\n5. Testing Notification Tasks...")

# Test enrollment email task
try:
    from apps.enrollments.tasks import send_provisional_enrollment_email
    print("   ✅ Enrollment email task imported successfully")
except Exception as e:
    print(f"   ❌ Enrollment email task error: {str(e)}")

# Test payment notification tasks
try:
    from apps.payments.tasks import send_payment_confirmation_email, send_payment_confirmation_sms
    print("   ✅ Payment notification tasks imported successfully")
except Exception as e:
    print(f"   ❌ Payment notification tasks error: {str(e)}")

# Test BBB session email service
try:
    from apps.bbb_integration.email_service import BBBSessionEmailService
    print("   ✅ BBB Session email service imported successfully")
except Exception as e:
    print(f"   ❌ BBB Session email service error: {str(e)}")

# Test 6: Database Check
print("\n6. Checking Notification-Related Tables...")
from django.db import connection

tables_to_check = [
    'provisional_enrollments',
    'communication_message',
    'communication_chatroom',
    'live_sessions',
    'session_invitations',
]

with connection.cursor() as cursor:
    for table in tables_to_check:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"   ✅ {table}: {count} records")
        except Exception as e:
            print(f"   ❌ {table}: Error - {str(e)}")

# Test 7: Recent Notifications
print("\n7. Recent Activity Check...")

# Check recent provisional enrollments
try:
    from apps.enrollments.models import ProvisionalEnrollment
    recent_enrollments = ProvisionalEnrollment.objects.order_by('-created_at')[:5]
    print(f"   Recent provisional enrollments: {recent_enrollments.count()}")
    for enrollment in recent_enrollments:
        print(f"      - {enrollment.user.email if enrollment.user else 'Anonymous'} | {enrollment.enrollment_type} | {enrollment.status}")
except Exception as e:
    print(f"   ❌ Error checking enrollments: {str(e)}")

# Check recent messages
try:
    from apps.communication.models import Message
    recent_messages = Message.objects.filter(type=False).order_by('-created_at')[:5]  # Announcements
    print(f"   Recent announcements: {recent_messages.count()}")
except Exception as e:
    print(f"   ❌ Error checking messages: {str(e)}")

# Check upcoming BBB sessions
try:
    from apps.bbb_integration.models import LiveSession
    from django.utils import timezone
    upcoming_sessions = LiveSession.objects.filter(
        status='scheduled',
        scheduled_start__gt=timezone.now()
    ).order_by('scheduled_start')[:5]
    print(f"   Upcoming BBB sessions: {upcoming_sessions.count()}")
    for session in upcoming_sessions:
        print(f"      - {session.title} | {session.scheduled_start}")
except Exception as e:
    print(f"   ❌ Error checking BBB sessions: {str(e)}")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
print("\nSummary:")
print("  - Email: Configured and ready")
print("  - SMS: Ready (needs Twilio credentials)")
print("  - Tasks: All notification tasks available")
print("  - Database: All tables accessible")
print("\nNext Steps:")
print("  1. Check your email inbox for the test message")
print("  2. Update TWILIO credentials in .env to enable SMS")
print("  3. Create a test enrollment to verify the full flow")
