"""
Richard Masukume Access Fix - Minimalist SQL
============================================
Bypasses all schema issues to grant immediate access.
"""
import os
import django
from django.db import connection
from django.utils import timezone
from django.contrib.auth.hashers import make_password

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

def fix():
    now = timezone.now()
    email = 'richard.masukume@hosiacademy.co.za'
    user_id = 121
    course_id = 20 # We saw courses exist now
    
    with connection.cursor() as cursor:
        print("Cleaning up old records...")
        cursor.execute("DELETE FROM users WHERE id = %s OR email = %s", [user_id, email])
        cursor.execute("DELETE FROM aicerts_enrollments WHERE user_id = %s", [user_id])
        
        print("Creating Richard's account...")
        # Only set baseline required fields for Django + SSO login
        sql_user = """
            INSERT INTO users (
                id, username, email, password, first_name, last_name, name,
                role_id, is_active, is_staff, is_superuser, date_joined,
                notification_preference, email_verify, subscribe, language_id,
                language_code, language_name, balance, currency_id, special_commission,
                payout, payout_icon, payout_email, auth, suspended, confirmed,
                lang, timezone, mailformat, descriptionformat, hourly_rate, 
                is_aicerts_instructor, aicerts_user_id, created_at, updated_at
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s,
                3, True, False, False, %s,
                'mail', '1', 0, '19',
                'en', 'English', 0.0, 112, 1,
                'PayPal', 'none', 'none', 'manual', False, True,
                'en', 'Africa/Nairobi', 1, 1, 0.00,
                False, %s, %s, %s
            )
        """
        params_user = [
            user_id, 'richard.masukume', email, make_password('TestStudent2026!'),
            'Richard', 'Masukume', 'Richard Masukume',
            now, 100121, now, now
        ]
        cursor.execute(sql_user, params_user)
        
        print("Enrolling in course ID 20...")
        sql_enroll = """
            INSERT INTO aicerts_enrollments (
                user_id, course_id, aicerts_enrollment_status,
                aicerts_already_enrolled, enrolled_at, synced_at,
                created_at, updated_at, progress_percentage, sync_attempts
            ) VALUES (%s, %s, 'enrolled', False, %s, %s, %s, %s, 0.0, 1)
        """
        cursor.execute(sql_enroll, [user_id, course_id, now, now, now, now])
        
    print("✅ DONE! Richard can now log in.")

if __name__ == '__main__':
    fix()
