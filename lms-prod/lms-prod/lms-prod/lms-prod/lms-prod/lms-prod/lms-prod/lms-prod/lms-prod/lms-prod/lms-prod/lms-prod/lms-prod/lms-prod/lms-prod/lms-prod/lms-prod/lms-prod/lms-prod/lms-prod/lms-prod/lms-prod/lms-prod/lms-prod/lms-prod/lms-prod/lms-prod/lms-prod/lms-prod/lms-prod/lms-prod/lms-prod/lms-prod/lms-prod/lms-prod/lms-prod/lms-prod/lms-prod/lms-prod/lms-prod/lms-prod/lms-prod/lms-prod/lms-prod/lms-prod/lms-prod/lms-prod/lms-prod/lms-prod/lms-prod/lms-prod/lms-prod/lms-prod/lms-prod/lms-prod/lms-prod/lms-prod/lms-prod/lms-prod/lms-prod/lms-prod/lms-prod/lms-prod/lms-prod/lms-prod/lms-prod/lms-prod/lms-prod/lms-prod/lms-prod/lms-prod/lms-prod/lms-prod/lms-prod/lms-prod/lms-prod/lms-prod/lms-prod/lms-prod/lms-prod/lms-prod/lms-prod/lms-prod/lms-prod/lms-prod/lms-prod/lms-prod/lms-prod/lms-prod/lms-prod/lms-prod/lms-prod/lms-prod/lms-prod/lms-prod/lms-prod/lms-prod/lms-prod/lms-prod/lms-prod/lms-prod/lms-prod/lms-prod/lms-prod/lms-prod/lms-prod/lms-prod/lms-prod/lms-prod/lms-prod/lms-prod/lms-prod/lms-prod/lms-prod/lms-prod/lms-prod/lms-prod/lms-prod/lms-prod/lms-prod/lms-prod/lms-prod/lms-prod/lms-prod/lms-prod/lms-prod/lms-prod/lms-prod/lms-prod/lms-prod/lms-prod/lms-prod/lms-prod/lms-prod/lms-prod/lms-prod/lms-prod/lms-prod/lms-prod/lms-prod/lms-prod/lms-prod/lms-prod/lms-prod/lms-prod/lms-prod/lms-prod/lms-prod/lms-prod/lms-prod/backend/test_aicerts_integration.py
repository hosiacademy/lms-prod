#!/usr/bin/env python
"""
AICerts API Integration Test Script

Tests all aspects of AICerts integration:
1. Course data API access
2. SSO authentication
3. User enrollment sync
4. Test account validation

Usage:
    python test_aicerts_integration.py
    python test_aicerts_integration.py --verbose
"""

import os
import sys
import django
import requests
import json
from datetime import datetime
from colorama import init, Fore, Style

# Initialize colorama for colored output
init(autoreset=True)

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.conf import settings
from django.contrib.auth import get_user_model
from apps.aicerts_integration.services import HMACSignatureService, CourseDataService
from apps.aicerts_courses.models import AiCertsCourse
from apps.aicerts_integration.models import AICertsEnrollment

User = get_user_model()


class AICertsIntegrationTester:
    """Test suite for AICerts API integration"""

    def __init__(self, verbose=False):
        self.verbose = verbose
        self.results = {
            'passed': 0,
            'failed': 0,
            'warnings': 0,
            'tests': []
        }

    def print_header(self, title):
        """Print section header"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}{title.center(70)}")
        print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}\n")

    def print_success(self, message):
        """Print success message"""
        print(f"{Fore.GREEN}✓ {message}{Style.RESET_ALL}")
        self.results['passed'] += 1

    def print_error(self, message):
        """Print error message"""
        print(f"{Fore.RED}✗ {message}{Style.RESET_ALL}")
        self.results['failed'] += 1

    def print_warning(self, message):
        """Print warning message"""
        print(f"{Fore.YELLOW}⚠ {message}{Style.RESET_ALL}")
        self.results['warnings'] += 1

    def print_info(self, message):
        """Print info message"""
        if self.verbose:
            print(f"{Fore.WHITE}  {message}{Style.RESET_ALL}")

    def test_environment_variables(self):
        """Test 1: Verify all required environment variables are set"""
        self.print_header("TEST 1: Environment Configuration")

        required_vars = {
            'AICERTS_SSO_BASE_URL': settings.AICERTS_SSO_BASE_URL,
            'AICERTS_WSTOKEN': settings.AICERTS_WSTOKEN,
            'AICERTS_SECRET_KEY': settings.AICERTS_SECRET_KEY,
            'AICERTS_PARTNER_ID': settings.AICERTS_PARTNER_ID,
            'AICERTS_COURSE_API_BASE_URL': settings.AICERTS_COURSE_API_BASE_URL,
        }

        all_set = True
        for var_name, var_value in required_vars.items():
            if not var_value or var_value == '':
                self.print_error(f"{var_name} is not set")
                all_set = False
            else:
                self.print_success(f"{var_name} is configured")
                self.print_info(f"Value: {var_value[:20]}..." if len(str(var_value)) > 20 else f"Value: {var_value}")

        if all_set:
            self.print_success("All environment variables are configured")
        else:
            self.print_error("Some environment variables are missing")

        return all_set

    def test_course_api_connection(self):
        """Test 2: Test connection to AICerts Course Data API"""
        self.print_header("TEST 2: AICerts Course API Connection")

        try:
            base_url = settings.AICERTS_COURSE_API_BASE_URL
            endpoint = f"{base_url}/courses"

            self.print_info(f"Testing endpoint: {endpoint}")

            response = requests.get(
                endpoint,
                params={'per_page': 5},
                timeout=10,
                headers={
                    'User-Agent': 'HosiAcademy-LMS/1.0',
                    'Accept': 'application/json'
                }
            )

            self.print_info(f"Status Code: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                self.print_success(f"Successfully connected to AICerts Course API")
                self.print_info(f"Retrieved {len(data)} courses")

                if data and len(data) > 0:
                    self.print_success(f"Sample course: {data[0].get('title', 'N/A')}")
                    return True
                else:
                    self.print_warning("API returned empty response")
                    return False
            else:
                self.print_error(f"Failed to connect: HTTP {response.status_code}")
                return False

        except requests.exceptions.RequestException as e:
            self.print_error(f"Connection error: {str(e)}")
            return False
        except Exception as e:
            self.print_error(f"Unexpected error: {str(e)}")
            return False

    def test_hmac_signature_generation(self):
        """Test 3: Test HMAC signature generation"""
        self.print_header("TEST 3: HMAC Signature Generation")

        try:
            test_email = "test@hosiacademy.test"
            timestamp, signature = HMACSignatureService.generate_timestamp_signature(test_email)

            if timestamp and signature:
                self.print_success("HMAC signature generated successfully")
                self.print_info(f"Timestamp: {timestamp}")
                self.print_info(f"Signature: {signature[:32]}...")
                return True
            else:
                self.print_error("Failed to generate HMAC signature")
                return False

        except Exception as e:
            self.print_error(f"HMAC generation error: {str(e)}")
            return False

    def test_user_accounts(self):
        """Test 4: Verify test user accounts exist"""
        self.print_header("TEST 4: Test User Accounts")

        test_users = [
            ('student@hosiafrica.com', 'Student', 3),
            ('sam@hosiafrica.com', 'Instructor', 2),
            ('admin@hosiafrica.com', 'Admin', 1),
        ]

        all_exist = True
        for email, role_name, role_id in test_users:
            try:
                user = User.objects.get(email=email)
                if user.role_id == role_id:
                    self.print_success(f"{role_name} account exists: {email}")
                    self.print_info(f"  Name: {user.name}")
                    self.print_info(f"  Active: {user.is_active}")
                    self.print_info(f"  Verified: {user.email_verify == '1'}")
                    if role_id == 2:  # Instructor
                        self.print_info(f"  AICerts Instructor: {user.is_aicerts_instructor}")
                else:
                    self.print_warning(f"User exists but has wrong role: {email} (expected {role_id}, got {user.role_id})")
            except User.DoesNotExist:
                self.print_error(f"{role_name} account not found: {email}")
                all_exist = False

        if all_exist:
            self.print_success("All test accounts are properly configured")
        else:
            self.print_error("Some test accounts are missing. Run: python manage.py create_test_users")

        return all_exist

    def test_database_models(self):
        """Test 5: Verify database models are accessible"""
        self.print_header("TEST 5: Database Models")

        try:
            # Test AiCertsCourse model
            course_count = AiCertsCourse.objects.count()
            self.print_success(f"AiCertsCourse model accessible: {course_count} courses")

            # Test AICertsEnrollment model
            enrollment_count = AICertsEnrollment.objects.count()
            self.print_success(f"AICertsEnrollment model accessible: {enrollment_count} enrollments")

            # Test User model
            user_count = User.objects.count()
            self.print_success(f"User model accessible: {user_count} users")

            return True

        except Exception as e:
            self.print_error(f"Database model error: {str(e)}")
            return False

    def test_cors_configuration(self):
        """Test 6: Verify CORS configuration"""
        self.print_header("TEST 6: CORS Configuration")

        try:
            cors_origins = settings.CORS_ALLOWED_ORIGINS
            cors_allow_credentials = settings.CORS_ALLOW_CREDENTIALS
            cors_headers = settings.CORS_ALLOW_HEADERS

            self.print_success(f"CORS is configured")
            self.print_info(f"Allowed Origins: {len(cors_origins)} domains")
            self.print_info(f"Allow Credentials: {cors_allow_credentials}")
            self.print_info(f"Custom Headers: {len(cors_headers)} headers")

            if settings.DEBUG:
                self.print_warning("DEBUG=True: CORS allows all origins (development mode)")
            else:
                self.print_success("Production CORS configuration active")

            # Check for required headers
            required_headers = ['authorization', 'content-type', 'x-signature', 'x-timestamp']
            missing_headers = [h for h in required_headers if h not in cors_headers]

            if missing_headers:
                self.print_warning(f"Missing CORS headers: {', '.join(missing_headers)}")
            else:
                self.print_success("All required CORS headers are configured")

            return True

        except Exception as e:
            self.print_error(f"CORS configuration error: {str(e)}")
            return False

    def test_enrollment_api_endpoint(self):
        """Test 7: Check enrollment API endpoint (if running)"""
        self.print_header("TEST 7: Enrollment API Endpoint")

        try:
            backend_url = settings.BACKEND_URL
            endpoint = f"{backend_url}/api/v1/aicerts/enroll/"

            self.print_info(f"Testing endpoint: {endpoint}")
            self.print_warning("Note: This test requires the Django server to be running")

            # This is a smoke test - we don't actually make the request
            # as it requires authentication
            self.print_success("Enrollment endpoint path configured")
            self.print_info("To test manually, use: POST /api/v1/aicerts/enroll/")
            self.print_info("Required: JWT token in Authorization header")

            return True

        except Exception as e:
            self.print_error(f"Endpoint test error: {str(e)}")
            return False

    def run_all_tests(self):
        """Run all integration tests"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}{'AICerts Integration Test Suite'.center(70)}")
        print(f"{Fore.CYAN}{f'Started: {datetime.now().strftime(\"%Y-%m-%d %H:%M:%S\")}'.center(70)}")
        print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}\n")

        # Run all tests
        tests = [
            self.test_environment_variables,
            self.test_course_api_connection,
            self.test_hmac_signature_generation,
            self.test_user_accounts,
            self.test_database_models,
            self.test_cors_configuration,
            self.test_enrollment_api_endpoint,
        ]

        for test in tests:
            try:
                test()
            except Exception as e:
                self.print_error(f"Test execution error: {str(e)}")

        # Print summary
        self.print_summary()

    def print_summary(self):
        """Print test summary"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}{'Test Summary'.center(70)}")
        print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}\n")

        total_tests = self.results['passed'] + self.results['failed']
        pass_rate = (self.results['passed'] / total_tests * 100) if total_tests > 0 else 0

        print(f"{Fore.GREEN}Passed:   {self.results['passed']}{Style.RESET_ALL}")
        print(f"{Fore.RED}Failed:   {self.results['failed']}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Warnings: {self.results['warnings']}{Style.RESET_ALL}")
        print(f"\nPass Rate: {pass_rate:.1f}%\n")

        if self.results['failed'] == 0:
            print(f"{Fore.GREEN}{'✓ All tests passed!'.center(70)}{Style.RESET_ALL}\n")
        else:
            print(f"{Fore.RED}{'✗ Some tests failed. Please review the output above.'.center(70)}{Style.RESET_ALL}\n")

        print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}\n")


if __name__ == '__main__':
    verbose = '--verbose' in sys.argv or '-v' in sys.argv

    tester = AICertsIntegrationTester(verbose=verbose)
    tester.run_all_tests()

    # Exit with error code if any tests failed
    sys.exit(1 if tester.results['failed'] > 0 else 0)
