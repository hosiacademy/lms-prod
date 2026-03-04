# apps/payments/adapters/yoco.py
import requests
from typing import Dict, Any, List
from django.conf import settings
from .base import BasePaymentAdapter, PaymentError
from ..models import PaymentProvider, Currency

class YocoAdapter(BasePaymentAdapter):
    """
    Yoco payment adapter - South African card payments
    Documentation: https://developer.yoco.com/online/
    """
    
    PROVIDER_NAME = "Yoco"
    PROVIDER_CODE = PaymentProvider.YOCO
    
    PRODUCTION_URL = "https://online.yoco.com/v1"
    SANDBOX_URL = "https://online.yoco.com/v1" # Yoco uses keys to distinguish
    
    def __init__(self, provider_config=None):
        super().__init__(provider_config)
        self.base_url = self.PRODUCTION_URL
        self.secret_key = self._get_secret_key()
        self.headers = {
            'Authorization': f'Bearer {self.secret_key}',
            'Content-Type': 'application/json',
        }

    def _get_secret_key(self) -> str:
        if self.config and self.config.secret_key:
            return self.config.secret_key
        return getattr(settings, 'YOCO_SECRET_KEY', '')

    def get_supported_countries(self) -> List[str]:
        return ['ZA']

    def get_supported_currencies(self) -> List[str]:
        return [Currency.ZAR, Currency.USD]

    def get_supported_methods(self) -> List[str]:
        return ['card', 'qr', 'payment_link']

    def initiate_payment(self, transaction, callback_url: str, **kwargs) -> Dict[str, Any]:
        """
        Initiate Yoco checkout
        Docs: https://developer.yoco.com/online/checkout/integration
        """
        payload = {
            'amount': int(float(transaction.amount) * 100), # Yoco uses cents
            'currency': transaction.currency or 'ZAR',
            'cancelUrl': callback_url,
            'successUrl': callback_url,
            'metadata': {
                'transaction_id': str(transaction.id),
                'reference': transaction.provider_reference
            }
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/checkouts",
                headers=self.headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            
            return {
                'checkout_url': data['redirectUrl'],
                'provider_reference': data['id'],
                'requires_redirect': True,
                'status': 'pending',
                'provider_data': data
            }
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Yoco initiation error: {str(e)}")
            raise PaymentError(f"Yoco payment failed: {str(e)}")

    def verify_payment(self, reference: str) -> Dict[str, Any]:
        """Verify Yoco payment status"""
        try:
            response = requests.get(
                f"{self.base_url}/checkouts/{reference}",
                headers=self.headers,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            
            status_map = {
                'successful': 'successful',
                'failed': 'failed',
                'cancelled': 'cancelled',
                'pending': 'pending'
            }
            
            return {
                'status': status_map.get(data.get('status'), 'pending'),
                'amount': float(data.get('amount', 0)) / 100,
                'currency': data.get('currency'),
                'reference': data.get('id'),
                'provider_data': data
            }
        except requests.exceptions.RequestException as e:
            raise PaymentError(f"Yoco verification failed: {str(e)}")