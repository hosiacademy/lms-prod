#!/usr/bin/env python
"""Update SmatPay credentials in the database"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
sys.path.insert(0, '/home/tk/lms-prod/backend')
django.setup()

from apps.payments.models import ProviderCountryConfig, PaymentProviderModel

# New credentials
NEW_MERCHANT_ID = "1221774024300122"
NEW_API_KEY = "3X0NgDdl4J3xlcaQ9SHRz"
NEW_MERCHANT_KEY = "54e8f140-c8c7-4a6a-9d4a-4436c52076b8"
NEW_PROFILE_ID = "144"

try:
    # Find SmatPay provider
    smatpay_provider = PaymentProviderModel.objects.get(code='smatpay')
    print(f"✅ Found SmatPay provider: {smatpay_provider.name}")
    
    # Find Zimbabwe config
    try:
        zw_config = ProviderCountryConfig.objects.get(
            provider=smatpay_provider,
            country='ZW'
        )
        print(f"✅ Found Zimbabwe config (ID: {zw_config.id})")
        
        # Update credentials
        zw_config.merchant_id = NEW_MERCHANT_ID
        zw_config.api_key = NEW_API_KEY
        zw_config.secret_key = NEW_MERCHANT_KEY
        
        # Update metadata with profile_id
        if not zw_config.metadata:
            zw_config.metadata = {}
        zw_config.metadata['profile_id'] = NEW_PROFILE_ID
        
        zw_config.save()
        
        print("\n✅ Credentials updated successfully!")
        print("\nUpdated values:")
        print(f"  Merchant ID: {zw_config.merchant_id}")
        print(f"  API Key: {zw_config.api_key}")
        print(f"  Merchant Key: {zw_config.secret_key}")
        print(f"  Profile ID: {zw_config.metadata.get('profile_id')}")
        
    except ProviderCountryConfig.DoesNotExist:
        print("❌ Zimbabwe config not found. Creating new one...")
        
        zw_config = ProviderCountryConfig.objects.create(
            provider=smatpay_provider,
            country='ZW',
            is_active=True,
            is_sandbox=False,
            merchant_id=NEW_MERCHANT_ID,
            api_key=NEW_API_KEY,
            secret_key=NEW_MERCHANT_KEY,
            metadata={'profile_id': NEW_PROFILE_ID},
            api_url='https://live.smatpay.africa',
            supported_currencies=['USD', 'ZAR'],
            supported_methods=['card', 'eft', 'mobile_money'],
        )
        
        print("✅ Created new Zimbabwe config with credentials")
        print(f"\nUpdated values:")
        print(f"  Merchant ID: {zw_config.merchant_id}")
        print(f"  API Key: {zw_config.api_key}")
        print(f"  Merchant Key: {zw_config.secret_key}")
        print(f"  Profile ID: {zw_config.metadata.get('profile_id')}")

except PaymentProviderModel.DoesNotExist:
    print("❌ SmatPay provider not found in database!")
    print("Please create the provider first via Django admin or shell.")
