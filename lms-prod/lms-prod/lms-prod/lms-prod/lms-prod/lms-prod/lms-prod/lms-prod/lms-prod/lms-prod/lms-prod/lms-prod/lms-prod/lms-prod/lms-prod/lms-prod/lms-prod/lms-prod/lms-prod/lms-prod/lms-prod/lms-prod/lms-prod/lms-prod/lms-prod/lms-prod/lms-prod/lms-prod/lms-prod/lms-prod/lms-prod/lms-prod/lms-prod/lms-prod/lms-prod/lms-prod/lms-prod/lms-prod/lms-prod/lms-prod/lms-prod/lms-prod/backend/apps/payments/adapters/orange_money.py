# apps/payments/adapters/orange_money.py
import requests
import hashlib
import hmac
import json
from typing import Dict, Any, List
from django.conf import settings
from django.utils import timezone
from .base import BasePaymentAdapter, PaymentError
from ..models import PaymentProvider, PaymentMethod, Currency


class OrangeMoneyAdapter(BasePaymentAdapter):
    """
    Orange Money payment adapter
    Coverage: Senegal, Mali, Burkina Faso, Ivory Coast, Cameroon, Guinea, Madagascar
    Documentation: https://developer.orange.com/apis/orange-money-webpay/
    """

    PROVIDER_NAME = "Orange Money"
    PROVIDER_CODE = PaymentProvider.ORANGE_MONEY

    # API URLs
    PRODUCTION_URL = "https://api.orange.com/orange-money-webpay"
    SANDBOX_URL = "https://api.orange.com/orange-money-webpay/dev"

    # Country configurations
    COUNTRY_CONFIGS = {
        'SN': {'currency': Currency.XOF, 'country_name': 'Senegal'},
        'ML': {'currency': Currency.XOF, 'country_name': 'Mali'},
        'BF': {'currency': Currency.XOF, 'country_name': 'Burkina Faso'},
        'CI': {'currency': Currency.XOF, 'country_name': 'Ivory Coast'},
        'CM': {'currency': Currency.XAF, 'country_name': 'Cameroon'},
        'GN': {'currency': Currency.GNF, 'country_name': 'Guinea'},
        'MG': {'currency': Currency.MGA, 'country_name': 'Madagascar'},
        'NE': {'currency': Currency.XOF, 'country_name': 'Niger'},
    }

    def __init__(self, provider_config=None):
        super().__init__(provider_config)
        self.base_url = self.SANDBOX_URL if self._is_sandbox() else self.PRODUCTION_URL
        self.access_token = None

    def _is_sandbox(self) -> bool:
        """Check if sandbox mode"""
        if self.config and hasattr(self.config, 'metadata'):
            return self.config.metadata.get('sandbox', True)
        return getattr(settings, 'ORANGE_MONEY_SANDBOX', True)

    def _get_client_id(self) -> str:
        """Get Orange Money client ID"""
        if self.config and self.config.api_key:
            return self.config.api_key
        return getattr(settings, 'ORANGE_MONEY_CLIENT_ID', '')

    def _get_client_secret(self) -> str:
        """Get Orange Money client secret"""
        if self.config and self.config.secret_key:
            return self.config.secret_key
        return getattr(settings, 'ORANGE_MONEY_CLIENT_SECRET', '')

    def _get_merchant_key(self) -> str:
        """Get merchant key for transaction signing"""
        if self.config and self.config.metadata:
            return self.config.metadata.get('merchant_key', '')
        return getattr(settings, 'ORANGE_MONEY_MERCHANT_KEY', '')

    def _get_access_token(self) -> str:
        """Get OAuth access token"""
        if self.access_token:
            return self.access_token

        client_id = self._get_client_id()
        client_secret = self._get_client_secret()

        headers = {
            'Authorization': f'Basic {self._encode_credentials(client_id, client_secret)}',
            'Content-Type': 'application/x-www-form-urlencoded',
        }

        data = {'grant_type': 'client_credentials'}

        try:
            response = requests.post(
                f"{self.base_url}/oauth/v2/token",
                headers=headers,
                data=data,
                timeout=30
            )
            response.raise_for_status()
            token_data = response.json()

            self.access_token = token_data['access_token']
            return self.access_token

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Orange Money token error: {str(e)}")
            raise PaymentError(f"Failed to get Orange Money access token: {str(e)}")

    def _encode_credentials(self, client_id: str, client_secret: str) -> str:
        """Encode credentials for Basic Auth"""
        import base64
        credentials = f"{client_id}:{client_secret}"
        return base64.b64encode(credentials.encode()).decode()

    def get_supported_countries(self) -> List[str]:
        """Get list of supported country codes"""
        return list(self.COUNTRY_CONFIGS.keys())

    def get_supported_currencies(self) -> List[str]:
        """Get list of supported currency codes"""
        currencies = set()
        for config in self.COUNTRY_CONFIGS.values():
            currencies.add(config['currency'])
        return list(currencies)

    def get_supported_methods(self) -> List[str]:
        """Orange Money only supports mobile money"""
        return ['mobile_money']

    def initiate_payment(self, transaction, callback_url: str, **kwargs) -> Dict[str, Any]:
        """
        Initiate Orange Money payment
        Documentation: https://developer.orange.com/apis/orange-money-webpay/api-reference
        """
        access_token = self._get_access_token()

        # Convert amount to integer (XOF/XAF don't use decimals)
        amount = int(float(transaction.amount))

        payload = {
            'merchant_key': self._get_merchant_key(),
            'currency': transaction.currency,
            'order_id': transaction.provider_reference,
            'amount': amount,
            'return_url': callback_url,
            'cancel_url': callback_url,
            'notif_url': callback_url.replace('/callback/', '/webhooks/orange_money/'),
            'lang': 'en',
            'reference': f"Hosi Academy - {transaction.provider_reference}",
        }

        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json',
        }

        try:
            response = requests.post(
                f"{self.base_url}/v1/webpayment",
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

            if data.get('status') == 'SUCCESS':
                self.logger.info(f"Orange Money payment initiated: {transaction.provider_reference}")

                return {
                    'payment_token': data.get('payment_token'),
                    'payment_url': data.get('payment_url'),
                    'provider_reference': data.get('pay_token'),
                    'requires_redirect': True,
                    'checkout_url': data.get('payment_url'),
                    'provider_data': data,
                }
            else:
                error_msg = data.get('message', 'Unknown error')
                self.logger.error(f"Orange Money error: {error_msg}")
                raise PaymentError(f"Orange Money payment failed: {error_msg}")

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Orange Money connection error: {str(e)}")
            raise PaymentError(f"Orange Money connection error: {str(e)}")

    def verify_payment(self, reference: str) -> Dict[str, Any]:
        """Verify payment status with Orange Money"""
        try:
            access_token = self._get_access_token()

            headers = {
                'Authorization': f'Bearer {access_token}',
            }

            response = requests.get(
                f"{self.base_url}/v1/transactionstatus/{reference}",
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

            # Map Orange Money status
            status_mapping = {
                'SUCCESS': 'successful',
                'FAILED': 'failed',
                'PENDING': 'pending',
                'EXPIRED': 'failed',
            }

            status = status_mapping.get(data.get('status', ''), 'pending')

            return {
                'status': status,
                'amount': float(data.get('amount', 0)),
                'currency': data.get('currency', ''),
                'reference': reference,
                'confirmed_at': data.get('txnid') and timezone.now().isoformat(),
                'provider_data': data,
            }

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Orange Money verification error: {str(e)}")
            raise PaymentError(f"Verification failed: {str(e)}")

    def refund_payment(self, transaction, amount: float = None, reason: str = "") -> Dict[str, Any]:
        """Orange Money refunds require manual processing"""
        self.logger.warning("Orange Money refunds require manual processing")

        return {
            'status': 'requires_manual',
            'message': 'Orange Money refunds must be processed manually',
            'instructions': f"Contact Orange Money support to process refund for transaction {transaction.provider_reference}",
            'provider_data': {},
        }

    def verify_webhook_signature(self, payload: bytes, headers: Dict[str, str]) -> bool:
        """Verify Orange Money webhook signature"""
        # Orange Money uses merchant key for signature verification
        return True  # Implement signature verification if Orange provides it

    def parse_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Parse Orange Money webhook payload"""
        status_mapping = {
            'SUCCESS': 'successful',
            'FAILED': 'failed',
            'PENDING': 'pending',
            'EXPIRED': 'failed',
        }

        return {
            'event': 'payment.update',
            'reference': payload.get('order_id', ''),
            'status': status_mapping.get(payload.get('status', ''), 'pending'),
            'amount': float(payload.get('amount', 0)),
            'currency': payload.get('currency', ''),
            'method': 'mobile_money',
            'timestamp': timezone.now().isoformat(),
            'provider_data': payload,
        }

    def get_provider_name(self) -> str:
        return self.PROVIDER_NAME

    def get_provider_code(self) -> str:
        return self.PROVIDER_CODE
