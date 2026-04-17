#!/usr/bin/env python
"""
EFT Enrollment End-to-End Test (Direct function calls, no HTTP)
Tests full enrollment flow for model students in:
- South Africa (ZA)
- Kenya (KE)
- Zimbabwe (ZW)
- Zambia (ZM)
"""

import os
import sys
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
sys.path.insert(0, '/app')

import django
django.setup()

from django.test import RequestFactory
from django.utils import timezone
from apps.payments.models import PaymentOTPVerification, PaymentTransaction, CompanyBankAccount
from apps.enrollments.models import ProvisionalEnrollment
from apps.payments.views.otp_views import SendPaymentOTPView, VerifyPaymentOTPView
from apps.payments.views.eft_views import initiate_eft_payment
from apps.enrollments.views import create_provisional_enrollment

factory = RequestFactory()

# Model students
TEST_STUDENTS = {
    'ZA': {
        'name': 'Thabo Mokoena',
        'email': 'thabo.mokoena.test@hosiacademy.africa',
        'phone': '+27123456789',
        'country': 'ZA',
        'country_name': 'South Africa',
        'city': 'Johannesburg',
        'program_id': 102,
        'program_type': 'masterclass',
        'amount': 5.0,
        'currency': 'USD',
    },
    'KE': {
        'name': 'Amina Wanjiku',
        'email': 'amina.wanjiku.test@hosiacademy.africa',
        'phone': '+254712345678',
        'country': 'KE',
        'country_name': 'Kenya',
        'city': 'Nairobi',
        'program_id': 101,
        'program_type': 'masterclass',
        'amount': 5.0,
        'currency': 'USD',
    },
    'ZW': {
        'name': 'Tendai Chikwanha',
        'email': 'tendai.chikwanha.test@hosiacademy.africa',
        'phone': '+263771234567',
        'country': 'ZW',
        'country_name': 'Zimbabwe',
        'city': 'Harare',
        'program_id': 1,
        'program_type': 'masterclass',
        'amount': 500.0,
        'currency': 'USD',
    },
    'ZM': {
        'name': 'Chanda Mulenga',
        'email': 'chanda.mulenga.test@hosiacademy.africa',
        'phone': '+260971234567',
        'country': 'ZM',
        'country_name': 'Zambia',
        'city': 'Lusaka',
        'program_id': 5,
        'program_type': 'masterclass',
        'amount': 500.0,
        'currency': 'USD',
    },
}

results = {}


def print_section(title):
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")


def print_step(step, desc):
    print(f"  [{step}] {desc}")


def get_otp_from_db(email):
    otp_record = PaymentOTPVerification.objects.filter(
        email=email.lower(),
        verified=False,
        is_valid=True
    ).order_by('-created_at').first()
    if otp_record:
        return otp_record.otp
    return None


def test_send_otp(country_code, student):
    print_step(1, f"Sending OTP for {student['name']} ({country_code})")
    
    request = factory.post(
        '/api/v1/payments/send-otp/',
        data=json.dumps({
            'email': student['email'],
            'amount': student['amount'],
            'currency': student['currency'],
            'country': student['country'],
        }),
        content_type='application/json'
    )
    
    view = SendPaymentOTPView.as_view()
    response = view(request)
    response.render() if hasattr(response, 'render') else None
    
    if response.status_code == 200:
        data = json.loads(response.content)
        print(f"    ✅ OTP sent to {student['email']}")
        print(f"    📧 Expires in: {data.get('expires_in', 'N/A')}s")
        return True
    else:
        print(f"    ❌ HTTP {response.status_code}")
        try:
            print(f"    {response.content.decode()[:300]}")
        except:
            pass
        return False


def test_verify_otp(country_code, student):
    print_step(2, f"Verifying OTP for {student['name']} ({country_code})")
    
    otp = get_otp_from_db(student['email'])
    if not otp:
        print(f"    ❌ Could not retrieve OTP from database")
        return None
    
    print(f"    🔑 OTP from DB: {otp}")
    
    request = factory.post(
        '/api/v1/payments/verify-otp/',
        data=json.dumps({
            'email': student['email'],
            'otp': otp,
        }),
        content_type='application/json'
    )
    
    view = VerifyPaymentOTPView.as_view()
    response = view(request)
    response.render() if hasattr(response, 'render') else None
    
    if response.status_code == 200:
        data = json.loads(response.content)
        token = data.get('payment_token')
        print(f"    ✅ OTP verified")
        print(f"    🎫 Token: {token[:20] if token else 'N/A'}...")
        return token
    else:
        print(f"    ❌ HTTP {response.status_code}")
        try:
            print(f"    {response.content.decode()[:300]}")
        except:
            pass
        return None


def test_initiate_eft(country_code, student):
    print_step(3, f"Initiating EFT for {student['name']} ({country_code})")
    
    request = factory.post(
        '/api/v1/payments/eft/initiate/',
        data=json.dumps({
            'program_id': str(student['program_id']),
            'type': student['program_type'],
            'amount': student['amount'],
            'currency': student['currency'],
            'country': student['country'],
            'metadata': {
                'enrollment_type': student['program_type'],
                'program_title': f"Test {student['program_type']}",
                'student_name': student['name'],
                'test_run': True,
            },
            'individual_details': {
                'full_name': student['name'],
                'email': student['email'],
                'phone': student['phone'],
            },
        }),
        content_type='application/json'
    )
    
    response = initiate_eft_payment(request)
    response.render() if hasattr(response, 'render') else None
    
    if response.status_code in [200, 201]:
        data = json.loads(response.content)
        ref = data.get('reference', 'N/A')
        bank = data.get('bank_details', {})
        
        print(f"    ✅ EFT initiated")
        print(f"    📋 Reference: {ref}")
        print(f"    💰 Amount: {data.get('amount')} {data.get('currency')}")
        print(f"    🏦 Bank: {bank.get('bank_name', 'N/A')}")
        print(f"    📝 Account: {bank.get('account_name', 'N/A')}")
        print(f"    🔢 Account #: {bank.get('account_number', 'N/A')}")
        print(f"    📍 Branch: {bank.get('branch_code', 'N/A')}")
        if bank.get('swift_code'):
            print(f"    🌐 SWIFT: {bank.get('swift_code')}")
        print(f"    ⏰ Expires: {data.get('expires_at', 'N/A')}")
        
        return data
    else:
        print(f"    ❌ HTTP {response.status_code}")
        try:
            print(f"    {response.content.decode()[:300]}")
        except:
            pass
        return None


def test_create_provisional(country_code, student, eft_data):
    print_step(4, f"Creating provisional enrollment for {student['name']} ({country_code})")
    
    reference = eft_data.get('reference')
    
    request = factory.post(
        '/api/v1/enrollments/provisional/',
        data=json.dumps({
            'reference_code': reference,
            'payment_method': 'eft',
            'enrollment_type': student['program_type'],
            'programme_id': student['program_id'],
            'individual_details': {
                'full_name': student['name'],
                'email': student['email'],
                'phone': student['phone'],
                'country': student['country'],
                'city': student['city'],
            },
        }),
        content_type='application/json'
    )
    
    try:
        response = create_provisional_enrollment(request)
        response.render() if hasattr(response, 'render') else None
        
        if response.status_code in [200, 201]:
            data = json.loads(response.content)
            print(f"    ✅ Provisional enrollment created")
            print(f"    📋 ID: {data.get('id', 'N/A')}")
            print(f"    📊 Status: {data.get('status', 'N/A')}")
            return data
        else:
            print(f"    ❌ HTTP {response.status_code}")
            try:
                print(f"    {response.content.decode()[:300]}")
            except:
                pass
            return None
    except Exception as e:
        print(f"    ❌ Exception: {e}")
        import traceback
        traceback.print_exc()
        return None


def verify_db(country_code, student, eft_data):
    print_step(5, f"Verifying DB records for {student['name']} ({country_code})")
    
    reference = eft_data.get('reference')
    errors = []
    
    # PaymentTransaction
    try:
        tx = PaymentTransaction.objects.filter(provider_reference=reference).first()
        if tx:
            print(f"    ✅ PaymentTransaction: {tx.provider_reference}")
            print(f"       Status: {tx.status}")
            print(f"       Amount: {tx.amount} {tx.currency}")
            print(f"       Provider: {tx.provider}")
        else:
            errors.append("PaymentTransaction not found")
            print(f"    ❌ PaymentTransaction NOT found")
    except Exception as e:
        errors.append(str(e))
        print(f"    ❌ Error: {e}")
    
    # ProvisionalEnrollment
    try:
        pe = ProvisionalEnrollment.objects.filter(reference_code=reference).first()
        if pe:
            print(f"    ✅ ProvisionalEnrollment: {pe.reference_code}")
            print(f"       Status: {pe.status}")
            print(f"       Expires: {pe.expires_at}")
        else:
            errors.append("ProvisionalEnrollment not found")
            print(f"    ❌ ProvisionalEnrollment NOT found")
    except Exception as e:
        errors.append(str(e))
        print(f"    ❌ Error: {e}")
    
    # OTP record
    try:
        otp = PaymentOTPVerification.objects.filter(
            email=student['email'].lower(),
            verified=True
        ).order_by('-created_at').first()
        if otp:
            print(f"    ✅ OTPVerification: verified={otp.verified}")
        else:
            print(f"    ⚠ OTPVerification not found")
    except Exception as e:
        print(f"    ⚠ OTP check error: {e}")
    
    return len(errors) == 0, errors


def run_country_test(country_code, student):
    print_section(f"TESTING: {student['country_name']} ({country_code})")
    print(f"  Student: {student['name']}")
    print(f"  Email:   {student['email']}")
    print(f"  Phone:   {student['phone']}")
    print(f"  Program: ID={student['program_id']}")
    print(f"  Amount:  {student['amount']} {student['currency']}")
    print()
    
    r = {'student': student['name'], 'country': country_code, 'steps': {}, 'errors': []}
    
    # Step 1
    if not test_send_otp(country_code, student):
        r['errors'].append('OTP send failed')
        results[country_code] = r
        return r
    r['steps']['send_otp'] = 'PASS'
    
    # Step 2
    token = test_verify_otp(country_code, student)
    if not token:
        r['errors'].append('OTP verify failed')
        results[country_code] = r
        return r
    r['steps']['verify_otp'] = 'PASS'
    
    # Step 3
    eft = test_initiate_eft(country_code, student)
    if not eft:
        r['errors'].append('EFT initiate failed')
        results[country_code] = r
        return r
    r['steps']['initiate_eft'] = 'PASS'
    r['eft_reference'] = eft.get('reference')
    r['bank_details'] = eft.get('bank_details', {})
    
    # Step 4
    prov = test_create_provisional(country_code, student, eft)
    if not prov:
        r['errors'].append('Provisional enrollment failed')
        results[country_code] = r
        return r
    r['steps']['provisional_enrollment'] = 'PASS'
    
    # Step 5
    ok, errs = verify_db(country_code, student, eft)
    r['steps']['db_verification'] = 'PASS' if ok else 'FAIL'
    r['errors'].extend(errs)
    
    results[country_code] = r
    return r


def print_summary():
    print_section("TEST SUMMARY")
    
    all_pass = True
    for code in ['ZA', 'KE', 'ZW', 'ZM']:
        r = results.get(code, {})
        name = r.get('student', '?')
        steps = r.get('steps', {})
        errors = r.get('errors', [])
        ref = r.get('eft_reference', 'N/A')
        bank = r.get('bank_details', {})
        
        status = '✅ PASS' if not errors else '❌ FAIL'
        if errors:
            all_pass = False
        
        print(f"\n  {status}  {code} - {name}")
        print(f"      EFT Ref: {ref}")
        print(f"      Bank: {bank.get('bank_name', '?')} / {bank.get('account_name', '?')}")
        
        for step, res in steps.items():
            icon = '✅' if res == 'PASS' else '❌'
            print(f"      {icon} {step}")
        
        for err in errors:
            print(f"      ⚠ {err}")
    
    print(f"\n{'='*80}")
    if all_pass:
        print("  🎉 ALL 4 COUNTRIES PASSED")
    else:
        print("  ⚠ SOME TESTS FAILED")
    print(f"{'='*80}\n")


if __name__ == '__main__':
    print_section("🚀 EFT ENROLLMENT END-TO-END TEST")
    print("  🇿🇦 South Africa - Thabo Mokoena")
    print("  🇰🇪 Kenya - Amina Wanjiku")
    print("  🇿🇼 Zimbabwe - Tendai Chikwanha")
    print("  🇿🇲 Zambia - Chanda Mulenga")
    print()
    
    for code, student in TEST_STUDENTS.items():
        run_country_test(code, student)
    
    print_summary()
