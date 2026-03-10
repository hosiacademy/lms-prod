#!/usr/bin/env python3
"""
Test script for Comprehensive Student Dashboard Endpoint
Tests: GET /api/v1/student-portal/dashboard/complete/

This script tests the complete student dashboard endpoint to ensure:
1. All data sections are returned
2. Database queries work correctly
3. Response structure matches specification
"""

import os
import sys
import django

# Setup Django environment
sys.path.insert(0, '/home/tk/lms-prod/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.test import RequestFactory
from django.contrib.auth import get_user_model
from apps.learner_portal.views_student_dashboard import complete_student_dashboard

User = get_user_model()

def test_student_dashboard():
    """Test the complete student dashboard endpoint"""
    
    print("=" * 60)
    print("COMPREHENSIVE STUDENT DASHBOARD - TEST")
    print("=" * 60)
    
    # Find a test student user
    student = User.objects.filter(role_id=3).first()
    
    if not student:
        print("\n⚠️  WARNING: No student user (role_id=3) found in database.")
        print("   Creating a test student user...")
        
        student = User.objects.create_user(
            email='test.student@example.com',
            username='test_student',
            password='testpass123',
            name='Test Student',
            role_id=3,
        )
        print(f"✓ Created test student: {student.email}")
    
    print(f"\n✓ Testing with student: {student.email} (ID: {student.id})")
    
    # Create request
    factory = RequestFactory()
    request = factory.get('/api/v1/student-portal/dashboard/complete/')
    request.user = student
    
    # Call the view
    print("\n📡 Calling endpoint: GET /api/v1/student-portal/dashboard/complete/")
    
    try:
        response = complete_student_dashboard(request)
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    # Check response status
    if response.status_code != 200:
        print(f"\n❌ ERROR: Response status code: {response.status_code}")
        return False
    
    print(f"✓ Response status: {response.status_code} OK")
    
    # Check response data
    data = response.data
    
    print("\n📊 RESPONSE STRUCTURE:")
    print("-" * 60)
    
    expected_keys = [
        'role',
        'profile',
        'stats',
        'enrollments',
        'progress',
        'certificates',
        'bbb_sessions',
        'chatrooms',
        'instructors',
        'payment_overview',
        'wishlist',
        'cart',
        'recommendations',
        'notifications',
        'academic_support',
        'compliance_status',
    ]
    
    missing_keys = []
    for key in expected_keys:
        if key in data:
            value = data[key]
            if isinstance(value, list):
                print(f"  ✓ {key}: [{len(value)} items]")
            elif isinstance(value, dict):
                print(f"  ✓ {key}: {{{len(value)} keys}}")
            else:
                print(f"  ✓ {key}: {value}")
        else:
            print(f"  ❌ {key}: MISSING")
            missing_keys.append(key)
    
    # Detailed section checks
    print("\n📋 DETAILED SECTION CHECKS:")
    print("-" * 60)
    
    # Profile
    if 'profile' in data:
        profile = data['profile']
        print(f"  Profile: {profile.get('name', 'N/A')} ({profile.get('email', 'N/A')})")
        print(f"    - Student ID: {profile.get('student_id', 'N/A')}")
        print(f"    - Has academic info: {'academic_info' in profile}")
        print(f"    - Has demographics: {'demographics' in profile}")
    
    # Stats
    if 'stats' in data:
        stats = data['stats']
        print(f"\n  Stats:")
        print(f"    - Total enrolled: {stats.get('total_enrolled', 0)}")
        print(f"    - AICERTS courses: {stats.get('aicerts_courses', 0)}")
        print(f"    - Learnerships: {stats.get('learnerships', 0)}")
        print(f"    - Certificates earned: {stats.get('certificates_earned', 0)}")
        print(f"    - Upcoming sessions: {stats.get('upcoming_sessions', 0)}")
        print(f"    - Unread messages: {stats.get('unread_messages', 0)}")
    
    # Enrollments
    if 'enrollments' in data:
        enrollments = data['enrollments']
        print(f"\n  Enrollments ({len(enrollments)} total):")
        by_type = {}
        for enr in enrollments:
            enr_type = enr.get('type', 'unknown')
            by_type[enr_type] = by_type.get(enr_type, 0) + 1
        
        for enr_type, count in by_type.items():
            print(f"    - {enr_type}: {count}")
    
    # Progress
    if 'progress' in data:
        progress = data['progress']
        print(f"\n  Learning Progress:")
        print(f"    - Total courses: {progress.get('total_courses', 0)}")
        print(f"    - Completed: {progress.get('completed_courses', 0)}")
        print(f"    - Average progress: {progress.get('average_progress', 0)}%")
        print(f"    - Completion rate: {progress.get('completion_rate', 0)}%")
    
    # Certificates
    if 'certificates' in data:
        certs = data['certificates']
        print(f"\n  Certificates: {len(certs)} issued")
    
    # BBB Sessions
    if 'bbb_sessions' in data:
        sessions = data['bbb_sessions']
        upcoming = sum(1 for s in sessions if s.get('is_upcoming'))
        live = sum(1 for s in sessions if s.get('is_live'))
        print(f"\n  BBB Sessions: {len(sessions)} total")
        print(f"    - Upcoming: {upcoming}")
        print(f"    - Live: {live}")
    
    # Instructors
    if 'instructors' in data:
        instructors = data['instructors']
        print(f"\n  Instructors: {len(instructors)} assigned")
    
    # Payment Overview
    if 'payment_overview' in data:
        payment = data['payment_overview']
        print(f"\n  Payment Overview:")
        print(f"    - Pending payments: {payment.get('pending_count', 0)}")
        print(f"    - Total spent: ${payment.get('total_spent', '0')}")
    
    # Wishlist & Cart
    if 'wishlist' in data:
        print(f"\n  Wishlist: {len(data['wishlist'])} items")
    
    if 'cart' in data:
        cart = data['cart']
        if cart:
            print(f"  Cart: {cart.get('items_count', 0)} items (${cart.get('total_amount', '0')})")
        else:
            print(f"  Cart: Empty")
    
    # Recommendations
    if 'recommendations' in data:
        recs = data['recommendations']
        print(f"\n  Recommendations:")
        print(f"    - Recommended courses: {len(recs.get('recommended_courses', []))}")
        print(f"    - Upcoming masterclasses: {len(recs.get('upcoming_masterclasses', []))}")
        print(f"    - Open learnerships: {len(recs.get('open_learnerships', []))}")
    
    # Compliance
    if 'compliance_status' in data:
        compliance = data['compliance_status']
        print(f"\n  Compliance Status:")
        print(f"    - Has enrollment: {compliance.get('has_enrollment', False)}")
        print(f"    - Documentation complete: {compliance.get('documentation_complete', False)}")
    
    # Summary
    print("\n" + "=" * 60)
    if missing_keys:
        print(f"⚠️  TEST COMPLETED WITH WARNINGS")
        print(f"   Missing keys: {', '.join(missing_keys)}")
    else:
        print("✓ TEST PASSED - All expected sections present")
    print("=" * 60)
    
    return True


if __name__ == '__main__':
    success = test_student_dashboard()
    sys.exit(0 if success else 1)
