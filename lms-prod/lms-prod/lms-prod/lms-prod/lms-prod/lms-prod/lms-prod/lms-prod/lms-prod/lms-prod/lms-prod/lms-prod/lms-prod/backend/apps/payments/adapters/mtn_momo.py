# apps/payments/adapters/mtn_momo.py
import requests
import uuid
import json
import base64
from typing import Dict, Any, List
from django.conf import settings
from django.utils import timezone
from .base import BasePaymentAdapter, PaymentError
from ..models import PaymentProvider, PaymentMethod, Currency


class MTNMoMoAdapter(BasePaymentAdapter):
    """
    MTN Mobile Money payment adapter
    Coverage: Ghana, Uganda, Rwanda, Zambia, Cameroon, Benin, Ivory Coast, Guinea
    Documentation: https://momodeveloper.mtn.com/
    """

    PROVIDER_NAME = "MTN Mobile Money"
    PROVIDER_CODE = PaymentProvider.MTN_MOMO

    # API URLs
    PRODUCTION_URL = "https://proxy.momoapi.mtn.com"
    SANDBOX_URL = "https://sandbox.momodeveloper.mtn.com"

    # Country configurations
    COUNTRY_CONFIGS = {
        'GH': {'currency': Currency.GHS, 'country_code': 'GH'},  # Ghana
        'UG': {'currency': Currency.UGX, 'country_code': 'UG'},  # Uganda
        'RW': {'currency': Currency.RWF, 'country_code': 'RW'},  # Rwanda
        'ZM': {'currency': Currency.ZMW, 'country_code': 'ZM'},  # Zambia
        'CM': {'currency': Currency.XAF, 'country_code': 'CM'},  # Cameroon
        'BJ': {'currency': Currency.XOF, 'country_code': 'BJ'},  # Benin
        'CI': {'currency': Currency.XOF, 'country_code': 'CI'},  # Ivory Coast
        'GN': {'currency': Currency.GNF, 'country_code': 'GN'},  # Guinea
    }

    def __init__(self, provider_config=None):
        super().__init__(provider_config)
        self.base_url = self.SANDBOX_URL if self._is_sandbox() else self.PRODUCTION_URL
        self.access_token = None
        self.api_user = None
        self.api_key = None

    def _is_sandbox(self) -> bool:
        """Check if sandbox mode"""
        if self.config and hasattr(self.config, 'metadata'):
            return self.config.metadata.get('sandbox', True)
        return getattr(settings, 'MTN_MOMO_TARGET_ENVIRONMENT', 'sandbox') == 'sandbox'

    def _get_subscription_key(self) -> str:
        """Get MTN MoMo subscription key"""
        if self.config and self.config.api_key:
            return self.config.api_key
        return getattr(settings, 'MTN_MOMO_SUBSCRIPTION_KEY', '')

    def _get_api_user(self) -> str:
        """Get API user ID"""
        if self.config and self.config.metadata:
            return self.config.metadata.get('api_user', '')
        return getattr(settings, 'MTN_MOMO_API_USER', '')

    def _get_api_key(self) -> str:
        """Get API key"""
        if self.config and self.config.secret_key:
            return self.config.secret_key
        return getattr(settings, 'MTN_MOMO_API_KEY', '')

    def _get_access_token(self) -> str:
        """
        Get OAuth access token
        Documentation: https://momodeveloper.mtn.com/docs/services/collection/operations/token-POST
        """
        if self.access_token:
            return self.access_token

        api_user = self._get_api_user()
        api_key = self._get_api_key()
        subscription_key = self._get_subscription_key()

        # Create Basic Auth token
        credentials = f"{api_user}:{api_key}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()

        headers = {
            'Authorization': f'Basic {encoded_credentials}',
            'Ocp-Apim-Subscription-Key': subscription_key,
        }

        try:
            response = requests.post(
                f"{self.base_url}/collection/token/",
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

            self.access_token = data['access_token']
            return self.access_token

        except requests.exceptions.RequestException as e:
            self.logger.error(f"MTN MoMo token error: {str(e)}")
            raise PaymentError(f"Failed to get MTN MoMo access token: {str(e)}")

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
        """MTN MoMo only supports mobile money"""
        return ['mobile_money']

    def initiate_payment(self, transaction, callback_url: str, **kwargs) -> Dict[str, Any]:
        """
        Initiate MTN Mobile Money payment (Request to Pay)
        Documentation: https://momodeveloper.mtn.com/docs/services/collection/operations/request-to-pay-POST
        """
        phone_number = kwargs.get('phone_number')

        if not phone_number:
            raise PaymentError("Phone number is required for MTN Mobile Money")

        # Format phone number (remove + and spaces)
        phone_number = phone_number.replace('+', '').replace(' ', '').replace('-', '')

        # Get access token
        access_token = self._get_access_token()

        # Generate unique reference ID
        reference_id = str(uuid.uuid4())

        # Get country config
        country_config = self.COUNTRY_CONFIGS.get(transaction.country, {})

        payload = {
            'amount': str(int(float(transaction.amount))),  # MTN uses integer amounts
            'currency': transaction.currency,
            'externalId': transaction.provider_reference,
            'payer': {
                'partyIdType': 'MSISDN',
                'partyId': phone_number,
            },
            'payerMessage': transaction.description[:50],
            'payeeNote': f"Payment for order {transaction.metadata.get('order_tracking', '')}",
        }

        headers = {
            'Authorization': f'Bearer {access_token}',
            'X-Reference-Id': reference_id,
            'X-Target-Environment': 'sandbox' if self._is_sandbox() else 'production',
            'Ocp-Apim-Subscription-Key': self._get_subscription_key(),
            'Content-Type': 'application/json',
        }

        try:
            response = requests.post(
                f"{self.base_url}/collection/v1_0/requesttopay",
                headers=headers,
                json=payload,
                timeout=30
            )

            # MTN MoMo returns 202 Accepted for successful initiation
            if response.status_code == 202:
                self.logger.info(f"MTN MoMo payment initiated: {reference_id}")

                # Store reference ID in transaction metadata
                transaction.metadata['mtn_reference_id'] = reference_id
                transaction.save()

                return {
                    'reference_id': reference_id,
                    'provider_reference': reference_id,
                    'requires_redirect': False,
                    'requires_stk_push': True,  # Customer receives USSD prompt
                    'instructions': f"A payment prompt has been sent to {phone_number}. Please approve on your phone.",
                    'provider_data': {
                        'reference_id': reference_id,
                        'status': 'PENDING',
                    },
                }
            else:
                error_msg = response.json() if response.text else response.reason
                self.logger.error(f"MTN MoMo error: {error_msg}")
                raise PaymentError(f"MTN MoMo payment failed: {error_msg}")

        except requests.exceptions.RequestException as e:
            self.logger.error(f"MTN MoMo connection error: {str(e)}")
            raise PaymentError(f"MTN MoMo connection error: {str(e)}")

    def verify_payment(self, reference: str) -> Dict[str, Any]:
        """
        Verify payment status with MTN MoMo
        Documentation: https://momodeveloper.mtn.com/docs/services/collection/operations/request-to-pay-GET
        """
        try:
            access_token = self._get_access_token()

            headers = {
                'Authorization': f'Bearer {access_token}',
                'X-Target-Environment': 'sandbox' if self._is_sandbox() else 'production',
                'Ocp-Apim-Subscription-Key': self._get_subscription_key(),
            }

            response = requests.get(
                f"{self.base_url}/collection/v1_0/requesttopay/{reference}",
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

            # Map MTN MoMo status
            status_mapping = {
                'SUCCESSFUL': 'successful',
                'FAILED': 'failed',
                'PENDING': 'pending',
                'REJECTED': 'failed',
            }

            status = status_mapping.get(data.get('status', ''), 'pending')

            return {
                'status': status,
                'amount': float(data.get('amount', 0)),
                'currency': data.get('currency', ''),
                'reference': reference,
                'confirmed_at': data.get('financialTransactionId') and timezone.now().isoformat(),
                'provider_data': data,
            }

        except requests.exceptions.RequestException as e:
            self.logger.error(f"MTN MoMo verification error: {str(e)}")
            raise PaymentError(f"Verification failed: {str(e)}")

    def refund_payment(self, transaction, amount: float = None, reason: str = "") -> Dict[str, Any]:
        """
        MTN MoMo refunds are manual - return instructions
        MTN MoMo Collection API doesn't support automated refunds
        """
        self.logger.warning("MTN MoMo refunds require manual processing")

        return {
            'status': 'requires_manual',
            'message': 'MTN MoMo refunds must be processed manually through the MTN MoMo merchant portal',
            'instructions': f"Contact MTN MoMo support to process refund for transaction {transaction.provider_reference}",
            'provider_data': {},
        }

    def verify_webhook_signature(self, payload: bytes, headers: Dict[str, str]) -> bool:
        """
        MTN MoMo doesn't use webhook signatures in Collection API
        Verification is done through API status checks
        """
        return True

    def parse_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse MTN MoMo callback (if using callbacks)
        Note: MTN MoMo primarily uses polling, not webhooks
        """
        # MTN MoMo typically uses polling instead of webhooks
        # If webhooks are configured, they follow this structure

        status_mapping = {
            'SUCCESSFUL': 'successful',
            'FAILED': 'failed',
            'PENDING': 'pending',
            'REJECTED': 'failed',
        }

        return {
            'event': 'payment.update',
            'reference': payload.get('referenceId', ''),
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
