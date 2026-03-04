# apps/payments/adapters/__init__.py
import logging
from .base import (
    BasePaymentAdapter,
    PaymentError,
    SignatureVerificationError,
    AdapterConfigurationError
)

# Import real implementations
from .flutterwave import FlutterwaveAdapter
from .paystack import PaystackAdapter
from .mpesa import MpesaAdapter
from .paynow import PaynowAdapter
from .pesepay import PesepayAdapter
from .orange_money import OrangeMoneyAdapter
from .mtn_momo import MTNMoMoAdapter
from .yoco import YocoAdapter
from .stripe_adapter import StripeAdapter

logger = logging.getLogger(__name__)

class PaymentProvider:
    FLUTTERWAVE = 'flutterwave'
    PAYSTACK = 'paystack'
    MPESA = 'mpesa'
    PAYNOW = 'paynow'
    PESEPAY = 'pesepay'
    ORANGE_MONEY = 'orange_money'
    MTN_MOMO = 'mtn_momo'
    YOCO = 'yoco'
    CHIPPER_CASH = 'chippercash'
    PAGA = 'paga'
    INTERSWITCH = 'interswitch'
    DPO_GROUP = 'dpo_group'
    STRIPE = 'stripe'
    PAYPAL = 'paypal'
    BANK_TRANSFER = 'bank_transfer'
    CASH = 'cash'

# Adapter registry using imported classes
ADAPTER_REGISTRY = {
    PaymentProvider.FLUTTERWAVE: FlutterwaveAdapter,
    PaymentProvider.PAYSTACK: PaystackAdapter,
    PaymentProvider.MPESA: MpesaAdapter,
    PaymentProvider.PAYNOW: PaynowAdapter,
    PaymentProvider.PESEPAY: PesepayAdapter,
    PaymentProvider.ORANGE_MONEY: OrangeMoneyAdapter,
    PaymentProvider.MTN_MOMO: MTNMoMoAdapter,
    PaymentProvider.YOCO: YocoAdapter,
    PaymentProvider.STRIPE: StripeAdapter,
}

def get_adapter(provider_code: str, config=None):
    """
    Factory function to get adapter instance
    """
    provider_code = str(provider_code).lower().strip()
    adapter_class = ADAPTER_REGISTRY.get(provider_code)
    
    if not adapter_class:
        # Special cases and fallbacks
        if provider_code in ['orange', 'orange_mobile_money']:
            adapter_class = OrangeMoneyAdapter
        elif provider_code in ['mtn', 'mtnmobilemoney']:
            adapter_class = MTNMoMoAdapter
        else:
            logger.warning(f"No implementation found for provider: {provider_code}. Using base adapter stub.")
            class BasicAdapter(BasePaymentAdapter):
                def get_supported_countries(self): return []
                def get_supported_currencies(self): return []
                def get_supported_methods(self): return []
                def initiate_payment(self, transaction, callback_url, **kwargs):
                    return {'status': 'unsupported', 'message': f'Provider {provider_code} not fully implemented'}
            adapter_class = BasicAdapter
            
    return adapter_class(config)

__all__ = [
    'BasePaymentAdapter', 'PaymentError', 'SignatureVerificationError',
    'AdapterConfigurationError', 'get_adapter', 'ADAPTER_REGISTRY', 'PaymentProvider',
    'FlutterwaveAdapter', 'PaystackAdapter', 'MpesaAdapter', 'PaynowAdapter',
    'PesepayAdapter', 'OrangeMoneyAdapter', 'MTNMoMoAdapter', 'YocoAdapter',
    'StripeAdapter',
]
