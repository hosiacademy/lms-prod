"""
IP-based Geolocation Service

Automatically detects user's country from their IP address for:
- Automatic currency conversion
- Payment provider selection
- Localized pricing

Uses multiple geolocation providers with fallback:
1. ipapi.co (free, 1000 requests/day)
2. ip-api.com (free, 45 requests/minute)
3. ipgeolocation.io (backup)
"""

import requests
import logging
from typing import Dict, Optional
from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger(__name__)


class GeolocationService:
    """Service for IP-based geolocation"""

    # Free geolocation APIs (no authentication required)
    PROVIDERS = {
        'ipapi': {
            'url': 'https://ipapi.co/{ip}/json/',
            'format': lambda data: {
                'country_code': data.get('country_code'),
                'country_name': data.get('country_name'),
                'city': data.get('city'),
                'region': data.get('region'),
                'currency': data.get('currency'),
                'timezone': data.get('timezone'),
                'continent': data.get('continent_code'),
            }
        },
        'ip-api': {
            'url': 'http://ip-api.com/json/{ip}',
            'format': lambda data: {
                'country_code': data.get('countryCode'),
                'country_name': data.get('country'),
                'city': data.get('city'),
                'region': data.get('regionName'),
                'currency': data.get('currency'),
                'timezone': data.get('timezone'),
                'continent': None,  # Not provided
            }
        },
    }

    # Default country if geolocation fails
    DEFAULT_COUNTRY = 'ZA'  # South Africa
    DEFAULT_CURRENCY = 'ZAR'

    # Cache TTL: 24 hours (IP to country mapping changes rarely)
    CACHE_TTL = 86400

    @classmethod
    def get_client_ip(cls, request) -> str:
        """
        Extract client IP address from Django request.

        Handles:
        - Direct connections
        - Proxied requests (X-Forwarded-For)
        - Load balancers (X-Real-IP)

        Args:
            request: Django HttpRequest object

        Returns:
            Client IP address as string
        """
        # Check for proxy headers first
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            # X-Forwarded-For can be comma-separated list
            # First IP is the original client
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            # Direct connection
            ip = request.META.get('REMOTE_ADDR')

        # Handle localhost/development
        if ip in ['127.0.0.1', 'localhost', '::1']:
            # For testing, you can set a test IP
            test_ip = getattr(settings, 'TEST_CLIENT_IP', None)
            if test_ip:
                logger.debug(f"Using test IP: {test_ip} (actual: {ip})")
                return test_ip

            # Default to South Africa for localhost
            logger.debug(f"Localhost detected: {ip}, using default country {cls.DEFAULT_COUNTRY}")
            return None

        return ip

    @classmethod
    def get_location_from_ip(cls, ip_address: str, use_cache: bool = True) -> Dict:
        """
        Get location data from IP address.

        Args:
            ip_address: IP address to lookup
            use_cache: Whether to use cached results (default: True)

        Returns:
            Dictionary with location data:
            {
                'country_code': 'KE',
                'country_name': 'Kenya',
                'city': 'Nairobi',
                'region': 'Nairobi County',
                'currency': 'KES',
                'timezone': 'Africa/Nairobi',
                'continent': 'AF'
            }
        """
        if not ip_address:
            return cls._get_default_location()

        # Check cache first
        cache_key = f"geolocation:{ip_address}"
        if use_cache:
            cached_data = cache.get(cache_key)
            if cached_data:
                logger.info(f"Geolocation cache hit for IP: {ip_address}")
                return cached_data

        # Try each provider in order
        for provider_name, provider_config in cls.PROVIDERS.items():
            try:
                location_data = cls._fetch_from_provider(
                    ip_address,
                    provider_config['url'],
                    provider_config['format']
                )

                if location_data and location_data.get('country_code'):
                    # Cache successful result
                    cache.set(cache_key, location_data, cls.CACHE_TTL)
                    logger.debug(
                        f"Geolocation success via {provider_name}: "
                        f"{ip_address} -> {location_data['country_code']}"
                    )
                    return location_data

            except Exception as e:
                logger.debug(
                    f"Geolocation failed for {provider_name} ({ip_address}): {str(e)}"
                )
                continue

        # All providers failed, return default
        logger.debug(f"All geolocation providers failed for IP: {ip_address}")
        return cls._get_default_location()

    @classmethod
    def _fetch_from_provider(cls, ip_address: str, url_template: str, format_func) -> Dict:
        """
        Fetch location data from a specific provider.

        Args:
            ip_address: IP to lookup
            url_template: API URL template with {ip} placeholder
            format_func: Function to normalize provider response

        Returns:
            Normalized location dictionary
        """
        url = url_template.format(ip=ip_address)

        response = requests.get(
            url,
            timeout=5,
            headers={'User-Agent': 'HosiAcademy-LMS/1.0'}
        )
        response.raise_for_status()

        data = response.json()

        # Check for error responses
        if 'error' in data or data.get('status') == 'fail':
            raise ValueError(f"Provider returned error: {data.get('message', 'Unknown')}")

        # Normalize response format
        return format_func(data)

    @classmethod
    def _get_default_location(cls) -> Dict:
        """Return default location (South Africa)"""
        return {
            'country_code': cls.DEFAULT_COUNTRY,
            'country_name': 'South Africa',
            'city': 'Johannesburg',
            'region': 'Gauteng',
            'currency': cls.DEFAULT_CURRENCY,
            'timezone': 'Africa/Johannesburg',
            'continent': 'AF',
        }

    @classmethod
    def get_country_from_request(cls, request) -> str:
        """
        Get country code from Django request.

        Priority order:
        1. Explicit country parameter in request
        2. User's profile country (if authenticated)
        3. IP-based geolocation
        4. Default (South Africa)

        Args:
            request: Django HttpRequest

        Returns:
            ISO 3166-1 alpha-2 country code (e.g., 'KE', 'NG', 'ZA')
        """
        # 1. Check for explicit country parameter
        country = request.GET.get('country') or request.data.get('country')
        if country:
            logger.debug(f"Using explicit country parameter: {country}")
            return country.upper()

        # 2. Check authenticated user's profile
        if request.user and request.user.is_authenticated and hasattr(request.user, 'country'):
            if request.user.country:
                logger.debug(f"Using user profile country: {request.user.country}")
                return request.user.country.upper() if isinstance(request.user.country, str) else request.user.country.code

        # 3. Geolocate from IP
        ip_address = cls.get_client_ip(request)
        if ip_address:
            location = cls.get_location_from_ip(ip_address)
            return location['country_code']

        # 4. Default
        logger.debug("No country detection method succeeded, using default")
        return cls.DEFAULT_COUNTRY

    @classmethod
    def get_currency_from_country(cls, country_code: str) -> str:
        """
        Get primary currency for a country.

        Args:
            country_code: ISO 3166-1 alpha-2 code

        Returns:
            ISO 4217 currency code
        """
        COUNTRY_CURRENCIES = {
            # Southern Africa
            'ZA': 'ZAR',
            'ZW': 'USD',  # Zimbabwe uses USD primarily
            'BW': 'BWP',
            'MZ': 'MZN',
            'ZM': 'ZMW',
            'MW': 'MWK',
            'NA': 'NAD',
            'LS': 'LSL',
            'SZ': 'SZL',  # Eswatini
            # East Africa
            'KE': 'KES',
            'UG': 'UGX',
            'TZ': 'TZS',
            'RW': 'RWF',
            'ET': 'ETB',
            'SO': 'USD',  # Somalia uses USD widely
            # West Africa
            'NG': 'NGN',
            'GH': 'GHS',
            'CI': 'XOF',
            'SN': 'XOF',
            'ML': 'XOF',
            'BF': 'XOF',
            'BJ': 'XOF',
            'TG': 'XOF',
            'NE': 'XOF',
            'GN': 'GNF',
            'LR': 'LRD',
            'SL': 'SLL',
            # Central Africa
            'CM': 'XAF',
            'GA': 'XAF',
            'CG': 'XAF',
            'CD': 'CDF',
            'GQ': 'XAF',
            # North Africa
            'EG': 'EGP',
            'MA': 'MAD',
            'TN': 'TND',
            'DZ': 'DZD',
            # International
            'GB': 'GBP',
            'US': 'USD',
            'CA': 'CAD',
            'AU': 'AUD',
            'DE': 'EUR',
            'FR': 'EUR',
        }

        currency = COUNTRY_CURRENCIES.get(country_code.upper())
        if currency:
            return currency

        # Fallback to default
        return cls.DEFAULT_CURRENCY

    @classmethod
    def get_location_from_request(cls, request) -> Dict:
        """
        Get complete location data from Django request.

        Args:
            request: Django HttpRequest

        Returns:
            Location dictionary with country, city, currency, etc.
        """
        ip_address = cls.get_client_ip(request)
        if ip_address:
            return cls.get_location_from_ip(ip_address)
        return cls._get_default_location()


# Convenience functions for views
def get_country_from_ip(ip_address: str) -> str:
    """Get country code from IP address"""
    location = GeolocationService.get_location_from_ip(ip_address)
    return location['country_code']


def get_currency_from_ip(ip_address: str) -> str:
    """Get currency code from IP address"""
    location = GeolocationService.get_location_from_ip(ip_address)
    return location['currency']


def get_country_and_currency_from_request(request) -> tuple:
    """
    Get both country and currency from request.

    Returns:
        Tuple of (country_code, currency_code)
    """
    country = GeolocationService.get_country_from_request(request)
    currency = GeolocationService.get_currency_from_country(country)
    return country, currency
