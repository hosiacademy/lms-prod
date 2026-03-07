# apps/payments/management/commands/seed_country_providers.py
"""
Management command to seed country-provider relationships

Usage:
    python manage.py seed_country_providers
    
This command:
1. Creates/updates Country records in localization_countries
2. Creates/updates PaymentProviderModel records
3. Creates ProviderCountryConfig linking providers to countries
4. Creates CountryPaymentLandscape with payment ecosystem data
"""
import json
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.localization.models import Country, Language
from apps.payments.models import (
    PaymentProviderModel, ProviderCountryConfig, CountryPaymentLandscape,
    PaymentProvider, ProviderCategory, Currency
)


class Command(BaseCommand):
    help = 'Seed African countries with their payment providers'

    # Comprehensive African countries with payment providers
    AFRICAN_COUNTRIES = {
        'ZW': {
            'name': 'Zimbabwe',
            'currency': 'USD',
            'mobile_money_penetration': 65.0,
            'card_penetration': 15.0,
            'internet_penetration': 64.0,
            'dominant_methods': ['mobile_money', 'ussd', 'bank_transfer'],
            'providers': [
                # Critical local providers
                {'code': 'paynow', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'ecash', 'active': True, 'recommended': True, 'priority': 2},
                {'code': 'onemoney', 'active': True, 'recommended': False, 'priority': 3},
                {'code': 'telecash', 'active': True, 'recommended': False, 'priority': 4},
                # Regional providers
                {'code': 'pesapal', 'active': True, 'recommended': False, 'priority': 5},
                {'code': 'flutterwave', 'active': True, 'recommended': False, 'priority': 6},
                # International fallbacks
                {'code': 'paypal', 'active': False, 'recommended': False, 'priority': 10},
            ],
            'central_bank': 'Reserve Bank of Zimbabwe',
            'regulatory_body': 'RBZ',
        },
        'KE': {
            'name': 'Kenya',
            'currency': 'KES',
            'mobile_money_penetration': 83.0,
            'card_penetration': 25.0,
            'internet_penetration': 91.0,
            'dominant_methods': ['mobile_money', 'ussd', 'bank_transfer'],
            'providers': [
                # M-Pesa is king
                {'code': 'mpesa', 'active': True, 'recommended': True, 'priority': 1},
                # Other mobile money
                {'code': 'airtel_money', 'active': True, 'recommended': False, 'priority': 2},
                # Aggregators
                {'code': 'flutterwave', 'active': True, 'recommended': True, 'priority': 3},
                {'code': 'paystack', 'active': True, 'recommended': True, 'priority': 4},
                {'code': 'pesapal', 'active': True, 'recommended': True, 'priority': 5},
                # Cards
                {'code': 'dpo', 'active': True, 'recommended': False, 'priority': 6},
            ],
            'central_bank': 'Central Bank of Kenya',
            'regulatory_body': 'CBK',
        },
        'NG': {
            'name': 'Nigeria',
            'currency': 'NGN',
            'mobile_money_penetration': 45.0,
            'card_penetration': 35.0,
            'internet_penetration': 55.0,
            'dominant_methods': ['card', 'bank_transfer', 'ussd'],
            'providers': [
                # Local giants
                {'code': 'paystack', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'flutterwave', 'active': True, 'recommended': True, 'priority': 2},
                {'code': 'monnify', 'active': True, 'recommended': True, 'priority': 3},
                {'code': 'interswitch', 'active': True, 'recommended': True, 'priority': 4},
                {'code': 'remita', 'active': True, 'recommended': True, 'priority': 5},
                # Others
                {'code': 'opay', 'active': True, 'recommended': False, 'priority': 6},
                {'code': 'palmPay', 'active': True, 'recommended': False, 'priority': 7},
                {'code': 'paga', 'active': True, 'recommended': False, 'priority': 8},
            ],
            'central_bank': 'Central Bank of Nigeria',
            'regulatory_body': 'CBN',
        },
        'ZA': {
            'name': 'South Africa',
            'currency': 'ZAR',
            'mobile_money_penetration': 35.0,
            'card_penetration': 65.0,
            'internet_penetration': 72.0,
            'dominant_methods': ['card', 'instant_eft', 'qr'],
            'providers': [
                # Local leaders
                {'code': 'payfast', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'yoco', 'active': True, 'recommended': True, 'priority': 2},
                {'code': 'peach', 'active': True, 'recommended': True, 'priority': 3},
                {'code': 'ozow', 'active': True, 'recommended': True, 'priority': 4},
                {'code': 'snapscan', 'active': True, 'recommended': True, 'priority': 5},
                # Bank APIs
                {'code': 'standard_bank_api', 'active': True, 'recommended': False, 'priority': 6},
                {'code': 'absa_api', 'active': True, 'recommended': False, 'priority': 7},
                {'code': 'fnb_api', 'active': True, 'recommended': False, 'priority': 8},
                # International
                {'code': 'flutterwave', 'active': True, 'recommended': False, 'priority': 9},
                {'code': 'paystack', 'active': True, 'recommended': False, 'priority': 10},
            ],
            'central_bank': 'South African Reserve Bank',
            'regulatory_body': 'SARB',
        },
        'GH': {
            'name': 'Ghana',
            'currency': 'GHS',
            'mobile_money_penetration': 70.0,
            'card_penetration': 20.0,
            'internet_penetration': 68.0,
            'dominant_methods': ['mobile_money', 'ussd', 'card'],
            'providers': [
                {'code': 'paystack', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'flutterwave', 'active': True, 'recommended': True, 'priority': 2},
                {'code': 'expresspay', 'active': True, 'recommended': True, 'priority': 3},
                {'code': 'zeepay', 'active': True, 'recommended': True, 'priority': 4},
                {'code': 'slydepay', 'active': True, 'recommended': False, 'priority': 5},
                {'code': 'hubtel', 'active': True, 'recommended': False, 'priority': 6},
            ],
            'central_bank': 'Bank of Ghana',
            'regulatory_body': 'BoG',
        },
        'EG': {
            'name': 'Egypt',
            'currency': 'EGP',
            'mobile_money_penetration': 15.0,
            'card_penetration': 25.0,
            'internet_penetration': 72.0,
            'dominant_methods': ['cash', 'card', 'mobile_wallet'],
            'providers': [
                {'code': 'fawry', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'paymob', 'active': True, 'recommended': True, 'priority': 2},
                {'code': 'valu', 'active': True, 'recommended': True, 'priority': 3},
                {'code': 'masary', 'active': True, 'recommended': False, 'priority': 4},
            ],
            'central_bank': 'Central Bank of Egypt',
            'regulatory_body': 'CBE',
        },
        'TZ': {
            'name': 'Tanzania',
            'currency': 'TZS',
            'mobile_money_penetration': 60.0,
            'card_penetration': 10.0,
            'internet_penetration': 45.0,
            'dominant_methods': ['mobile_money', 'ussd'],
            'providers': [
                {'code': 'mpesa', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'airtel_money', 'active': True, 'recommended': False, 'priority': 2},
                {'code': 'tigo_pesa', 'active': True, 'recommended': False, 'priority': 3},
                {'code': 'nmb_api', 'active': True, 'recommended': False, 'priority': 4},
                {'code': 'crdb_api', 'active': True, 'recommended': False, 'priority': 5},
            ],
            'central_bank': 'Bank of Tanzania',
            'regulatory_body': 'BoT',
        },
        'UG': {
            'name': 'Uganda',
            'currency': 'UGX',
            'mobile_money_penetration': 65.0,
            'card_penetration': 12.0,
            'internet_penetration': 35.0,
            'dominant_methods': ['mobile_money', 'ussd'],
            'providers': [
                {'code': 'mpesa', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'airtel_money', 'active': True, 'recommended': False, 'priority': 2},
                {'code': 'centenary_bank', 'active': True, 'recommended': False, 'priority': 3},
                {'code': 'stanbic_api', 'active': True, 'recommended': False, 'priority': 4},
            ],
            'central_bank': 'Bank of Uganda',
            'regulatory_body': 'BoU',
        },
        'ET': {
            'name': 'Ethiopia',
            'currency': 'ETB',
            'mobile_money_penetration': 30.0,
            'card_penetration': 8.0,
            'internet_penetration': 29.0,
            'dominant_methods': ['mobile_money', 'bank_transfer'],
            'providers': [
                {'code': 'telebirr', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'hellocash', 'active': True, 'recommended': False, 'priority': 2},
                {'code': 'chapa', 'active': True, 'recommended': True, 'priority': 3},
            ],
            'central_bank': 'National Bank of Ethiopia',
            'regulatory_body': 'NBE',
        },
        'RW': {
            'name': 'Rwanda',
            'currency': 'RWF',
            'mobile_money_penetration': 55.0,
            'card_penetration': 15.0,
            'internet_penetration': 32.0,
            'dominant_methods': ['mobile_money', 'ussd'],
            'providers': [
                {'code': 'mpesa', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'airtel_money', 'active': True, 'recommended': False, 'priority': 2},
                {'code': 'bank_of_kigali', 'active': True, 'recommended': False, 'priority': 3},
            ],
            'central_bank': 'National Bank of Rwanda',
            'regulatory_body': 'NBR',
        },
        'ZM': {
            'name': 'Zambia',
            'currency': 'ZMW',
            'mobile_money_penetration': 50.0,
            'card_penetration': 12.0,
            'internet_penetration': 42.0,
            'dominant_methods': ['mobile_money', 'ussd'],
            'providers': [
                {'code': 'mpesa', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'airtel_money', 'active': True, 'recommended': False, 'priority': 2},
                {'code': 'ipay', 'active': True, 'recommended': True, 'priority': 3},
                {'code': 'zanaco_express', 'active': True, 'recommended': True, 'priority': 4},
                {'code': 'zoona', 'active': True, 'recommended': False, 'priority': 5},
            ],
            'central_bank': 'Bank of Zambia',
            'regulatory_body': 'BoZ',
        },
        'SN': {
            'name': 'Senegal',
            'currency': 'XOF',
            'mobile_money_penetration': 55.0,
            'card_penetration': 10.0,
            'internet_penetration': 52.0,
            'dominant_methods': ['mobile_money', 'ussd'],
            'providers': [
                {'code': 'wave', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'free_money', 'active': True, 'recommended': True, 'priority': 2},
                {'code': 'orange_money', 'active': True, 'recommended': False, 'priority': 3},
                {'code': 'flutterwave', 'active': True, 'recommended': False, 'priority': 4},
            ],
            'central_bank': 'Banque Centrale des États de l\'Afrique de l\'Ouest',
            'regulatory_body': 'BCEAO',
        },
        'CI': {
            'name': 'Côte d\'Ivoire',
            'currency': 'XOF',
            'mobile_money_penetration': 50.0,
            'card_penetration': 8.0,
            'internet_penetration': 40.0,
            'dominant_methods': ['mobile_money', 'ussd'],
            'providers': [
                {'code': 'orange_money', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'mtn_momo', 'active': True, 'recommended': True, 'priority': 2},
                {'code': 'wave', 'active': True, 'recommended': False, 'priority': 3},
            ],
            'central_bank': 'Banque Centrale des États de l\'Afrique de l\'Ouest',
            'regulatory_body': 'BCEAO',
        },
        'CM': {
            'name': 'Cameroon',
            'currency': 'XAF',
            'mobile_money_penetration': 40.0,
            'card_penetration': 8.0,
            'internet_penetration': 38.0,
            'dominant_methods': ['mobile_money', 'ussd'],
            'providers': [
                {'code': 'mtn_momo', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'orange_money', 'active': True, 'recommended': True, 'priority': 2},
                {'code': 'express_union', 'active': True, 'recommended': True, 'priority': 3},
            ],
            'central_bank': 'Banque des États de l\'Afrique Centrale',
            'regulatory_body': 'BEAC',
        },
        'MA': {
            'name': 'Morocco',
            'currency': 'MAD',
            'mobile_money_penetration': 20.0,
            'card_penetration': 30.0,
            'internet_penetration': 84.0,
            'dominant_methods': ['card', 'cash', 'mobile_wallet'],
            'providers': [
                {'code': 'cmi', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'payzone', 'active': True, 'recommended': False, 'priority': 2},
                {'code': 'hps', 'active': True, 'recommended': False, 'priority': 3},
                {'code': 'attijariwafa', 'active': True, 'recommended': False, 'priority': 4},
            ],
            'central_bank': 'Bank Al-Maghrib',
            'regulatory_body': 'BAM',
        },
        'DZ': {
            'name': 'Algeria',
            'currency': 'DZD',
            'mobile_money_penetration': 10.0,
            'card_penetration': 15.0,
            'internet_penetration': 70.0,
            'dominant_methods': ['cash', 'card'],
            'providers': [
                {'code': 'edahabia', 'active': True, 'recommended': True, 'priority': 1},
            ],
            'central_bank': 'Bank of Algeria',
            'regulatory_body': 'BoA',
        },
        'TN': {
            'name': 'Tunisia',
            'currency': 'TND',
            'mobile_money_penetration': 15.0,
            'card_penetration': 20.0,
            'internet_penetration': 81.0,
            'dominant_methods': ['card', 'mobile_wallet'],
            'providers': [
                {'code': 'flouci', 'active': True, 'recommended': True, 'priority': 1},
            ],
            'central_bank': 'Central Bank of Tunisia',
            'regulatory_body': 'BCT',
        },
        'MZ': {
            'name': 'Mozambique',
            'currency': 'MZN',
            'mobile_money_penetration': 40.0,
            'card_penetration': 10.0,
            'internet_penetration': 24.0,
            'dominant_methods': ['mobile_money', 'ussd'],
            'providers': [
                {'code': 'mpesa', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'emola', 'active': True, 'recommended': True, 'priority': 2},
                {'code': 'vodacom_mpesa', 'active': True, 'recommended': False, 'priority': 3},
            ],
            'central_bank': 'Bank of Mozambique',
            'regulatory_body': 'BoM',
        },
        'BW': {
            'name': 'Botswana',
            'currency': 'BWP',
            'mobile_money_penetration': 30.0,
            'card_penetration': 35.0,
            'internet_penetration': 63.0,
            'dominant_methods': ['card', 'mobile_money'],
            'providers': [
                {'code': 'selcom', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'orange_money', 'active': True, 'recommended': False, 'priority': 2},
            ],
            'central_bank': 'Bank of Botswana',
            'regulatory_body': 'BoB',
        },
        'NA': {
            'name': 'Namibia',
            'currency': 'NAD',
            'mobile_money_penetration': 25.0,
            'card_penetration': 30.0,
            'internet_penetration': 47.0,
            'dominant_methods': ['card', 'mobile_money'],
            'providers': [
                {'code': 'mpesa', 'active': True, 'recommended': True, 'priority': 1},
            ],
            'central_bank': 'Bank of Namibia',
            'regulatory_body': 'BoN',
        },
        'AO': {
            'name': 'Angola',
            'currency': 'AOA',
            'mobile_money_penetration': 25.0,
            'card_penetration': 15.0,
            'internet_penetration': 35.0,
            'dominant_methods': ['mobile_money', 'cash'],
            'providers': [
                {'code': 'multicaixa', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'africell', 'active': True, 'recommended': False, 'priority': 2},
            ],
            'central_bank': 'National Bank of Angola',
            'regulatory_body': 'BNA',
        },
        'MW': {
            'name': 'Malawi',
            'currency': 'MWK',
            'mobile_money_penetration': 35.0,
            'card_penetration': 8.0,
            'internet_penetration': 14.0,
            'dominant_methods': ['mobile_money', 'ussd'],
            'providers': [
                {'code': 'tnm_mpamba', 'active': True, 'recommended': True, 'priority': 1},
                {'code': 'airtel_money', 'active': True, 'recommended': False, 'priority': 2},
            ],
            'central_bank': 'Reserve Bank of Malawi',
            'regulatory_body': 'RBM',
        },
    }

    # Provider metadata
    PROVIDER_METADATA = {
        'flutterwave': {'name': 'Flutterwave', 'category': 'aggregator', 'headquarters': 'NG'},
        'paystack': {'name': 'Paystack', 'category': 'aggregator', 'headquarters': 'NG'},
        'mpesa': {'name': 'Safaricom M-Pesa', 'category': 'mobile_money', 'headquarters': 'KE'},
        'paynow': {'name': 'Paynow', 'category': 'local_gateway', 'headquarters': 'ZW'},
        'pesapal': {'name': 'Pesapal', 'category': 'aggregator', 'headquarters': 'KE'},
        'dpo': {'name': 'DPO Group', 'category': 'aggregator', 'headquarters': 'MU'},
        'mtn_momo': {'name': 'MTN Mobile Money', 'category': 'mobile_money', 'headquarters': 'ZA'},
        'airtel_money': {'name': 'Airtel Money', 'category': 'mobile_money', 'headquarters': 'IN'},
        'orange_money': {'name': 'Orange Money', 'category': 'mobile_money', 'headquarters': 'FR'},
        'ecash': {'name': 'EcoCash', 'category': 'mobile_money', 'headquarters': 'ZW'},
        'onemoney': {'name': 'OneMoney', 'category': 'mobile_money', 'headquarters': 'ZW'},
        'telecash': {'name': 'Telecash', 'category': 'mobile_money', 'headquarters': 'ZW'},
        'payfast': {'name': 'PayFast', 'category': 'local_gateway', 'headquarters': 'ZA'},
        'yoco': {'name': 'Yoco', 'category': 'local_gateway', 'headquarters': 'ZA'},
        'peach': {'name': 'Peach Payments', 'category': 'local_gateway', 'headquarters': 'ZA'},
        'ozow': {'name': 'Ozow', 'category': 'local_gateway', 'headquarters': 'ZA'},
        'snapscan': {'name': 'SnapScan', 'category': 'pos_qr', 'headquarters': 'ZA'},
        'monnify': {'name': 'Monnify', 'category': 'local_gateway', 'headquarters': 'NG'},
        'interswitch': {'name': 'Interswitch', 'category': 'local_gateway', 'headquarters': 'NG'},
        'remita': {'name': 'Remita', 'category': 'local_gateway', 'headquarters': 'NG'},
        'opay': {'name': 'Opay', 'category': 'local_gateway', 'headquarters': 'NG'},
        'palmPay': {'name': 'PalmPay', 'category': 'local_gateway', 'headquarters': 'NG'},
        'paga': {'name': 'Paga', 'category': 'local_gateway', 'headquarters': 'NG'},
        'expresspay': {'name': 'ExpressPay', 'category': 'local_gateway', 'headquarters': 'GH'},
        'zeepay': {'name': 'Zeepay', 'category': 'local_gateway', 'headquarters': 'GH'},
        'slydepay': {'name': 'Slydepay', 'category': 'local_gateway', 'headquarters': 'GH'},
        'hubtel': {'name': 'Hubtel', 'category': 'local_gateway', 'headquarters': 'GH'},
        'fawry': {'name': 'Fawry', 'category': 'local_gateway', 'headquarters': 'EG'},
        'paymob': {'name': 'Paymob', 'category': 'local_gateway', 'headquarters': 'EG'},
        'valu': {'name': 'Valu', 'category': 'local_gateway', 'headquarters': 'EG'},
        'masary': {'name': 'Masary', 'category': 'local_gateway', 'headquarters': 'EG'},
        'chapa': {'name': 'Chapa', 'category': 'local_gateway', 'headquarters': 'ET'},
        'telebirr': {'name': 'Telebirr', 'category': 'mobile_money', 'headquarters': 'ET'},
        'hellocash': {'name': 'HelloCash', 'category': 'mobile_money', 'headquarters': 'ET'},
        'wave': {'name': 'Wave', 'category': 'mobile_money', 'headquarters': 'SN'},
        'free_money': {'name': 'Free Money', 'category': 'mobile_money', 'headquarters': 'SN'},
        'cmi': {'name': 'CMI', 'category': 'local_gateway', 'headquarters': 'MA'},
        'payzone': {'name': 'PayZone', 'category': 'local_gateway', 'headquarters': 'MA'},
        'hps': {'name': 'HPS', 'category': 'local_gateway', 'headquarters': 'MA'},
        'attijariwafa': {'name': 'Attijariwafa Bank', 'category': 'bank_api', 'headquarters': 'MA'},
        'edahabia': {'name': 'EDAHABIA', 'category': 'local_gateway', 'headquarters': 'DZ'},
        'flouci': {'name': 'Flouci', 'category': 'local_gateway', 'headquarters': 'TN'},
        'emola': {'name': 'e-Mola', 'category': 'mobile_money', 'headquarters': 'MZ'},
        'vodacom_mpesa': {'name': 'Vodacom M-Pesa', 'category': 'mobile_money', 'headquarters': 'ZA'},
        'selcom': {'name': 'Selcom', 'category': 'local_gateway', 'headquarters': 'BW'},
        'multicaixa': {'name': 'Multicaixa', 'category': 'local_gateway', 'headquarters': 'AO'},
        'tnm_mpamba': {'name': 'TNM Mpamba', 'category': 'mobile_money', 'headquarters': 'MW'},
        'tigo_pesa': {'name': 'Tigo Pesa', 'category': 'mobile_money', 'headquarters': 'TZ'},
        'nmb_api': {'name': 'NMB Bank API', 'category': 'bank_api', 'headquarters': 'TZ'},
        'crdb_api': {'name': 'CRDB Bank API', 'category': 'bank_api', 'headquarters': 'TZ'},
        'centenary_bank': {'name': 'Centenary Bank', 'category': 'bank_api', 'headquarters': 'UG'},
        'stanbic_api': {'name': 'Stanbic Bank API', 'category': 'bank_api', 'headquarters': 'ZA'},
        'bank_of_kigali': {'name': 'Bank of Kigali', 'category': 'bank_api', 'headquarters': 'RW'},
        'ipay': {'name': 'iPay', 'category': 'local_gateway', 'headquarters': 'ZM'},
        'zanaco_express': {'name': 'Zanaco Express', 'category': 'local_gateway', 'headquarters': 'ZM'},
        'zoona': {'name': 'Zoona', 'category': 'mobile_money', 'headquarters': 'ZM'},
        'standard_bank_api': {'name': 'Standard Bank API', 'category': 'bank_api', 'headquarters': 'ZA'},
        'absa_api': {'name': 'Absa/FirstRand API', 'category': 'bank_api', 'headquarters': 'ZA'},
        'fnb_api': {'name': 'FNB API', 'category': 'bank_api', 'headquarters': 'ZA'},
        'paypal': {'name': 'PayPal', 'category': 'international', 'headquarters': 'US'},
    }

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write('Starting country-provider seeding...')
        
        # Step 1: Create/Update Countries
        self.stdout.write('Step 1: Creating/Updating countries...')
        countries_created = 0
        countries_updated = 0
        
        for code, data in self.AFRICAN_COUNTRIES.items():
            country, created = Country.objects.update_or_create(
                code=code,
                defaults={
                    'name': data['name'],
                    'is_active': True,
                }
            )
            if created:
                countries_created += 1
                self.stdout.write(f'  ✓ Created country: {country.name} ({code})')
            else:
                countries_updated += 1
        
        self.stdout.write(f'  Countries: {countries_created} created, {countries_updated} updated')
        
        # Step 2: Create/Update Payment Provider Models
        self.stdout.write('\nStep 2: Creating/Updating payment providers...')
        providers_created = 0
        
        for code, metadata in self.PROVIDER_METADATA.items():
            provider, created = PaymentProviderModel.objects.update_or_create(
                code=code,
                defaults={
                    'name': metadata['name'],
                    'category': metadata['category'],
                    'headquarters_country': metadata['headquarters'],
                    'is_active': True,
                }
            )
            if created:
                providers_created += 1
                self.stdout.write(f'  ✓ Created provider: {provider.name} ({code})')
        
        self.stdout.write(f'  Providers: {providers_created} created/updated')
        
        # Step 3: Create ProviderCountryConfig
        self.stdout.write('\nStep 3: Linking providers to countries...')
        configs_created = 0
        configs_updated = 0
        
        for country_code, country_data in self.AFRICAN_COUNTRIES.items():
            country = Country.objects.get(code=country_code)
            
            for provider_data in country_data['providers']:
                provider_code = provider_data['code']
                
                try:
                    provider = PaymentProviderModel.objects.get(code=provider_code)
                except PaymentProviderModel.DoesNotExist:
                    self.stdout.write(f'  ⚠ Provider {provider_code} not found, skipping...')
                    continue
                
                # Determine supported currencies based on country
                supported_currencies = [country_data['currency']]
                if country_data['currency'] != 'USD':
                    supported_currencies.append('USD')
                
                # Determine supported methods
                supported_methods = country_data['dominant_methods']
                
                config, created = ProviderCountryConfig.objects.update_or_create(
                    provider=provider,
                    country=country_code,
                    defaults={
                        'is_active': provider_data['active'],
                        'is_sandbox': True,  # Default to sandbox
                        'supported_currencies': supported_currencies,
                        'supported_methods': supported_methods,
                        'fee_percentage': 2.5,  # Default 2.5%
                        'fixed_fee': 0.00,
                    }
                )
                
                if created:
                    configs_created += 1
                else:
                    configs_updated += 1
                
                if provider_data['recommended']:
                    provider.is_recommended = True
                    provider.priority = provider_data['priority']
                    provider.save()
        
        self.stdout.write(f'  Configs: {configs_created} created, {configs_updated} updated')
        
        # Step 4: Create CountryPaymentLandscape
        self.stdout.write('\nStep 4: Creating country payment landscapes...')
        landscapes_created = 0
        landscapes_updated = 0
        
        for country_code, country_data in self.AFRICAN_COUNTRIES.items():
            # Get recommended providers for this country
            recommended_providers = [
                p['code'] for p in country_data['providers'] if p['recommended']
            ]
            fallback_providers = [
                p['code'] for p in country_data['providers'] if not p['active']
            ]
            
            # Get dominant mobile money providers
            dominant_mobile_money = [
                p['code'] for p in country_data['providers']
                if p['code'] in ['mpesa', 'mtn_momo', 'airtel_money', 'orange_money', 
                                'ecash', 'wave', 'telebirr', 'emola']
            ][:3]
            
            landscape, created = CountryPaymentLandscape.objects.update_or_create(
                country_code=country_code,
                defaults={
                    'country_name': country_data['name'],
                    'dominant_methods': country_data['dominant_methods'],
                    'mobile_money_penetration': country_data['mobile_money_penetration'],
                    'card_penetration': country_data['card_penetration'],
                    'internet_penetration': country_data['internet_penetration'],
                    'dominant_mobile_money': dominant_mobile_money,
                    'local_currency': self._get_currency_code(country_data['currency']),
                    'accepts_usd': 'USD' in country_data['currency'] or country_data['currency'] != 'USD',
                    'central_bank': country_data['central_bank'],
                    'regulatory_body': country_data['regulatory_body'],
                    'recommended_providers': recommended_providers,
                    'fallback_providers': fallback_providers,
                }
            )
            
            if created:
                landscapes_created += 1
                self.stdout.write(f'  ✓ Created landscape: {country_data["name"]}')
            else:
                landscapes_updated += 1
        
        self.stdout.write(f'  Landscapes: {landscapes_created} created, {landscapes_updated} updated')
        
        self.stdout.write(self.style.SUCCESS('\n✓ Country-provider seeding completed successfully!'))
        self.stdout.write(f'\nSummary:')
        self.stdout.write(f'  - Countries: {countries_created + countries_updated}')
        self.stdout.write(f'  - Providers: {providers_created}')
        self.stdout.write(f'  - Provider-Country Configs: {configs_created + configs_updated}')
        self.stdout.write(f'  - Payment Landscapes: {landscapes_created + landscapes_updated}')
    
    def _get_currency_code(self, currency: str) -> str:
        """Map currency code to Currency enum"""
        currency_map = {
            'USD': 'usd',
            'ZAR': 'zar',
            'NGN': 'ngn',
            'KES': 'kes',
            'GHS': 'ghs',
            'EGP': 'egp',
            'TZS': 'tzs',
            'UGX': 'ugx',
            'ETB': 'etb',
            'RWF': 'rwf',
            'ZMW': 'zmw',
            'XOF': 'xof',
            'XAF': 'xaf',
            'MAD': 'mad',
            'DZD': 'dzd',
            'TND': 'tnd',
            'MZN': 'mzn',
            'BWP': 'bwp',
            'NAD': 'nad',
            'AOA': 'aoa',
            'MWK': 'mwk',
            'ZWL': 'zwl',
        }
        return currency_map.get(currency, 'usd')
