"""
Custom Serializer Fields for Automatic Currency Conversion

These fields automatically convert USD prices to the user's local currency
based on their IP address (detected by CurrencyDetectionMiddleware).

Usage:
    from apps.payments.serializer_fields import LocalizedPriceField

    class ProgrammeSerializer(serializers.ModelSerializer):
        price = LocalizedPriceField(source='cost_usd')
        currency = CurrencyField()

        class Meta:
            model = Programme
            fields = ['id', 'title', 'price', 'currency']
"""

from rest_framework import serializers
from decimal import Decimal
import logging

from .services.currency_service import CurrencyConversionService

logger = logging.getLogger(__name__)


class LocalizedPriceField(serializers.Field):
    """
    Automatically converts USD price to user's local currency.

    Reads from request.user_currency (set by CurrencyDetectionMiddleware)
    and converts the price from USD to that currency.

    Input (database): Decimal in USD (e.g., Decimal('100.00'))
    Output (API): Decimal in local currency (e.g., Decimal('12950.00') for KES)
    """

    def __init__(self, base_currency='USD', **kwargs):
        self.base_currency = base_currency
        super().__init__(**kwargs)

    def to_representation(self, value):
        """
        Convert USD value to user's local currency.

        Args:
            value: Price in USD (Decimal or float)

        Returns:
            Price in user's local currency (Decimal)
        """
        if value is None:
            return None

        # Ensure value is Decimal
        if not isinstance(value, Decimal):
            value = Decimal(str(value))

        # Get user's currency from request context
        request = self.context.get('request')
        if not request:
            logger.warning("No request in context, returning USD price")
            return float(value)

        target_currency = getattr(request, 'user_currency', 'USD')

        # If already in target currency, return as-is
        if target_currency == self.base_currency:
            return float(value)

        try:
            # Convert to target currency
            converted = CurrencyConversionService.convert_amount(
                value,
                self.base_currency,
                target_currency
            )
            return float(converted)

        except Exception as e:
            logger.error(f"Price conversion failed: {str(e)}, returning USD")
            return float(value)

    def to_internal_value(self, data):
        """
        Convert incoming value to USD for storage.

        When creating/updating via API, convert from user's currency to USD.
        """
        if data is None:
            return None

        # Ensure data is Decimal
        if not isinstance(data, Decimal):
            try:
                data = Decimal(str(data))
            except:
                raise serializers.ValidationError("Invalid price format")

        # Get user's currency from request
        request = self.context.get('request')
        if not request:
            # No request, assume USD
            return data

        source_currency = getattr(request, 'user_currency', 'USD')

        # If already in USD, return as-is
        if source_currency == self.base_currency:
            return data

        try:
            # Convert from user's currency to USD
            converted = CurrencyConversionService.convert_amount(
                data,
                source_currency,
                self.base_currency
            )
            return converted

        except Exception as e:
            logger.error(f"Price conversion failed: {str(e)}")
            raise serializers.ValidationError(f"Failed to convert price: {str(e)}")


class CurrencyField(serializers.Field):
    """
    Returns the user's current currency code.

    Reads from request.user_currency (set by CurrencyDetectionMiddleware).

    Output: String currency code (e.g., 'KES', 'NGN', 'ZAR')
    """

    def to_representation(self, value):
        """Return user's currency from request context"""
        request = self.context.get('request')
        if not request:
            return 'USD'

        return getattr(request, 'user_currency', 'USD')

    def to_internal_value(self, data):
        """Currency is read-only, not stored"""
        return data


class FormattedPriceField(serializers.Field):
    """
    Returns a formatted price string with currency symbol.

    Output: String like "KES 12,950.00" or "NGN 77,500.00"
    """

    def __init__(self, price_field='cost_usd', **kwargs):
        self.price_field = price_field
        super().__init__(**kwargs)

    def to_representation(self, value):
        """Format price with currency"""
        request = self.context.get('request')
        if not request:
            return f"USD {float(value):.2f}" if value else None

        currency = getattr(request, 'user_currency', 'USD')

        # Get the actual price value
        if hasattr(value, self.price_field):
            price = getattr(value, self.price_field)
        else:
            price = value

        if price is None:
            return None

        # Ensure price is Decimal
        if not isinstance(price, Decimal):
            price = Decimal(str(price))

        # Convert if needed
        if currency != 'USD':
            try:
                price = CurrencyConversionService.convert_amount(
                    price,
                    'USD',
                    currency
                )
            except Exception as e:
                logger.error(f"Price formatting failed: {str(e)}")

        # Format with commas and currency
        return f"{currency} {price:,.2f}"


class LocalizedPriceSerializer(serializers.Serializer):
    """
    Complete price object with original and localized values.

    Output:
    {
        "original_price": 100.00,
        "original_currency": "USD",
        "localized_price": 12950.00,
        "localized_currency": "KES",
        "formatted_price": "KES 12,950.00",
        "exchange_rate": 129.50
    }
    """

    original_price = serializers.DecimalField(max_digits=10, decimal_places=2)
    original_currency = serializers.CharField(max_length=3, default='USD')
    localized_price = serializers.DecimalField(max_digits=10, decimal_places=2)
    localized_currency = serializers.CharField(max_length=3)
    formatted_price = serializers.CharField()
    exchange_rate = serializers.DecimalField(max_digits=10, decimal_places=4)

    @classmethod
    def from_usd_price(cls, usd_price, request):
        """
        Create localized price object from USD price.

        Args:
            usd_price: Price in USD (Decimal or float)
            request: Django request object with user_currency

        Returns:
            Dict with price information
        """
        if not isinstance(usd_price, Decimal):
            usd_price = Decimal(str(usd_price))

        currency = getattr(request, 'user_currency', 'USD')

        # Get localized pricing
        pricing = CurrencyConversionService.get_localized_price(
            usd_price,
            currency,
            include_original=True
        )

        return {
            'original_price': float(pricing['original_amount']),
            'original_currency': pricing['original_currency'],
            'localized_price': float(pricing['amount']),
            'localized_currency': pricing['currency'],
            'formatted_price': pricing['formatted'],
            'exchange_rate': float(pricing['exchange_rate']),
        }


class CountryField(serializers.Field):
    """
    Returns the user's detected country code.

    Output: String country code (e.g., 'KE', 'NG', 'ZA')
    """

    def to_representation(self, value):
        """Return user's country from request context"""
        request = self.context.get('request')
        if not request:
            return 'ZA'

        return getattr(request, 'user_country', 'ZA')


# Convenience function for adding localized pricing to any serializer
def add_localized_pricing(serializer_class, price_field='cost_usd'):
    """
    Decorator to add automatic price localization to a serializer.

    Usage:
        @add_localized_pricing(price_field='cost_usd')
        class ProgrammeSerializer(serializers.ModelSerializer):
            class Meta:
                model = Programme
                fields = ['id', 'title', 'cost_usd']

    This will automatically add:
    - price: LocalizedPriceField (converted price)
    - currency: CurrencyField (user's currency)
    - formatted_price: FormattedPriceField (formatted string)
    """
    original_init = serializer_class.__init__

    def new_init(self, *args, **kwargs):
        original_init(self, *args, **kwargs)

        # Add localized fields
        self.fields['price'] = LocalizedPriceField(source=price_field)
        self.fields['currency'] = CurrencyField()
        self.fields['formatted_price'] = FormattedPriceField(price_field=price_field)

    serializer_class.__init__ = new_init
    return serializer_class
