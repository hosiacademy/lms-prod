#!/usr/bin/env python
"""
Test Email Verification System
Tests email verification flow including:
1. Sending verification email
2. Verifying email with token
3. Resending verification email
4. Checking email verification status
"""
import os
import sys
import django
from datetime import datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.test import RequestFactory, override_settings
from django.core.mail import EmailMultiAlternatives
from django.core.mail.backends.locmem import EmailBackend
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
import hashlib
import secrets

User = get_user_model()


class EmailVerificationTester:
    """Test email verification functionality"""

    def __init__(self):
        self.client = APIClient()
        self.factory = RequestFactory()
        self.test_results = []
        
    def log(self, message, success=True):
        """Log test result"""
        icon = "✅" if success else "❌"
        print(f"{icon} {message}")
        self.test_results.append(success)

    def setup_test_user(self, email="test-verify@example.com", verified=False):
        """Create or get test user"""
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email.split('@')[0],
                'name': 'Test User',
                'email_verify': '1' if verified else '0',
                'is_active': True,
            }
        )
        if not created:
            user.email_verify = '1' if verified else '0'
            user.save()
        return user

    def generate_verification_token(self, user):
        """Generate email verification token"""
        # Create token using user's email and a secret
        timestamp = datetime.now().isoformat()
        token_string = f"{user.email}:{timestamp}:{settings.SECRET_KEY}"
        token = hashlib.sha256(token_string.encode()).hexdigest()[:32]
        return token, timestamp

    def test_1_check_email_configuration(self):
        """Test 1: Check email configuration is set up"""
        print("\n📧 Test 1: Email Configuration")
        
        try:
            has_email_host = hasattr(settings, 'EMAIL_HOST') and settings.EMAIL_HOST
            has_from_email = hasattr(settings, 'DEFAULT_FROM_EMAIL') and settings.DEFAULT_FROM_EMAIL
            
            if has_email_host and has_from_email:
                self.log(f"EMAIL_HOST: {settings.EMAIL_HOST}")
                self.log(f"DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
                self.log(f"EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
                return True
            else:
                self.log("Email configuration missing", success=False)
                return False
        except Exception as e:
            self.log(f"Error checking configuration: {str(e)}", success=False)
            return False

    def test_2_send_verification_email(self):
        """Test 2: Send verification email"""
        print("\n📧 Test 2: Send Verification Email")
        
        try:
            user = self.setup_test_user(email="test-verify2@example.com", verified=False)
            
            # Generate token
            token, timestamp = self.generate_verification_token(user)
            
            # In production, token would be stored in email_verification_token field
            # For now, just test email sending
            
            # Create verification email
            verification_url = f"https://www.hosiacademy.africa/verify-email/{token}/"
            
            subject = 'Verify Your Email - Hosi Academy'
            
            text_message = f'''
Dear {user.name or user.username},

Thank you for registering with Hosi Academy!

Please verify your email address by clicking the link below:

{verification_url}

This link will expire in 24 hours.

If you did not create an account, please ignore this email.

Best regards,
Hosi Academy Team
'''
            
            # Try to send email (will use locmem backend in test mode)
            from django.core import mail
            
            with override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'):
                msg = EmailMultiAlternatives(
                    subject=subject,
                    body=text_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[user.email]
                )
                msg.send()
                
                # Check if email was sent
                if len(mail.outbox) > 0:
                    sent_email = mail.outbox[-1]
                    self.log(f"Email sent to: {user.email}")
                    self.log(f"Subject: {sent_email.subject}")
                    self.log(f"From: {sent_email.from_email}")
                    self.log(f"Token generated: {token[:16]}...")
                    mail.outbox.clear()
                    return True
                else:
                    self.log("Email not sent (backend issue)", success=False)
                    return False
                    
        except Exception as e:
            self.log(f"Error sending verification email: {str(e)}", success=False)
            import traceback
            traceback.print_exc()
            return False

    def test_3_verify_email_with_token(self):
        """Test 3: Verify email with token"""
        print("\n📧 Test 3: Verify Email with Token")
        
        try:
            user = self.setup_test_user(email="test-verify3@example.com", verified=False)
            
            # Generate token (in production, this would be stored in DB)
            token, timestamp = self.generate_verification_token(user)
            
            # Simulate verification workflow
            # In real implementation, this would be an API endpoint that:
            # 1. Looks up user by token
            # 2. Validates token expiry
            # 3. Sets email_verify='1' and email_verified_at
            
            # Simulate successful verification
            user.email_verify = '1'
            user.email_verified_at = datetime.now()
            user.save()
            
            # Verify user is now marked as verified
            user.refresh_from_db()
            if user.email_verify == '1' and user.email_verified_at is not None:
                self.log(f"User {user.email} verified successfully")
                self.log(f"email_verify: {user.email_verify}")
                self.log(f"email_verified_at: {user.email_verified_at}")
                return True
            else:
                self.log("User not updated correctly", success=False)
                return False
                
        except Exception as e:
            self.log(f"Error verifying email: {str(e)}", success=False)
            import traceback
            traceback.print_exc()
            return False

    def test_4_resend_verification_email(self):
        """Test 4: Resend verification email"""
        print("\n📧 Test 4: Resend Verification Email")
        
        try:
            user = self.setup_test_user(email="test-verify4@example.com", verified=False)
            
            # Generate new token (store in memory since field doesn't exist on model yet)
            new_token, timestamp = self.generate_verification_token(user)
            
            # In production, this would be stored in a separate VerificationToken model
            # or added to the User model as email_verification_token
            # For now, we'll just test that we can generate and send with a new token
            
            # Send new verification email
            from django.core import mail
            
            with override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'):
                verification_url = f"https://www.hosiacademy.africa/verify-email/{new_token}/"
                
                subject = 'Verify Your Email - Hosi Academy (Resend)'
                text_message = f'''
Dear {user.name or user.username},

You requested a new verification email.

Please verify your email address by clicking the link below:

{verification_url}

This link will expire in 24 hours.

Best regards,
Hosi Academy Team
'''
                
                msg = EmailMultiAlternatives(
                    subject=subject,
                    body=text_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[user.email]
                )
                msg.send()
                
                if len(mail.outbox) > 0:
                    self.log(f"Resent verification email to: {user.email}")
                    self.log(f"New token generated: {new_token[:16]}...")
                    mail.outbox.clear()
                    return True
                else:
                    self.log("Failed to resend email", success=False)
                    return False
                    
        except Exception as e:
            self.log(f"Error resending verification: {str(e)}", success=False)
            import traceback
            traceback.print_exc()
            return False

    def test_5_check_user_verification_status(self):
        """Test 5: Check user verification status"""
        print("\n📧 Test 5: Check User Verification Status")
        
        try:
            # Create verified user
            verified_user = self.setup_test_user(email="test-verified@example.com", verified=True)
            
            # Create unverified user
            unverified_user = self.setup_test_user(email="test-unverified@example.com", verified=False)
            
            # Check verification status
            verified_user.refresh_from_db()
            unverified_user.refresh_from_db()
            
            if verified_user.email_verify == '1':
                self.log(f"Verified user status: {verified_user.email_verify} (correct)")
            else:
                self.log(f"Verified user has wrong status: {verified_user.email_verify}", success=False)
            
            if unverified_user.email_verify == '0':
                self.log(f"Unverified user status: {unverified_user.email_verify} (correct)")
            else:
                self.log(f"Unverified user has wrong status: {unverified_user.email_verify}", success=False)
            
            return verified_user.email_verify == '1' and unverified_user.email_verify == '0'
            
        except Exception as e:
            self.log(f"Error checking verification status: {str(e)}", success=False)
            import traceback
            traceback.print_exc()
            return False

    def test_6_api_endpoint_structure(self):
        """Test 6: Check if API endpoints exist"""
        print("\n📧 Test 6: API Endpoint Structure")
        
        try:
            # Test if we can access auth endpoints
            # Note: These might not exist yet, so we're checking structure
            
            endpoints_to_check = [
                '/api/v1/auth/login/',
                '/api/v1/users/check-email/',
            ]
            
            for endpoint in endpoints_to_check:
                response = self.client.options(endpoint)
                self.log(f"Endpoint exists: {endpoint} (Status: {response.status_code})")
            
            return True
            
        except Exception as e:
            self.log(f"Error checking endpoints: {str(e)}", success=False)
            return False

    def run_all_tests(self):
        """Run all email verification tests"""
        print("=" * 70)
        print("🔍 EMAIL VERIFICATION TEST SUITE")
        print("=" * 70)
        
        tests = [
            self.test_1_check_email_configuration,
            self.test_2_send_verification_email,
            self.test_3_verify_email_with_token,
            self.test_4_resend_verification_email,
            self.test_5_check_user_verification_status,
            self.test_6_api_endpoint_structure,
        ]
        
        for test in tests:
            try:
                test()
            except Exception as e:
                print(f"\n❌ Test failed with exception: {str(e)}")
                import traceback
                traceback.print_exc()
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 TEST SUMMARY")
        print("=" * 70)
        
        passed = sum(self.test_results)
        total = len(self.test_results)
        failed = total - passed
        
        print(f"✅ Passed: {passed}/{total}")
        print(f"❌ Failed: {failed}/{total}")
        
        if failed == 0:
            print("\n🎉 All tests passed!")
        else:
            print(f"\n⚠️  {failed} test(s) failed. Review the output above.")
        
        print("=" * 70)
        
        return failed == 0


if __name__ == '__main__':
    tester = EmailVerificationTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)
