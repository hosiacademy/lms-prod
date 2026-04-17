
import os
import sys
import json
import requests
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
import django
django.setup()

from apps.payments.models import PaymentTransaction, ProviderCountryConfig
from apps.payments.adapters.smatpay import SmatPayAdapter
from apps.users.models import User

def test_smatpay_zar_payment():
    print("Testing SmatPay payment with ZAR 81.82...")
    
    # Get test user
    user, _ = User.objects.get_or_create(
        email='zar_test@example.com',
        defaults={'username': 'zar_test@example.com'}
    )
    
    # Create transaction
    transaction = PaymentTransaction.objects.create(
        user=user,
        amount=Decimal('81.82'),
        currency='ZAR',
        provider='smatpay',
        provider_reference=f'ZAR-TEST-{os.getpid()}',
        description='ZAR Amount Persistence Test'
    )
    
    # Initialize adapter
    config = ProviderCountryConfig.objects.filter(provider__code='smatpay', country='ZW').first()
    adapter = SmatPayAdapter(config)
    
    try:
        result = adapter.initiate_payment(
            transaction=transaction,
            callback_url='https://example.com/callback',
            payment_method='visa'
        )
        
        print("\nInitiation Result:")
        print(json.dumps(result, indent=2))
        
        checkout_url = result.get('checkout_url')
        print(f"\nCHECKOUT URL: {checkout_url}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_smatpay_zar_payment()
