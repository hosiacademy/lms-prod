# apps/payments/adapters/paystack.py
import requests
import hashlib
import hmac
import json
from typing import Dict, Any, List
from django.conf import settings
from django.utils import timezone
from .base import BasePaymentAdapter, PaymentError, SignatureVerificationError
from ..models import PaymentProvider, PaymentMethod, Currency, CountryCode


class PaystackAdapter(BasePaymentAdapter):
    """
    Paystack payment adapter
    Coverage: Nigeria, Ghana, Kenya, South Africa
    Documentation: https://paystack.com/docs/api/
    """

    PROVIDER_NAME = "Paystack"
    PROVIDER_CODE = PaymentProvider.PAYSTACK

    # API URLs
    PRODUCTION_URL = "https://api.paystack.co"
    SANDBOX_URL = "https://api.paystack.co"  # Paystack uses same URL for sandbox

    # Supported countries and their currencies
    COUNTRY_CONFIGS = {
        'NG': {
            'currency': Currency.NGN,
            'methods': ['card', 'bank_transfer', 'ussd', 'qr', 'mobile_money'],
            'min_amount': 100,  # 1 NGN (in kobo)
        },
        'GH': {
            'currency': Currency.GHS,
            'methods': ['card', 'mobile_money', 'bank_transfer'],
            'min_amount': 100,  # 1 GHS (in pesewas)
        },
        'KE': {
            'currency': Currency.KES,
            'methods': ['card', 'mobile_money', 'bank_transfer'],
            'min_amount': 100,  # 1 KES (in cents)
        },
        'ZA': {
            'currency': Currency.ZAR,
            'methods': ['card', 'bank_transfer', 'eft'],
            'min_amount': 100,  # 1 ZAR (in cents)
        },
    }

    def __init__(self, provider_config=None):
        super().__init__(provider_config)
        self.base_url = self.SANDBOX_URL if self._is_sandbox() else self.PRODUCTION_URL
        self.headers = self._get_headers()

    def _is_sandbox(self) -> bool:
        """Check if sandbox mode"""
        if self.config and hasattr(self.config, 'metadata'):
            return self.config.metadata.get('sandbox', True)
        return getattr(settings, 'PAYSTACK_SANDBOX', True)

    def _get_headers(self) -> Dict[str, str]:
        """Get API headers"""
        secret_key = self._get_secret_key()
        return {
            'Authorization': f'Bearer {secret_key}',
            'Content-Type': 'application/json',
        }

    def _get_secret_key(self) -> str:
        """Get secret key from config or settings"""
        if self.config and self.config.secret_key:
            return self.config.secret_key
        return getattr(settings, 'PAYSTACK_SECRET_KEY', '')

    def _get_public_key(self) -> str:
        """Get public key from config or settings"""
        if self.config and self.config.api_key:
            return self.config.api_key
        return getattr(settings, 'PAYSTACK_PUBLIC_KEY', '')

    def get_supported_countries(self) -> List[str]:
        """Get list of supported country codes"""
        return list(self.COUNTRY_CONFIGS.keys())

    def get_supported_currencies(self) -> List[str]:
        """Get list of supported currency codes"""
        return [config['currency'] for config in self.COUNTRY_CONFIGS.values()]

    def get_supported_methods(self) -> List[str]:
        """Get list of supported payment methods"""
        methods = set()
        for config in self.COUNTRY_CONFIGS.values():
            methods.update(config['methods'])
        return list(methods)

    def initiate_payment(self, transaction, callback_url: str, **kwargs) -> Dict[str, Any]:
        """
        Initiate Paystack payment
        Documentation: https://paystack.com/docs/api/#transaction-initialize
        """
        country_config = self.COUNTRY_CONFIGS.get(transaction.country, {})

        # Convert amount to smallest currency unit (kobo, pesewas, cents)
        amount_in_minor = int(float(transaction.amount) * 100)

        payload = {
            'reference': transaction.provider_reference,
            'amount': amount_in_minor,
            'email': transaction.user.email,
            'currency': transaction.currency,
            'callback_url': callback_url,
            'metadata': {
                'user_id': str(transaction.user.id),
                'transaction_id': str(transaction.id),
                'country': transaction.country,
                'custom_fields': [
                    {
                        'display_name': 'Transaction ID',
                        'variable_name': 'transaction_id',
                        'value': str(transaction.id)
                    }
                ]
            },
            'channels': self._get_channels(transaction.country, kwargs.get('payment_method')),
        }

        # Add phone for mobile money
        if kwargs.get('phone_number'):
            payload['metadata']['phone_number'] = kwargs['phone_number']

        # Add bearer (who pays fees)
        payload['bearer'] = kwargs.get('bearer', 'account')  # account = merchant pays

        try:
            response = requests.post(
                f"{self.base_url}/transaction/initialize",
                headers=self.headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

            if data['status']:
                self.logger.info(f"Paystack payment initiated: {transaction.provider_reference}")
                return {
                    'checkout_url': data['data']['authorization_url'],
                    'access_code': data['data']['access_code'],
                    'provider_reference': data['data']['reference'],
                    'requires_redirect': True,
                    'requires_stk_push': False,
                    'provider_data': data,
                }
            else:
                error_msg = data.get('message', 'Unknown error')
                self.logger.error(f"Paystack initialization failed: {error_msg}")
                raise PaymentError(f"Paystack error: {error_msg}")

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Paystack API error: {str(e)}")
            raise PaymentError(f"Paystack connection error: {str(e)}")

    def _get_channels(self, country: str, payment_method: str = None) -> List[str]:
        """Get payment channels based on country and method"""
        country_config = self.COUNTRY_CONFIGS.get(country, {})
        methods = country_config.get('methods', ['card'])

        # Map our payment methods to Paystack channels
        method_mapping = {
            'card': 'card',
            'bank_transfer': 'bank_transfer',
            'ussd': 'ussd',
            'mobile_money': 'mobile_money',
            'qr': 'qr',
            'eft': 'eft',
        }

        if payment_method:
            channel = method_mapping.get(payment_method)
            return [channel] if channel in methods else methods
        else:
            return methods

    def verify_payment(self, reference: str) -> Dict[str, Any]:
        """
        Verify payment with Paystack
        Documentation: https://paystack.com/docs/api/#transaction-verify
        """
        try:
            response = requests.get(
                f"{self.base_url}/transaction/verify/{reference}",
                headers=self.headers,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

            if data['status'] and data['data']:
                payment_data = data['data']

                # Map Paystack status to our status
                status_map = {
                    'success': 'successful',
                    'failed': 'failed',
                    'abandoned': 'cancelled',
                    'pending': 'pending',
                }

                status = status_map.get(payment_data.get('status', ''), 'pending')

                return {
                    'status': status,
                    'amount': float(payment_data.get('amount', 0)) / 100,  # Convert from kobo
                    'currency': payment_data.get('currency', ''),
                    'reference': payment_data.get('reference', ''),
                    'confirmed_at': payment_data.get('paid_at'),
                    'provider_data': data,
                }
            else:
                raise PaymentError(f"Verification failed: {data.get('message')}")

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Paystack verification error: {str(e)}")
            raise PaymentError(f"Verification failed: {str(e)}")

    def refund_payment(self, transaction, amount: float = None, reason: str = "") -> Dict[str, Any]:
        """
        Process refund with Paystack
        Documentation: https://paystack.com/docs/api/#refund-create
        """
        # Convert amount to kobo/pesewas/cents
        refund_amount = int((amount or float(transaction.amount)) * 100)

        payload = {
            'transaction': transaction.provider_reference,
            'amount': refund_amount,
            'merchant_note': reason or 'Refund processed',
        }

        try:
            response = requests.post(
                f"{self.base_url}/refund",
                headers=self.headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

            if data['status']:
                self.logger.info(f"Paystack refund initiated: {transaction.provider_reference}")
                return {
                    'status': 'success',
                    'refund_id': data['data']['id'],
                    'message': data.get('message', 'Refund initiated successfully'),
                    'provider_data': data,
                }
            else:
                raise PaymentError(f"Refund failed: {data.get('message')}")

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Paystack refund error: {str(e)}")
            raise PaymentError(f"Refund failed: {str(e)}")

    def verify_webhook_signature(self, payload: bytes, headers: Dict[str, str]) -> bool:
        """
        Verify Paystack webhook signature
        Documentation: https://paystack.com/docs/payments/webhooks/#validating-events
        """
        try:
            # Get signature from headers
            signature = headers.get('HTTP_X_PAYSTACK_SIGNATURE') or headers.get('X-Paystack-Signature')

            if not signature:
                self.logger.warning("No Paystack signature found in headers")
                return False

            # Get webhook secret
            webhook_secret = getattr(settings, 'PAYSTACK_WEBHOOK_SECRET', '')

            if not webhook_secret:
                self.logger.warning("No Paystack webhook secret configured")
                return True  # Skip verification if no secret configured (dev mode)

            # Compute expected signature
            expected_signature = hmac.new(
                webhook_secret.encode('utf-8'),
                payload,
                hashlib.sha512
            ).hexdigest()

            # Compare signatures
            is_valid = hmac.compare_digest(signature, expected_signature)

            if not is_valid:
                self.logger.warning("Paystack webhook signature mismatch")

            return is_valid

        except Exception as e:
            self.logger.error(f"Webhook signature verification error: {str(e)}")
            return False

    def parse_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse Paystack webhook payload
        Documentation: https://paystack.com/docs/payments/webhooks/#supported-events
        """
        event = payload.get('event', '')
        data = payload.get('data', {})

        # Map Paystack events to standard events
        event_mapping = {
            'charge.success': 'payment.success',
            'charge.failed': 'payment.failed',
            'transfer.success': 'payout.success',
            'transfer.failed': 'payout.failed',
            'refund.processed': 'refund.processed',
        }

        # Map Paystack status to our status
        status_mapping = {
            'success': 'successful',
            'failed': 'failed',
            'abandoned': 'cancelled',
            'pending': 'pending',
        }

        return {
            'event': event_mapping.get(event, event),
            'reference': data.get('reference', ''),
            'status': status_mapping.get(data.get('status', ''), 'pending'),
            'amount': float(data.get('amount', 0)) / 100,  # Convert from kobo
            'currency': data.get('currency', ''),
            'method': self._map_channel_to_method(data.get('channel', '')),
            'timestamp': data.get('paid_at') or data.get('created_at') or timezone.now().isoformat(),
            'provider_data': payload,
        }

    def _map_channel_to_method(self, channel: str) -> str:
        """Map Paystack channel to payment method"""
        channel_mapping = {
            'card': 'card',
            'bank_transfer': 'bank_transfer',
            'ussd': 'ussd',
            'mobile_money': 'mobile_money',
            'qr': 'qr_code',
            'eft': 'eft',
        }
        return channel_mapping.get(channel, 'card')

    def get_provider_name(self) -> str:
        return self.PROVIDER_NAME

    def get_provider_code(self) -> str:
        return self.PROVIDER_CODE
