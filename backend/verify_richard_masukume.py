
import os
import sys
import django
from django.db.models import Prefetch

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.users.models import User
from apps.aicerts_integration.models import AICertsEnrollment
from apps.payments.models import PaymentTransaction

def verify_richard():
    try:
        user = User.objects.get(email='richard.masukume@hosiacademy.co.za')
        print(f"User found: {user.name} ({user.email})")
        print(f"Role ID: {user.role_id}")
        
        # Check enrollments
        enrollments = AICertsEnrollment.objects.filter(user=user)
        print(f"Enrollments: {enrollments.count()}")
        for e in enrollments:
            print(f"- Course: {e.course.title}, Status: {e.aicerts_enrollment_status}")
            
        # Check payments
        payments = PaymentTransaction.objects.filter(user=user)
        print(f"Payments: {payments.count()}")
        for p in payments:
            print(f"- Ref: {p.provider_reference}, Status: {p.status}, Amount: {p.amount}")

    except User.DoesNotExist:
        print("User NOT found!")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    verify_richard()
