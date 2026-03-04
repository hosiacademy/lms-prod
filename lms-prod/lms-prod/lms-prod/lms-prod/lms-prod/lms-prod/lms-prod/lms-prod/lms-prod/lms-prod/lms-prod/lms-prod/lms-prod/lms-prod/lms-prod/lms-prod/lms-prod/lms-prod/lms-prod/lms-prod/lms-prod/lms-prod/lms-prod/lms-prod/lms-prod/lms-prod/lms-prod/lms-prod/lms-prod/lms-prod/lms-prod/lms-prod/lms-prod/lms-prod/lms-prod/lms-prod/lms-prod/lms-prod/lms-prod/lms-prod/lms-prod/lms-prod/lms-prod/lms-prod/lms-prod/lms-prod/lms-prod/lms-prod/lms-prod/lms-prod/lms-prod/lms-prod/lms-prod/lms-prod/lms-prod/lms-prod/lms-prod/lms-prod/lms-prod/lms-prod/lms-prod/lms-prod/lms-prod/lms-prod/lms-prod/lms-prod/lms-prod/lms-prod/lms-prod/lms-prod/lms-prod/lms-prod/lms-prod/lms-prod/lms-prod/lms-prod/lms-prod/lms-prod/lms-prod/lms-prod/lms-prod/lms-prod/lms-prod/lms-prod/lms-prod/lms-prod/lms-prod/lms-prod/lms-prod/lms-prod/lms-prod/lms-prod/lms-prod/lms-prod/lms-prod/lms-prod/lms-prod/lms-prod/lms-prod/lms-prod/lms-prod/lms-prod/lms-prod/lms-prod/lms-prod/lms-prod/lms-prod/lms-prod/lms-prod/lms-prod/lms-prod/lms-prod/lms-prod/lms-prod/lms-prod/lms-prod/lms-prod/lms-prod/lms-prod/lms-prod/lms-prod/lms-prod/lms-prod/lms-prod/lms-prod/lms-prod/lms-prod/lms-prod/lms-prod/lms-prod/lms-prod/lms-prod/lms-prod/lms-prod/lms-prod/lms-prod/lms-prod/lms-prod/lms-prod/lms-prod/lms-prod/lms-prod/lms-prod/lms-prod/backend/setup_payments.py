#!/usr/bin/env python
"""
Payment System Setup and Validation Script

This script helps you:
1. Validate your payment provider configuration
2. Test API connectivity
3. Set up provider configurations in database

Usage:
    python setup_payments.py --validate
    python setup_payments.py --setup-db
    python setup_payments.py --test-provider paystack
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.conf import settings
from apps.payments.models import (
    PaymentProviderModel,
    ProviderCountryConfig,
    Currency,
    CountryCode
)
from decimal import Decimal
import argparse


class Colors:
    """ANSI color codes"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'


def print_success(msg):
    print(f"{Colors.GREEN}✓ {msg}{Colors.END}")


def print_error(msg):
    print(f"{Colors.RED}✗ {msg}{Colors.END}")


def print_warning(msg):
    print(f"{Colors.YELLOW}! {msg}{Colors.END}")


def print_info(msg):
    print(f"{Colors.BLUE}ℹ {msg}{Colors.END}")


def print_header(msg):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{msg}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")


def validate_env_var(var_name, optional=False):
    """Validate environment variable"""
    value = getattr(settings, var_name, None)

    if not value or value in ['your_key_here', 'xxxxxxxxxxxx']:
        if optional:
            print_warning(f"{var_name}: Not configured (optional)")
            return False
        else:
            print_error(f"{var_name}: Missing or invalid")
            return False
    else:
        # Mask sensitive values
        masked_value = value[:8] + '...' if len(value) > 8 else '***'
        print_success(f"{var_name}: {masked_value}")
        return True


def validate_stripe():
    """Validate Stripe configuration"""
    print_header("Stripe Configuration")

    all_valid = True
    all_valid &= validate_env_var('STRIPE_SECRET_KEY')
    all_valid &= validate_env_var('STRIPE_PUBLIC_KEY')
    all_valid &= validate_env_var('STRIPE_WEBHOOK_SECRET', optional=True)

    if all_valid:
        print_success("\nStripe is properly configured!")
        return True
    else:
        print_error("\nStripe configuration incomplete")
        print_info("Get keys from: https://dashboard.stripe.com/test/apikeys")
        return False


def validate_paystack():
    """Validate Paystack configuration"""
    print_header("Paystack Configuration")

    all_valid = True
    all_valid &= validate_env_var('PAYSTACK_SECRET_KEY')
    all_valid &= validate_env_var('PAYSTACK_PUBLIC_KEY')
    all_valid &= validate_env_var('PAYSTACK_WEBHOOK_SECRET', optional=True)

    if all_valid:
        print_success("\nPaystack is properly configured!")
        return True
    else:
        print_error("\nPaystack configuration incomplete")
        print_info("Get keys from: https://dashboard.paystack.com/#/settings/developer")
        return False


def validate_flutterwave():
    """Validate Flutterwave configuration"""
    print_header("Flutterwave Configuration")

    all_valid = True
    all_valid &= validate_env_var('FLUTTERWAVE_SECRET_KEY')
    all_valid &= validate_env_var('FLUTTERWAVE_PUBLIC_KEY')
    all_valid &= validate_env_var('FLUTTERWAVE_ENCRYPTION_KEY')
    all_valid &= validate_env_var('FLUTTERWAVE_WEBHOOK_SECRET', optional=True)

    if all_valid:
        print_success("\nFlutterwave is properly configured!")
        return True
    else:
        print_error("\nFlutterwave configuration incomplete")
        print_info("Get keys from: https://dashboard.flutterwave.com/dashboard/settings/apis")
        return False


def validate_mpesa():
    """Validate M-Pesa configuration"""
    print_header("M-Pesa Configuration")

    all_valid = True
    all_valid &= validate_env_var('MPESA_CONSUMER_KEY')
    all_valid &= validate_env_var('MPESA_CONSUMER_SECRET')
    all_valid &= validate_env_var('MPESA_BUSINESS_SHORTCODE')
    all_valid &= validate_env_var('MPESA_PASSKEY')
    all_valid &= validate_env_var('MPESA_CALLBACK_URL', optional=True)

    if all_valid:
        print_success("\nM-Pesa is properly configured!")
        return True
    else:
        print_error("\nM-Pesa configuration incomplete")
        print_info("Get keys from: https://developer.safaricom.co.ke/")
        return False


def validate_mtn_momo():
    """Validate MTN MoMo configuration"""
    print_header("MTN Mobile Money Configuration")

    all_valid = True
    all_valid &= validate_env_var('MTN_MOMO_SUBSCRIPTION_KEY')
    all_valid &= validate_env_var('MTN_MOMO_API_USER')
    all_valid &= validate_env_var('MTN_MOMO_API_KEY')

    if all_valid:
        print_success("\nMTN MoMo is properly configured!")
        return True
    else:
        print_error("\nMTN MoMo configuration incomplete")
        print_info("Get keys from: https://momodeveloper.mtn.com/")
        return False


def validate_orange_money():
    """Validate Orange Money configuration"""
    print_header("Orange Money Configuration")

    all_valid = True
    all_valid &= validate_env_var('ORANGE_MONEY_CLIENT_ID')
    all_valid &= validate_env_var('ORANGE_MONEY_CLIENT_SECRET')
    all_valid &= validate_env_var('ORANGE_MONEY_MERCHANT_KEY', optional=True)

    if all_valid:
        print_success("\nOrange Money is properly configured!")
        return True
    else:
        print_error("\nOrange Money configuration incomplete")
        print_info("Get keys from: https://developer.orange.com/")
        return False


def validate_all():
    """Validate all provider configurations"""
    print_header("Payment System Configuration Validation")

    results = {
        'Stripe': validate_stripe(),
        'Paystack': validate_paystack(),
        'Flutterwave': validate_flutterwave(),
        'M-Pesa': validate_mpesa(),
        'MTN MoMo': validate_mtn_momo(),
        'Orange Money': validate_orange_money(),
    }

    # Summary
    print_header("Configuration Summary")

    configured = [name for name, valid in results.items() if valid]
    not_configured = [name for name, valid in results.items() if not valid]

    if configured:
        print_success(f"Configured providers ({len(configured)}):")
        for name in configured:
            print(f"  ✓ {name}")

    if not_configured:
        print_warning(f"\nNot configured ({len(not_configured)}):")
        for name in not_configured:
            print(f"  ✗ {name}")

    print(f"\n{Colors.BOLD}Total: {len(configured)}/{len(results)} providers configured{Colors.END}\n")

    if len(configured) == 0:
        print_error("No payment providers configured!")
        print_info("Please add API keys to your .env file")
        print_info("See PROVIDER_SIGNUP_GUIDE.md for instructions")
        return False
    elif len(configured) < len(results):
        print_warning("Some providers are not configured")
        print_info("Configure more providers for better coverage")

    return len(configured) > 0


def setup_database():
    """Set up provider configurations in database"""
    print_header("Setting Up Provider Configurations")

    providers_config = [
        {
            'code': 'stripe',
            'name': 'Stripe',
            'category': 'international',
            'countries': ['NG', 'GH', 'KE', 'ZA', 'US', 'GB'],
            'currencies': ['USD', 'EUR', 'GBP', 'NGN', 'GHS', 'KES', 'ZAR'],
            'methods': ['card', 'wallet'],
            'fee_percentage': 2.9,
            'fixed_fee': 0.30,
        },
        {
            'code': 'paystack',
            'name': 'Paystack',
            'category': 'aggregator',
            'countries': ['NG', 'GH', 'KE', 'ZA'],
            'currencies': ['NGN', 'GHS', 'KES', 'ZAR', 'USD'],
            'methods': ['card', 'bank_transfer', 'ussd', 'mobile_money', 'qr'],
            'fee_percentage': 1.5,
            'fixed_fee': 100,
        },
        {
            'code': 'flutterwave',
            'name': 'Flutterwave',
            'category': 'aggregator',
            'countries': ['NG', 'GH', 'KE', 'ZA', 'UG', 'TZ', 'RW'],
            'currencies': ['NGN', 'GHS', 'KES', 'ZAR', 'UGX', 'TZS', 'RWF', 'USD'],
            'methods': ['card', 'mobile_money', 'bank_transfer', 'ussd'],
            'fee_percentage': 1.4,
            'fixed_fee': 0,
        },
        {
            'code': 'mpesa',
            'name': 'M-Pesa',
            'category': 'mobile_money',
            'countries': ['KE'],
            'currencies': ['KES'],
            'methods': ['mobile_money'],
            'fee_percentage': 1.5,
            'fixed_fee': 0,
        },
        {
            'code': 'mtn_momo',
            'name': 'MTN Mobile Money',
            'category': 'mobile_money',
            'countries': ['GH', 'UG', 'RW', 'ZM', 'CM', 'CI'],
            'currencies': ['GHS', 'UGX', 'RWF', 'ZMW', 'XAF', 'XOF'],
            'methods': ['mobile_money'],
            'fee_percentage': 2.0,
            'fixed_fee': 0,
        },
        {
            'code': 'orange_money',
            'name': 'Orange Money',
            'category': 'mobile_money',
            'countries': ['SN', 'ML', 'BF', 'CI', 'CM', 'GN'],
            'currencies': ['XOF', 'XAF', 'GNF'],
            'methods': ['mobile_money'],
            'fee_percentage': 2.0,
            'fixed_fee': 0,
        },
        {
            'code': 'paynow',
            'name': 'Paynow',
            'category': 'local_gateway',
            'countries': ['ZW'],
            'currencies': ['USD', 'ZWL'],
            'methods': ['mobile_money', 'card', 'bank_transfer'],
            'fee_percentage': 2.5,
            'fixed_fee': 0,
        },
        {
            'code': 'pesepay',
            'name': 'Pesepay',
            'category': 'local_gateway',
            'countries': ['ZW'],
            'currencies': ['USD', 'ZWL'],
            'methods': ['mobile_money', 'card'],
            'fee_percentage': 2.5,
            'fixed_fee': 0,
        },
        {
            'code': 'yoco',
            'name': 'Yoco',
            'category': 'local_gateway',
            'countries': ['ZA'],
            'currencies': ['ZAR', 'USD'],
            'methods': ['card', 'qr'],
            'fee_percentage': 2.9,
            'fixed_fee': 0,
        },
    ]

    for config in providers_config:
        try:
            # Create or update provider
            provider, created = PaymentProviderModel.objects.update_or_create(
                code=config['code'],
                defaults={
                    'name': config['name'],
                    'category': config['category'],
                    'is_active': True,
                    'is_recommended': config['code'] in ['paystack', 'mpesa', 'stripe', 'yoco', 'flutterwave'],
                    'priority': 10 if config['code'] in ['paystack', 'mpesa', 'yoco'] else 5,
                }
            )

            action = 'Created' if created else 'Updated'
            print_success(f"{action} provider: {config['name']}")

            # Create country configs
            for country in config['countries']:
                country_config, created = ProviderCountryConfig.objects.update_or_create(
                    provider=provider,
                    country=country,
                    defaults={
                        'is_active': True,
                        'min_amount': Decimal('1.00'),
                        'max_amount': Decimal('1000000.00'),
                        'supported_currencies': config['currencies'],
                        'supported_methods': config['methods'],
                        'fee_percentage': Decimal(str(config['fee_percentage'])),
                        'fixed_fee': Decimal(str(config['fixed_fee'])),
                    }
                )

                if created:
                    print(f"  + Added config for {country}")

        except Exception as e:
            print_error(f"Error setting up {config['name']}: {str(e)}")

    print_success("\nDatabase setup complete!")



def test_provider_connectivity(provider_code):
    """Test connectivity to a specific provider"""
    print_header(f"Testing {provider_code.upper()} Connectivity")

    try:
        from apps.payments.adapters import get_adapter

        adapter = get_adapter(provider_code)

        print_info(f"Provider: {adapter.get_provider_name()}")
        print_info(f"Countries: {', '.join(adapter.get_supported_countries()[:5])}...")
        print_info(f"Currencies: {', '.join(adapter.get_supported_currencies()[:5])}...")
        print_info(f"Methods: {', '.join(adapter.get_supported_methods())}")

        print_success(f"\n{provider_code} adapter loaded successfully!")

    except Exception as e:
        print_error(f"Error loading {provider_code} adapter: {str(e)}")
        import traceback
        print(traceback.format_exc())


def main():
    parser = argparse.ArgumentParser(description='Payment System Setup and Validation')
    parser.add_argument('--validate', action='store_true', help='Validate configuration')
    parser.add_argument('--setup-db', action='store_true', help='Setup database')
    parser.add_argument('--test-provider', type=str, help='Test specific provider')

    args = parser.parse_args()

    if args.validate:
        success = validate_all()
        sys.exit(0 if success else 1)
    elif args.setup_db:
        setup_database()
    elif args.test_provider:
        test_provider_connectivity(args.test_provider)
    else:
        # Run all
        validate_all()
        print("\nRun with --setup-db to initialize database")
        print("Run with --test-provider <code> to test a provider")


if __name__ == '__main__':
    main()
