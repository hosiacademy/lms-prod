"""
Currency Detection Middleware

Automatically detects user's country and currency from IP address
and attaches it to the request object for use in serializers.

This enables automatic price conversion throughout the application.
"""

import logging
from django.utils.deprecation import MiddlewareMixin

from apps.payments.services.geolocation_service import GeolocationService

logger = logging.getLogger(__name__)


class CurrencyDetectionMiddleware(MiddlewareMixin):
    """
    Middleware that detects user's currency from IP address.

    Attaches the following to request object:
    - request.user_country: ISO country code (e.g., 'KE', 'NG', 'ZA')
    - request.user_currency: ISO currency code (e.g., 'KES', 'NGN', 'ZAR')
    - request.user_location: Full location dict (country, city, currency, etc.)

    This allows serializers to automatically convert prices to local currency.
    """

    def process_request(self, request):
        """
        Detect currency before view processing.
        """
        try:
            # 1. Check for explicit currency override in request
            # This allows frontend to force a specific currency if needed
            explicit_currency = self._get_explicit_currency(request)
            if explicit_currency:
                request.user_currency = explicit_currency
                request.user_country = self._currency_to_country(explicit_currency)
                request.user_location = {
                    'country_code': request.user_country,
                    'currency': explicit_currency,
                    'detection_method': 'explicit'
                }
                logger.debug(f"Using explicit currency: {explicit_currency}")
                return

            # 2. Check authenticated user's profile
            if request.user and request.user.is_authenticated:
                if hasattr(request.user, 'country') and request.user.country:
                    country = request.user.country if isinstance(request.user.country, str) else request.user.country.code
                    currency = GeolocationService.get_currency_from_country(country)

                    request.user_country = country.upper()
                    request.user_currency = currency
                    request.user_location = {
                        'country_code': country,
                        'currency': currency,
                        'detection_method': 'user_profile'
                    }
                    logger.debug(f"Using user profile currency: {currency} (country: {country})")
                    return

            # 3. Geolocate from IP address (automatic)
            location = GeolocationService.get_location_from_request(request)

            request.user_country = location['country_code']
            request.user_currency = location['currency']
            request.user_location = {
                **location,
                'detection_method': 'ip_geolocation'
            }

            logger.debug(
                f"Detected currency from IP: {location['currency']} "
                f"(country: {location['country_code']})"
            )

        except Exception as e:
            # Fallback to default if detection fails
            logger.warning(f"Currency detection failed: {str(e)}, using default")
            request.user_country = 'ZA'  # Default to South Africa
            request.user_currency = 'ZAR'
            request.user_location = {
                'country_code': 'ZA',
                'currency': 'ZAR',
                'detection_method': 'default_fallback'
            }

    def _get_explicit_currency(self, request):
        """
        Check for explicit currency override in request.

        Checks (in order):
        1. Query parameter: ?currency=KES
        2. Header: X-Currency: KES
        3. POST/PUT data: {"currency": "KES"}
        """
        # Check query params
        currency = request.GET.get('currency')
        if currency:
            return currency.upper()

        # Check headers
        currency = request.META.get('HTTP_X_CURRENCY')
        if currency:
            return currency.upper()

        # Check POST data (for DRF requests)
        if hasattr(request, 'data'):
            currency = request.data.get('currency')
            if currency:
                return currency.upper()

        return None

    def _currency_to_country(self, currency):
        """
        Map currency code to primary country.
        Best effort - used only when explicit currency is provided.
        """
        currency_map = {
            'KES': 'KE',
            'NGN': 'NG',
            'ZAR': 'ZA',
            'GHS': 'GH',
            'TZS': 'TZ',
            'UGX': 'UG',
            'ZMW': 'ZM',
            'ZWL': 'ZW',
            'EGP': 'EG',
            'MAD': 'MA',
            'XOF': 'SN',  # West African CFA
            'XAF': 'CM',  # Central African CFA
            'RWF': 'RW',
            'ETB': 'ET',
            'USD': 'US',
            'EUR': 'FR',
            'GBP': 'GB',
        }
        return currency_map.get(currency, 'ZA')


class CurrencyContextMiddleware(MiddlewareMixin):
    """
    Alternative: Store currency in thread-local context.
    Use this if you need currency access outside of request context.
    """

    _thread_locals = {}

    def process_request(self, request):
        """Store currency in thread-local"""
        import threading
        thread_id = threading.get_ident()

        self._thread_locals[thread_id] = {
            'country': getattr(request, 'user_country', 'ZA'),
            'currency': getattr(request, 'user_currency', 'ZAR'),
            'location': getattr(request, 'user_location', {}),
        }

    def process_response(self, request, response):
        """Clean up thread-local"""
        import threading
        thread_id = threading.get_ident()

        if thread_id in self._thread_locals:
            del self._thread_locals[thread_id]

        return response

    @classmethod
    def get_current_currency(cls):
        """Get currency for current thread"""
        import threading
        thread_id = threading.get_ident()
        context = cls._thread_locals.get(thread_id, {})
        return context.get('currency', 'ZAR')

    @classmethod
    def get_current_country(cls):
        """Get country for current thread"""
        import threading
        thread_id = threading.get_ident()
        context = cls._thread_locals.get(thread_id, {})
        return context.get('country', 'ZA')
