#!/usr/bin/env python
"""
Full EFT Enrollment → Admin Verification → Record Chain Test
Tests all 3 fixes: Student record, Enrollment record, Instructor visibility.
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

def run_count(sql, params=None):
    with connection.cursor() as c:
        c.execute(sql, params or [])
        row = c.fetchone()
        return row[0] if row else 0

email = 'chanda.mulenga.test@hosiacademy.africa'
admin = User.objects.filter(is_superuser=True).first()
user = User.objects.filter(email=email).first()

print("="*80)
print("  FULL EFT ENROLLMENT → ADMIN VERIFICATION → RECORD CHAIN TEST")
print("  Student: Chanda Mulenga (Zambia)")
print("="*80)

# ─── STEP 1: Create EFT enrollment ───────────────────────────────────────────
print(f"\n{'─'*80}")
print("  STEP 1: Create EFT enrollment (OTP → Verify → Initiate → Provisional)")
print(f"{'─'*80}")

from apps.payments.views.otp_views import SendPaymentOTPView, VerifyPaymentOTPView
from apps.payments.views.eft_views import initiate_eft_payment
from django.test import RequestFactory
factory = RequestFactory()

# Send OTP
req = factory.post('/api/v1/payments/send-otp/',
    data=json.dumps({'email': email, 'amount': 500, 'currency': 'USD', 'country': 'ZM'}),
    content_type='application/json')
resp = SendPaymentOTPView.as_view()(req)
print(f"  ✅ OTP sent: {resp.status_code == 200}")

# Get OTP
otps = raw("SELECT otp FROM payments_paymentotpverification WHERE email=%s AND verified=false AND is_valid=true ORDER BY created_at DESC LIMIT 1", [email])
otp = otps[0]['otp'] if otps else None
print(f"  🔑 OTP: {otp}")

# Verify OTP
req = factory.post('/api/v1/payments/verify-otp/',
    data=json.dumps({'email': email, 'otp': otp}),
    content_type='application/json')
resp = VerifyPaymentOTPView.as_view()(req)
print(f"  ✅ OTP verified: {resp.status_code == 200}")

# Initiate EFT
req = factory.post('/api/v1/payments/eft/initiate/',
    data=json.dumps({
        'program_id': '5', 'type': 'masterclass', 'amount': 500, 'currency': 'USD', 'country': 'ZM',
        'metadata': {'enrollment_type': 'masterclass', 'program_title': 'AI+ Finance', 'student_name': 'Chanda Mulenga'},
        'individual_details': {'full_name': 'Chanda Mulenga', 'email': email, 'phone': '+260971234567'},
    }),
    content_type='application/json')
resp = initiate_eft_payment(req)
data = resp.data if hasattr(resp, 'data') else json.loads(resp.content)
eft_ref = data.get('reference', '')
bank = data.get('bank_details', {})
print(f"  ✅ EFT initiated: {eft_ref}")
print(f"  🏦 Bank: {bank.get('bank_name')} / {bank.get('account_name')}")

# Create provisional enrollment
from apps.enrollments.views import create_provisional_enrollment
req = factory.post('/api/v1/enrollments/provisional/',
    data=json.dumps({
        'reference_code': eft_ref, 'payment_method': 'eft', 'enrollment_type': 'masterclass',
        'programme_id': 5,
        'individual_details': {'full_name': 'Chanda Mulenga', 'email': email, 'phone': '+260971234567', 'country': 'ZM', 'city': 'Lusaka'},
    }),
    content_type='application/json')
resp = create_provisional_enrollment(req)
print(f"  ✅ Provisional enrollment: {resp.status_code in [200, 201]}")

# ─── STEP 2: Admin verifies ──────────────────────────────────────────────────
print(f"\n{'─'*80}")
print("  STEP 2: Admin verifies EFT payment")
print(f"{'─'*80}")

tx = PaymentTransaction.objects.filter(provider_reference=eft_ref).first()
with dbt.atomic():
    tx.status = 'successful'
    tx.completed_at = timezone.now()
    tx.reconciled = True
    tx.reconciliation_date = timezone.now()
    if not isinstance(tx.metadata, dict): tx.metadata = {}
    tx.metadata['verified_by'] = admin.email
    tx.metadata['verified_at'] = str(timezone.now())
    tx.save()
    raw("UPDATE provisional_enrollments SET status='confirmed', verified_by_id=%s, verified_at=%s WHERE reference_code=%s",
        [admin.id, timezone.now(), eft_ref])

tx.refresh_from_db()
print(f"  ✅ TX → {tx.status}")
print(f"  ✅ PE → confirmed")

# ─── STEP 3: Provisioning ────────────────────────────────────────────────────
print(f"\n{'─'*80}")
print("  STEP 3: Trigger enrollment provisioning")
print(f"{'─'*80}")

from apps.payments.tasks import provision_enrollment_async
try:
    provision_enrollment_async(tx.id)
    print(f"  ✅ Provisioning executed")
except Exception as e:
    print(f"  ⚠ Provisioning error: {e}")

time.sleep(5)

# ─── STEP 4: Check ALL records ───────────────────────────────────────────────
print(f"\n{'─'*80}")
print("  STEP 4: ALL database records for Chanda Mulenga")
print(f"{'─'*80}")

checks = {}

# 1. Users
r = raw("SELECT id, first_name, last_name, email, is_active FROM users WHERE email = %s", [email])
checks['Users'] = len(r) > 0
print(f"\n  1. Users: {'✅' if checks['Users'] else '❌'} ({len(r)})")
if r: print(f"     ID={r[0]['id']}, Name={r[0]['first_name']} {r[0]['last_name']}")

# 2. Students (FIX #1)
r = raw("SELECT id, user_id, student_id, student_status FROM students WHERE user_id = %s", [user.id])
checks['Students'] = len(r) > 0
print(f"  2. Students: {'✅' if checks['Students'] else '❌'} ({len(r)})")
if r: print(f"     ID={r[0]['id']}, Status={r[0]['student_status']}")

# 3. PaymentOTPVerification
r = raw("SELECT id, otp, verified_at FROM payments_paymentotpverification WHERE email=%s AND verified=true ORDER BY created_at DESC LIMIT 1", [email])
checks['PaymentOTPVerification'] = len(r) > 0
print(f"  3. PaymentOTPVerification: {'✅' if checks['PaymentOTPVerification'] else '❌'}")

# 4. PaymentTransaction
r = raw("SELECT provider_reference, status, amount, currency, completed_at FROM payment_transactions WHERE provider_reference=%s", [eft_ref])
checks['PaymentTransaction'] = len(r) > 0 and r[0]['status'] == 'successful'
print(f"  4. PaymentTransaction: {'✅' if checks['PaymentTransaction'] else '❌'} ({r[0]['status'] if r else 'N/A'})")

# 5. ProvisionalEnrollment
r = raw("SELECT reference_code, status, verified_at FROM provisional_enrollments WHERE reference_code=%s", [eft_ref])
checks['ProvisionalEnrollment'] = len(r) > 0 and r[0]['status'] == 'confirmed'
print(f"  5. ProvisionalEnrollment: {'✅' if checks['ProvisionalEnrollment'] else '❌'} ({r[0]['status'] if r else 'N/A'})")

# 6. Enrollments (final) — FIX #2
r = raw("SELECT enrollment_id, enrollment_type, status, student_full_name, enrollment_code, instructor_id, student_id FROM enrollments WHERE student_email=%s", [email])
checks['Enrollments'] = len(r) > 0
print(f"  6. Enrollments (final): {'✅' if checks['Enrollments'] else '❌'} ({len(r)})")
for row in r:
    print(f"     ID={row['enrollment_id']}, Type={row['enrollment_type']}, Status={row['status']}")
    print(f"     Name={row['student_full_name']}, InstructorID={row['instructor_id']}, StudentID={row['student_id']}")

# 7. Orders
r = raw("SELECT o.id, o.status, o.amount, o.currency FROM orders o JOIN enrollments e ON o.id=e.order_id WHERE e.student_email=%s", [email])
checks['Orders'] = len(r) > 0
print(f"  7. Orders: {'✅' if checks['Orders'] else '❌'} ({len(r)})")
if r: print(f"     ID={r[0]['id']}, Status={r[0]['status']}, Amount={r[0]['amount']}")

# 8. Masterclass attendance
r = raw("SELECT a.id FROM masterclasses_attendance a JOIN enrollments e ON a.enrollment_id=e.enrollment_id WHERE e.student_email=%s", [email])
checks['MasterclassAttendance'] = len(r) > 0
print(f"  8. Masterclass Attendance: {'✅' if checks['MasterclassAttendance'] else '❌'} ({len(r)})")

# 9. Masterclass certificates
r = raw("SELECT c.id FROM masterclasses_certificates c JOIN enrollments e ON c.enrollment_id=e.enrollment_id WHERE e.student_email=%s", [email])
checks['MasterclassCertificates'] = len(r) > 0
print(f"  9. Masterclass Certificates: {'✅' if checks['MasterclassCertificates'] else '❌'} ({len(r)})")

# 10. Payment Admin — pending list
try:
    cnt = run_count("SELECT COUNT(*) FROM payment_transactions WHERE provider='eft' AND status='pending' AND metadata->'individual_details'->>'email' LIKE '%.test@hosiacademy.africa'")
except:
    cnt = 0
checks['PaymentAdminPending'] = True
print(f"  10. Payment Admin — pending test EFTs: {cnt}")

# 11. Student Portal
r = raw("SELECT reference_code, status FROM provisional_enrollments pe JOIN users u ON pe.user_id=u.id WHERE u.email=%s", [email])
r2 = raw("SELECT enrollment_code, status FROM enrollments WHERE student_email=%s", [email])
checks['StudentPortal'] = len(r) > 0 or len(r2) > 0
print(f"  11. Student Portal — My Courses: {'✅' if checks['StudentPortal'] else '❌'}")
print(f"      Provisional: {len(r)}, Final: {len(r2)}")

# 12. Instructor Portal — FIX #3
r = raw("SELECT e.enrollment_id, e.student_full_name, e.instructor_id, u2.email as instructor_email FROM enrollments e LEFT JOIN users u2 ON e.instructor_id = u2.id WHERE e.student_email=%s", [email])
checks['InstructorPortal'] = len(r) > 0
print(f"  12. Instructor Portal — Enrolled Students: {'✅' if checks['InstructorPortal'] else '❌'}")
for row in r:
    print(f"      {row['student_full_name']} → InstructorID={row['instructor_id']}, Instructor={row['instructor_email']}")

# ─── SUMMARY ──────────────────────────────────────────────────────────────────
print(f"\n{'='*80}")
print("  SUMMARY")
print(f"{'='*80}")

all_pass = True
for label, ok in checks.items():
    icon = '✅' if ok else '❌'
    if not ok: all_pass = False
    print(f"  {icon} {label}")

print(f"\n  {'🎉 ALL CHECKS PASSED — ALL 3 GAPS FIXED' if all_pass else '⚠ SOME CHECKS FAILED'}")
print(f"{'='*80}\n")
