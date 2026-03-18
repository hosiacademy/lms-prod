#!/usr/bin/env python3
"""
Zimbabwe PayNow Exclusive Setup Script
Deactivates all providers for Zimbabwe EXCEPT PayNow
"""

import os
import sys
import django

sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.payments.models import ProviderCountryConfig, PaymentProvider

print("="*60)
print("🇿🇼 Zimbabwe PayNow Exclusive Configuration")
print("="*60)
print()

# Get all provider configs for Zimbabwe
configs = ProviderCountryConfig.objects.filter(country='ZW').select_related('provider')

print(f"Found {configs.count()} provider(s) configured for Zimbabwe:")
print()

paynow_config = None
others_deactivated = 0

for config in configs:
    provider = config.provider
    print(f"  • {provider.code}: {provider.name}")
    
    if provider.code == 'paynow':
        paynow_config = config
        print(f"    ✓ Keeping PayNow ACTIVE")
    else:
        # Deactivate all other providers
        config.is_active = False
        config.save()
        others_deactivated += 1
        print(f"    ✗ Deactivating (PayNow is exclusive for ZW)")

print()
print("-"*60)
print(f"Results:")
print(f"  • PayNow: {'ACTIVE ✓' if paynow_config else 'NOT FOUND ✗'}")
print(f"  • Other providers deactivated: {others_deactivated}")
print()

# Ensure PayNow is active
if paynow_config:
    paynow_config.is_active = True
    paynow_config.save()
    print("✅ Zimbabwe configured: PayNow is now the EXCLUSIVE provider!")
else:
    print("⚠️  WARNING: PayNow not configured for Zimbabwe!")
    print("Creating PayNow configuration...")
    
    # Try to create PayNow config
    try:
        paynow_provider = PaymentProvider.objects.get(code='paynow')
        ProviderCountryConfig.objects.create(
            provider=paynow_provider,
            country='ZW',
            is_active=True,
            min_amount=1,
            max_amount=10000,
            fee_percentage=0,
            fixed_fee=0,
            supported_currencies=['USD', 'ZWL']
        )
        print("✅ PayNow configuration created for Zimbabwe!")
    except Exception as e:
        print(f"✗ Error creating PayNow config: {e}")

print()
print("="*60)
print("Configuration Complete!")
print("="*60)
