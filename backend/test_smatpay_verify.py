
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

def test_smatpay_amount_verification():
    print("Testing SmatPay initiation and verification...")
    
    # Get test user
    user, _ = User.objects.get_or_create(
        email='verification_test@example.com',
        defaults={'username': 'verification_test@example.com'}
    )
    
    # Create transaction
    transaction = PaymentTransaction.objects.create(
        user=user,
        amount=Decimal('100.00'),
        currency='USD',
        provider='smatpay',
        provider_reference=f'VERIFY-{os.getpid()}',
        description='Verification Test'
    )
    
    # Initialize adapter
    config = ProviderCountryConfig.objects.filter(provider__code='smatpay', country='ZW').first()
    adapter = SmatPayAdapter(config)
    
    try:
        # 1. Initiate
        result = adapter.initiate_payment(
            transaction=transaction,
            callback_url='https://example.com/callback',
            payment_method='visa'
        )
        
        provider_ref = result.get('provider_reference')
        print(f"\nInitiated! Provider Ref: {provider_ref}")
        
        # 2. Verify
        print("\nVerifying status...")
        verify_result = adapter.verify_payment(provider_ref)
        
        print("\nVerification Result:")
        print(json.dumps(verify_result, indent=2))
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_smatpay_amount_verification()
