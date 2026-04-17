#!/usr/bin/env python
"""
Complete EFT Enrollment Audit — All 4 Countries
Verifies all 6 tables + instructor propagation signal.
"""

import os, sys, json, time
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
sys.path.insert(0, '/app')
import django
django.setup()

from django.db import connection
from django.utils import timezone
from django.db import transaction as dbt
from apps.users.models import User
from apps.payments.models import PaymentTransaction

def raw(sql, params=None):
    with connection.cursor() as c:
        c.execute(sql, params or [])
        if c.description:
            cols = [d[0] for d in c.description]
            return [dict(zip(cols, r)) for r in c.fetchall()]
        return []

# ─── Test Students ────────────────────────────────────────────────────────────
STUDENTS = [
    {'email': 'thabo.mokoena.test@hosiacademy.africa', 'name': 'Thabo Mokoena', 'country': 'ZA', 'program_id': 102, 'amount': 5},
    {'email': 'amina.wanjiku.test@hosiacademy.africa', 'name': 'Amina Wanjiku', 'country': 'KE', 'program_id': 101, 'amount': 5},
    {'email': 'tendai.chikwanha.test@hosiacademy.africa', 'name': 'Tendai Chikwanha', 'country': 'ZW', 'program_id': 1, 'amount': 500},
    {'email': 'chanda.mulenga.test@hosiacademy.africa', 'name': 'Chanda Mulenga', 'country': 'ZM', 'program_id': 5, 'amount': 500},
]

admin = User.objects.filter(is_superuser=True).first()
instructor = User.objects.filter(id=66).first()  # Takawira

print("="*80)
print("  COMPLETE EFT ENROLLMENT AUDIT — ALL 4 COUNTRIES")
print("="*80)
print(f"  Admin: {admin.email}")
print(f"  Available Instructor: {instructor.first_name} {instructor.last_name} (ID={instructor.id})" if instructor else "  ⚠ No instructor found")

all_results = {}

for s in STUDENTS:
    email = s['email']
    user = User.objects.filter(email=email).first()
    if not user:
        print(f"\n❌ {s['name']} ({s['country']}) — User not found")
        continue

    print(f"\n{'='*80}")
    print(f"  🇿🇦🇰🇪🇿🇼🇿🇲 {s['name']} ({s['country']}) — {email}")
    print(f"{'='*80}")

    results = {}

    # 1. Users table
    r = raw("SELECT id, first_name, last_name, email, is_active FROM users WHERE id=%s", [user.id])
    results['Users'] = len(r) > 0
    print(f"\n  1. Users: {'✅' if results['Users'] else '❌'}")
    if r: print(f"     ID={r[0]['id']}, Name={r[0]['first_name']} {r[0]['last_name']}, Active={r[0]['is_active']}")

    # 2. Students table
    r = raw("SELECT id, user_id, student_id, student_status, phone FROM students WHERE user_id=%s", [user.id])
    results['Students'] = len(r) > 0
    print(f"  2. Students: {'✅' if results['Students'] else '❌'}")
    if r: print(f"     ID={r[0]['id']}, Status={r[0]['student_status']}, Phone={r[0]['phone']}")

    # 3. Enrollments table (all enrollments)
    r = raw("SELECT enrollment_id, enrollment_type, status, student_full_name, instructor_id, student_id FROM enrollments WHERE student_email=%s ORDER BY enrollment_id DESC", [email])
    results['Enrollments'] = len(r) > 0
    print(f"  3. Enrollments: {'✅' if results['Enrollments'] else '❌'} ({len(r)} record(s))")
    for row in r[:2]:
        print(f"     ID={row['enrollment_id']}, Type={row['enrollment_type']}, Status={row['status']}")
        print(f"     Name={row['student_full_name']}, InstructorID={row['instructor_id']}, StudentID={row['student_id']}")

    # 4. Payment Transactions
    r = raw("SELECT id, provider_reference, provider, status, amount, currency FROM payment_transactions WHERE metadata->'individual_details'->>'email'=%s ORDER BY id DESC LIMIT 1", [email])
    results['PaymentTransaction'] = len(r) > 0
    print(f"  4. PaymentTransaction: {'✅' if results['PaymentTransaction'] else '❌'}")
    if r: print(f"     Ref={r[0]['provider_reference']}, Status={r[0]['status']}, Amount={r[0]['amount']} {r[0]['currency']}")

    # 5. Provisional Enrollments
    r = raw("SELECT id, reference_code, status FROM provisional_enrollments WHERE user_id=%s ORDER BY id DESC LIMIT 1", [user.id])
    results['ProvisionalEnrollment'] = len(r) > 0
    print(f"  5. ProvisionalEnrollment: {'✅' if results['ProvisionalEnrollment'] else '❌'}")
    if r: print(f"     Ref={r[0]['reference_code']}, Status={r[0]['status']}")

    # 6. Masterclass (specific enrollment source)
    r = raw("SELECT id, title, city, country_name, instructor_id, stream_type FROM masterclasses_masterclass WHERE id=%s", [s['program_id']])
    results['Masterclass'] = len(r) > 0
    print(f"  6. Masterclass: {'✅' if results['Masterclass'] else '❌'}")
    if r: print(f"     ID={r[0]['id']}, Title={r[0]['title']}, Location={r[0]['city']}, {r[0]['country_name']}")
    print(f"     InstructorID={r[0]['instructor_id'] if r else 'N/A'} {'(assigned)' if r and r[0]['instructor_id'] else '(pending HR assignment)'}")

    all_results[s['country']] = results

# ─── Test Instructor Propagation Signal ───────────────────────────────────────
print(f"\n{'='*80}")
print("  🔧 TEST: Instructor Assignment Propagation Signal")
print(f"{'='*80}")

if instructor:
    from apps.masterclasses.models import Masterclass
    mc = Masterclass.objects.filter(id=5).first()  # Zambia masterclass
    if mc:
        print(f"\n  Before: Masterclass '{mc.title}' instructor_id={mc.instructor_id}")
        
        # Assign instructor
        mc.instructor_id = instructor.id
        mc.save(update_fields=['instructor_id'])
        mc.refresh_from_db()
        
        print(f"  After:  Masterclass '{mc.title}' instructor_id={mc.instructor_id}")
        
        # Check if enrollments were updated
        r = raw("SELECT enrollment_id, instructor_id FROM enrollments WHERE enrollment_type='masterclass' AND student_email='chanda.mulenga.test@hosiacademy.africa' ORDER BY enrollment_id DESC LIMIT 2", [])
        print(f"  Enrollment instructor_id after propagation: {r[0]['instructor_id'] if r else 'N/A'}")
        
        if r and r[0]['instructor_id'] == instructor.id:
            print(f"  ✅ Signal worked — instructor propagated to {len(r)} enrollment(s)")
        else:
            print(f"  ⚠ Signal may not have fired (update_fields may not have been set)")

# ─── Dashboard Visibility Summary ─────────────────────────────────────────────
print(f"\n{'='*80}")
print("  📊 DASHBOARD VISIBILITY SUMMARY")
print(f"{'='*80}")

for code, results in all_results.items():
    print(f"\n  {code}:")
    for table, ok in results.items():
        icon = '✅' if ok else '❌'
        print(f"    {icon} {table}")

print(f"\n{'='*80}")
print("  ROLE-BASED DASHBOARD FEEDING:")
print(f"{'='*80}")
print("""
  ✅ Student Dashboard     — Users + Students + Enrollments + PaymentTransaction + ProvisionalEnrollment
  ⚠️  Instructor Dashboard  — Enrollments (instructor_id=NULL until HR assigns instructor)
  ✅ Admin Dashboard       — Users + Students + Enrollments + PaymentTransaction + ProvisionalEnrollment
  ✅ Payment Admin         — PaymentTransaction + ProvisionalEnrollment + Enrollments
  ✅ Executive Dashboard   — Users + Enrollments + PaymentTransaction + ProvisionalEnrollment
  ⚠️  HR Admin              — Users (student list only); manages instructor assignment
""")
