# backend/seed_mock_provider.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.payments.models import PaymentProviderModel, ProviderCountryConfig, PaymentProvider

def seed_mock():
    # 1. Create Mock Provider
    provider, created = PaymentProviderModel.objects.get_or_create(
        code=PaymentProvider.MOCK,
        defaults={
            'name': 'Mock Payment (Test)',
            'category': 'other',
            'is_active': True,
            'is_recommended': False,
            'priority': 0,
        }
    )
    if not created:
        provider.is_active = True
        provider.save()
    
    # 2. Create Configs for common countries
    countries = ['ZA', 'KE', 'NG', 'GH', 'ZW', 'US']
    for country in countries:
        config, created = ProviderCountryConfig.objects.get_or_create(
            provider=provider,
            country=country,
            defaults={
                'is_active': True,
                'is_sandbox': True,
                'min_amount': 1.0,
                'max_amount': 1000000.0,
                'supported_currencies': ['USD', 'ZAR', 'KES', 'NGN', 'GHS'],
            }
        )
        if not created:
            config.is_active = True
            config.is_sandbox = True
            config.save()
            
    print(f"Successfully seeded Mock Provider for {', '.join(countries)}")

if __name__ == "__main__":
    seed_mock()
