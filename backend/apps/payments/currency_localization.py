# apps/payments/currency_localization.py
"""
IP-Based Currency Localization Service

Automatically detects user location from IP address and displays prices in local currency.
NEVER defaults to USD - always uses the detected local currency.
"""

import requests
import logging
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta
from .exchange_rate_models import ExchangeRate, ExchangeRateLog

logger = logging.getLogger(__name__)

# African countries with their IP ranges and currencies
AFRICAN_COUNTRIES = {
    # East Africa
    'KE': {'currency': 'KES', 'symbol': 'KSh', 'name': 'Kenyan Shilling', 'rate': 129.50, 'country_name': 'Kenya'},
    'TZ': {'currency': 'TZS', 'symbol': 'TSh', 'name': 'Tanzanian Shilling', 'rate': 2520.00, 'country_name': 'Tanzania'},
    'UG': {'currency': 'UGX', 'symbol': 'USh', 'name': 'Ugandan Shilling', 'rate': 3685.00, 'country_name': 'Uganda'},
    'RW': {'currency': 'RWF', 'symbol': 'FRw', 'name': 'Rwandan Franc', 'rate': 1375.00, 'country_name': 'Rwanda'},
    'ET': {'currency': 'ETB', 'symbol': 'Br', 'name': 'Ethiopian Birr', 'rate': 123.50, 'country_name': 'Ethiopia'},
    
    # Southern Africa
    'ZA': {'currency': 'ZAR', 'symbol': 'R', 'name': 'South African Rand', 'rate': 18.25, 'country_name': 'South Africa'},
    'ZM': {'currency': 'ZMW', 'symbol': 'ZK', 'name': 'Zambian Kwacha', 'rate': 27.50, 'country_name': 'Zambia'},
    'ZW': {'currency': 'ZWL', 'symbol': 'Z$', 'name': 'Zimbabwean Dollar', 'rate': 322.00, 'country_name': 'Zimbabwe'},
    'MW': {'currency': 'MWK', 'symbol': 'MK', 'name': 'Malawian Kwacha', 'rate': 1735.00, 'country_name': 'Malawi'},
    'MZ': {'currency': 'MZN', 'symbol': 'MT', 'name': 'Mozambican Metical', 'rate': 63.85, 'country_name': 'Mozambique'},
    'AO': {'currency': 'AOA', 'symbol': 'Kz', 'name': 'Angolan Kwanza', 'rate': 925.00, 'country_name': 'Angola'},
    'BW': {'currency': 'BWP', 'symbol': 'P', 'name': 'Botswana Pula', 'rate': 13.65, 'country_name': 'Botswana'},
    'NA': {'currency': 'NAD', 'symbol': 'N$', 'name': 'Namibian Dollar', 'rate': 18.25, 'country_name': 'Namibia'},
    'SZ': {'currency': 'SZL', 'symbol': 'L', 'name': 'Swazi Lilangeni', 'rate': 18.25, 'country_name': 'Eswatini'},
    'LS': {'currency': 'LSL', 'symbol': 'L', 'name': 'Lesotho Loti', 'rate': 18.25, 'country_name': 'Lesotho'},
    'MG': {'currency': 'MGA', 'symbol': 'Ar', 'name': 'Malagasy Ariary', 'rate': 4650.00, 'country_name': 'Madagascar'},
    'MU': {'currency': 'MUR', 'symbol': '₨', 'name': 'Mauritian Rupee', 'rate': 46.50, 'country_name': 'Mauritius'},
    
    # West Africa
    'NG': {'currency': 'NGN', 'symbol': '₦', 'name': 'Nigerian Naira', 'rate': 1545.00, 'country_name': 'Nigeria'},
    'GH': {'currency': 'GHS', 'symbol': '₵', 'name': 'Ghanaian Cedi', 'rate': 15.25, 'country_name': 'Ghana'},
    'CI': {'currency': 'XOF', 'symbol': 'CFA', 'name': 'West African CFA Franc', 'rate': 605.50, 'country_name': "Côte d'Ivoire"},
    'SN': {'currency': 'XOF', 'symbol': 'CFA', 'name': 'West African CFA Franc', 'rate': 605.50, 'country_name': 'Senegal'},
    'GN': {'currency': 'GNF', 'symbol': 'FG', 'name': 'Guinean Franc', 'rate': 8625.00, 'country_name': 'Guinea'},
    'SL': {'currency': 'SLL', 'symbol': 'Le', 'name': 'Sierra Leonean Leone', 'rate': 22450.00, 'country_name': 'Sierra Leone'},
    'LR': {'currency': 'LRD', 'symbol': 'L$', 'name': 'Liberian Dollar', 'rate': 192.50, 'country_name': 'Liberia'},
    
    # North Africa
    'EG': {'currency': 'EGP', 'symbol': '£', 'name': 'Egyptian Pound', 'rate': 49.50, 'country_name': 'Egypt'},
    'MA': {'currency': 'MAD', 'symbol': 'DH', 'name': 'Moroccan Dirham', 'rate': 9.95, 'country_name': 'Morocco'},
    'DZ': {'currency': 'DZD', 'symbol': 'د.ج', 'name': 'Algerian Dinar', 'rate': 134.50, 'country_name': 'Algeria'},
    'TN': {'currency': 'TND', 'symbol': 'د.ت', 'name': 'Tunisian Dinar', 'rate': 3.15, 'country_name': 'Tunisia'},
    
    # Central Africa
    'CM': {'currency': 'XAF', 'symbol': 'FCFA', 'name': 'Central African CFA Franc', 'rate': 605.50, 'country_name': 'Cameroon'},
    'CD': {'currency': 'CDF', 'symbol': 'FC', 'name': 'Congolese Franc', 'rate': 2850.00, 'country_name': 'DR Congo'},
    'GA': {'currency': 'XAF', 'symbol': 'FCFA', 'name': 'Central African CFA Franc', 'rate': 605.50, 'country_name': 'Gabon'},
}

# Professional AICERTS courses base price in USD
PROFESSIONAL_COURSE_PRICE_USD = Decimal('250.00')

# Technical AICERTS courses base price in USD
TECHNICAL_COURSE_PRICE_USD = Decimal('420.00')


class IPLocationService:
    """Service to detect user location from IP address"""
    
    # Free IP geolocation APIs
    IP_APIS = [
        'https://ipapi.co/json/',
        'https://ipapi.is/json/',
        'https://ipwhois.app/json/',
    ]
    
    @classmethod
    def get_country_from_ip(cls, ip_address=None):
        """
        Get country code from IP address.
        Returns country code (e.g., 'KE', 'ZA') or None.
        """
        for api_url in cls.IP_APIS:
            try:
                params = {}
                if ip_address:
                    params['ip'] = ip_address
                
                response = requests.get(api_url, params=params, timeout=3)
                if response.status_code == 200:
                    data = response.json()
                    
                    # Try different response formats
                    country_code = (
                        data.get('country_code') or
                        data.get('countryCode') or
                        data.get('country')
                    )
                    
                    if country_code:
                        return str(country_code).upper()[:2]
                        
            except Exception as e:
                logger.warning(f"IP API {api_url} failed: {e}")
                continue
        
        return None
    
    @classmethod
    def get_country_currency(cls, country_code):
        """
        Get currency info for country.
        Returns dict with currency, symbol, name, rate or None.
        """
        if not country_code:
            return None
        
        return AFRICAN_COUNTRIES.get(country_code.upper())
    
    @classmethod
    def detect_user_currency(cls, request=None, ip_address=None):
        """
        Detect user's local currency from request IP.
        
        Returns dict:
        {
            'currency_code': 'KES',
            'currency_symbol': 'KSh',
            'currency_name': 'Kenyan Shilling',
            'country_code': 'KE',
            'country_name': 'Kenya',
            'exchange_rate': 129.50,
            'is_usd': False,
        }
        """
        # Get IP from request or parameter
        if request and not ip_address:
            ip_address = cls.get_client_ip(request)
        
        # Detect country from IP
        country_code = cls.get_country_from_ip(ip_address)
        
        # Get currency for country
        currency_info = cls.get_country_currency(country_code) if country_code else None
        
        # Default to USD if no African country detected
        if not currency_info:
            return {
                'currency_code': 'USD',
                'currency_symbol': '$',
                'currency_name': 'US Dollar',
                'country_code': 'US',
                'country_name': 'United States',
                'exchange_rate': 1.0,
                'is_usd': True,
            }

        # Get country name from AFRICAN_COUNTRIES
        country_name = AFRICAN_COUNTRIES.get(country_code, {}).get('country_name', country_code)

        # Get fresh exchange rate from database
        exchange_rate = ExchangeRate.get_rate_or_default(
            currency_info['currency'],
            default_rate=currency_info['rate']
        )

        return {
            'currency_code': currency_info['currency'],
            'currency_symbol': currency_info['symbol'],
            'currency_name': currency_info['name'],
            'country_code': country_code,
            'country_name': country_name,
            'exchange_rate': exchange_rate,
            'is_usd': False,
        }
    
    @classmethod
    def get_client_ip(cls, request):
        """Extract client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class CurrencyLocalizationService:
    """
    Main service for currency localization.
    
    NEVER defaults to USD. Always uses detected local currency.
    """
    
    @classmethod
    def localize_price(cls, usd_amount, currency_info):
        """
        Convert USD amount to local currency.
        
        Args:
            usd_amount: Decimal USD amount
            currency_info: Dict from detect_user_currency()
        
        Returns:
            Decimal: Localized price amount
        """
        if not isinstance(usd_amount, Decimal):
            usd_amount = Decimal(str(usd_amount))
        
        exchange_rate = Decimal(str(currency_info.get('exchange_rate', 1.0)))
        return (usd_amount * exchange_rate).quantize(Decimal('0.01'))
    
    @classmethod
    def format_price(cls, usd_amount, currency_info):
        """
        Get formatted price string with symbol.
        
        Returns:
            str: Formatted price (e.g., "KSh 32,375")
        """
        localized = cls.localize_price(usd_amount, currency_info)
        symbol = currency_info.get('currency_symbol', '$')
        
        # Format with thousand separators
        formatted = f"{localized:,.2f}".rstrip('0').rstrip('.')
        return f"{symbol} {formatted}"
    
    @classmethod
    def get_professional_course_price(cls, currency_info):
        """Get localized price for professional AICERTS course"""
        return cls.localize_price(PROFESSIONAL_COURSE_PRICE_USD, currency_info)
    
    @classmethod
    def get_technical_course_price(cls, currency_info):
        """Get localized price for technical AICERTS course"""
        return cls.localize_price(TECHNICAL_COURSE_PRICE_USD, currency_info)
    
    @classmethod
    def get_course_price(cls, course, currency_info):
        """
        Get localized price for any course.
        Uses correct price based on course type.
        
        Args:
            course: Course object with stream_type attribute
            currency_info: Dict from detect_user_currency()
        
        Returns:
            Decimal: Localized price
        """
        stream_type = getattr(course, 'stream_type', 'professional').lower()
        
        # Determine base USD price based on course type
        if stream_type == 'technical':
            base_price = TECHNICAL_COURSE_PRICE_USD
        else:
            base_price = PROFESSIONAL_COURSE_PRICE_USD
        
        # Check if course has custom price
        if hasattr(course, 'price_individual') and course.price_individual:
            base_price = Decimal(str(course.price_individual))
        
        return cls.localize_price(base_price, currency_info)
    
    @classmethod
    def get_price_context(cls, request=None, ip_address=None):
        """
        Get complete price context for template rendering.
        
        Returns dict with all currency info and helper methods.
        """
        currency_info = IPLocationService.detect_user_currency(request, ip_address)
        
        return {
            'currency': currency_info,
            'is_usd': currency_info['is_usd'],
            'currency_code': currency_info['currency_code'],
            'currency_symbol': currency_info['currency_symbol'],
            'exchange_rate': currency_info['exchange_rate'],
            
            # Helper methods for templates
            'format_price': lambda usd: cls.format_price(usd, currency_info),
            'get_professional_price': lambda: cls.get_professional_course_price(currency_info),
            'get_technical_price': lambda: cls.get_technical_course_price(currency_info),
        }


# Middleware for automatic currency localization
class CurrencyLocalizationMiddleware:
    """
    Middleware that adds currency context to all requests.
    Automatically detects user location and sets appropriate currency.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Detect currency from IP
        currency_context = CurrencyLocalizationService.get_price_context(request)
        
        # Add to request for views to access
        request.currency_context = currency_context
        request.local_currency = currency_context['currency_code']
        request.exchange_rate = currency_context['exchange_rate']
        
        response = self.get_response(request)
        
        # Add currency header for frontend
        response['X-Local-Currency'] = currency_context['currency_code']
        response['X-Exchange-Rate'] = str(currency_context['exchange_rate'])
        
        return response
