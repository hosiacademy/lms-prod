import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.courses.models import Course, CourseProvider
from apps.enrollments.models import ProvisionalEnrollment, EnrollmentStatus
from apps.users.models import User
from apps.payments.models import PaymentTransaction, PaymentStatus, PaymentProvider, PaymentMethod
from django.utils import timezone
from datetime import datetime, timedelta
import time

print('⚡ EFT Payment Flow Test')
print('=======================')

# 1. Get user
user = User.objects.first()
print(f'User: {user.email if user else "No user"}')

# 2. Get or create course
provider, _ = CourseProvider.objects.get_or_create(code='test', name='Test Provider')
course = Course.objects.create(
    provider=provider,
    title='AI Masterclass - EFT Test',
    summary='Test course for EFT payment flow',
    active=True
)
print(f'Course: {course.title}')

# 3. Create enrollment
ref = 'EFT-TEST-' + datetime.now().strftime('%Y%m%d%H%M%S')
enroll = ProvisionalEnrollment.objects.create(
    user=user,
    course=course,
    amount=149.00,
    currency='USD',
    reference=ref,
    status=EnrollmentStatus.PENDING,
    expires_at=timezone.now() + timedelta(hours=48)
)
print(f'Enrollment: {enroll.reference}')

# 4. Create EFT payment
pay_ref = 'STDBNK-' + datetime.now().strftime('%Y%m%d%H%M%S')
payment = PaymentTransaction.objects.create(
    enrollment=enroll,
    provider=PaymentProvider.STANDARD_BANK_API,
    method=PaymentMethod.EFT,
    amount=enroll.amount,
    currency=enroll.currency,
    reference=enroll.reference,
    payment_reference=pay_ref,
    status=PaymentStatus.PENDING,
    metadata={
        'bank_name': 'Standard Bank',
        'account_name': 'Hosi Academy Business Account',
        'account_number': '0123456789',
        'branch_code': '051001',
        'swift_code': 'SBZAZAJJ',
        'instructions': 'Make EFT payment with reference provided'
    }
)
print(f'Payment: {payment.payment_reference}')
print(f'Provider: {payment.get_provider_display()}')
print(f'Method: {payment.get_method_display()}')
print(f'Amount: {payment.amount} {payment.currency}')
print(f'Status: {payment.get_status_display()}')

# 5. Simulate successful payment
print('\nSimulating payment verification...')
time.sleep(1)

payment.status = PaymentStatus.PAID
payment.paid_at = timezone.now()
payment.save()

enroll.status = EnrollmentStatus.SUBMITTED
enroll.save()

print('Payment verified!')
print('Enrollment submitted!')

print('\nTest Complete!')
print(f'Enrollment: {enroll.reference}')
print(f'Payment: {payment.payment_reference}')
print(f'Final Status: {enroll.get_status_display()}')
