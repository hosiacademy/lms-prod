#!/usr/bin/env python
"""
Send a test verification email to mazandotakawira@gmail.com
"""
import os
import sys
import django
from datetime import datetime

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.contrib.auth import get_user_model
import hashlib
import secrets

User = get_user_model()

def send_verification_email():
    """Send verification email to mazandotakawira@gmail.com"""
    
    # Target email
    target_email = "mazandotakawira@gmail.com"
    
    # Find or create user
    user, created = User.objects.get_or_create(
        email=target_email,
        defaults={
            'username': 'mazandotakawira',
            'name': 'Takawira Mazando',
            'email_verify': '0',
            'is_active': True,
        }
    )
    
    if created:
        print(f"✅ Created new user: {target_email}")
    else:
        print(f"ℹ️  Found existing user: {target_email}")
        print(f"   Current email_verify status: {user.email_verify}")
    
    # Generate verification token
    timestamp = datetime.now().isoformat()
    token_string = f"{user.email}:{timestamp}:{settings.SECRET_KEY}:{secrets.token_hex(16)}"
    token = hashlib.sha256(token_string.encode()).hexdigest()[:48]
    
    # Create verification URL
    verification_url = f"https://www.hosiacademy.africa/verify-email/{token}/"
    
    # Email content
    subject = '✅ Verify Your Email - Hosi Academy'
    
    text_message = f'''
Dear {user.name or user.username},

Thank you for registering with Hosi Academy!

Please verify your email address by clicking the link below:

{verification_url}

This link will expire in 24 hours.

If you did not create an account with Hosi Academy, please ignore this email.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Hosi Academy - Transform Your Future
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Best regards,
Hosi Academy Team
support@hosiacademy.co.za
'''
    
    html_message = f'''
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
        .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
        .button {{ display: inline-block; background: #667eea; color: white; padding: 15px 40px; text-decoration: none; border-radius: 5px; font-weight: bold; margin: 20px 0; }}
        .footer {{ text-align: center; margin-top: 20px; color: #666; font-size: 12px; }}
        .token {{ background: #e8eaf6; padding: 10px; border-radius: 5px; font-family: monospace; font-size: 14px; word-break: break-all; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎓 Hosi Academy</h1>
            <p>Verify Your Email Address</p>
        </div>
        <div class="content">
            <p>Dear <strong>{user.name or user.username}</strong>,</p>
            
            <p>Thank you for registering with Hosi Academy! We're excited to have you on board.</p>
            
            <p>Please verify your email address by clicking the button below:</p>
            
            <p style="text-align: center;">
                <a href="{verification_url}" class="button">Verify My Email</a>
            </p>
            
            <p>Or copy and paste this link into your browser:</p>
            <p class="token">{verification_url}</p>
            
            <p><strong>This link will expire in 24 hours.</strong></p>
            
            <p>If you did not create an account with Hosi Academy, please ignore this email.</p>
            
            <hr style="border: none; border-top: 1px solid #ddd; margin: 30px 0;">
            
            <p>Best regards,<br>
            <strong>Hosi Academy Team</strong><br>
            <a href="mailto:support@hosiacademy.co.za">support@hosiacademy.co.za</a></p>
        </div>
        <div class="footer">
            <p>© 2026 Hosi Academy. All rights reserved.</p>
            <p>Transform Your Future with AI-Powered Learning</p>
        </div>
    </div>
</body>
</html>
'''
    
    # Send email
    try:
        print(f"\n📧 Sending verification email to: {target_email}")
        print(f"📝 Subject: {subject}")
        print(f"🔑 Token: {token[:24]}...")
        print(f"🔗 URL: {verification_url}")
        print()
        
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[target_email]
        )
        msg.attach_alternative(html_message, 'text/html')
        msg.send()
        
        print("✅ Email sent successfully!")
        print(f"\n📬 Check inbox at: {target_email}")
        print(f"⏰ Email sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to send email: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    print("=" * 70)
    print("📧 EMAIL VERIFICATION TEST")
    print("=" * 70)
    print()
    
    success = send_verification_email()
    
    print()
    print("=" * 70)
    if success:
        print("✅ Test completed successfully!")
    else:
        print("❌ Test failed. Check the error above.")
    print("=" * 70)
    
    sys.exit(0 if success else 1)
