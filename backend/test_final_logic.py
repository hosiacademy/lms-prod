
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

def test_smatpay_final_logic():
    print("="*60)
    print("FINAL SMATPAY LOGIC TEST: ZAR 81.82 ($5.00 Base Price)")
    print("="*60)
    
    # Get test user
    user, _ = User.objects.get_or_create(
        email='final_test@example.com',
        defaults={'username': 'final_test@example.com'}
    )
    
    # CASE 1: Typical enrollment (81.82 ZAR converted from $5.00)
    # Metadata contains the TRUTH: amount_usd = 5.00
    print("\nSCENARIO 1: Enrollment with R81.82 (Converted from $5.00)")
    transaction = PaymentTransaction.objects.create(
        user=user,
        amount=Decimal('81.82'),
        currency='ZAR',
        provider='smatpay',
        provider_reference=f'FINAL-TEST-ZAR-{os.getpid()}',
        description='Final ZAR Logic Test',
        metadata={
            'amount_usd': 5.00,
            'exchange_rate': 16.364, # 5.00 * 16.364 = 81.82
            'enrollment_type': 'masterclass'
        }
    )
    
    # Initialize adapter
    config = ProviderCountryConfig.objects.filter(provider__code='smatpay', country='ZW').first()
    adapter = SmatPayAdapter(config)
    
    try:
        # We catch the logs from the adapter by looking at what it sends
        result = adapter.initiate_payment(
            transaction=transaction,
            callback_url='https://example.com/callback',
            payment_method='visa'
        )
        
        # We can't see the internal logs here, but we can see the result and infer
        print("\n[SUCCESS] Payment Initiated")
        print(f"LMS Transaction Amount: {transaction.amount} {transaction.currency}")
        
        # The provider_data in the result usually contains the raw payload if we log it or return it
        # Let's check the result structure
        if 'provider_data' in result:
             # Look for what was actually sent in the response or checkout URL if possible
             pass

    except Exception as e:
        print(f"Error: {e}")

    # CASE 2: No metadata (Emergency Fallback)
    print("\n" + "-"*60)
    print("SCENARIO 2: Emergency Fallback (No amount_usd in metadata)")
    transaction2 = PaymentTransaction.objects.create(
        user=user,
        amount=Decimal('81.82'),
        currency='ZAR',
        provider='smatpay',
        provider_reference=f'FINAL-TEST-FALLBACK-{os.getpid()}',
        description='Final Fallback Logic Test',
        metadata={
            'exchange_rate': 16.364
        }
    )
    
    try:
        adapter.initiate_payment(transaction2, 'https://example.com/callback')
        print("\n[SUCCESS] Fallback Initiation successful")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_smatpay_final_logic()
