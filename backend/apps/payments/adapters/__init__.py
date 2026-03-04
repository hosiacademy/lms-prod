# apps/payments/adapters/__init__.py
import logging
from .base import (
    BasePaymentAdapter,
    PaymentError,
    SignatureVerificationError,
    AdapterConfigurationError
)

logger = logging.getLogger(__name__)


# Helper to create a stub adapter that won't crash on abstract methods
def _make_stub(name):
    """Create a concrete stub adapter class that satisfies all abstract methods"""
    class StubAdapter(BasePaymentAdapter):
        def get_supported_countries(self): return []
        def get_supported_currencies(self): return []
        def get_supported_methods(self): return []
        def initiate_payment(self, *args, **kwargs): raise NotImplementedError(f"{name} adapter not available")
        def verify_payment(self, *args, **kwargs): raise NotImplementedError(f"{name} adapter not available")
        def refund_payment(self, *args, **kwargs): raise NotImplementedError(f"{name} adapter not available")
        def verify_webhook_signature(self, *args, **kwargs): return False
        def parse_webhook(self, *args, **kwargs): return {}
        def get_provider_name(self): return name
        def get_provider_code(self): return name.lower()
    StubAdapter.__name__ = f"{name}Adapter"
    StubAdapter.__qualname__ = f"{name}Adapter"
    return StubAdapter


# Import real adapters with fallbacks
def _safe_import(module_name, class_name):
    try:
        module = __import__(f"apps.payments.adapters.{module_name}", fromlist=[class_name])
        return getattr(module, class_name)
    except (ImportError, AttributeError, ModuleNotFoundError) as e:
        logger.warning(f"{class_name} import failed: {e}")
        return _make_stub(class_name.replace("Adapter", ""))

# Define PaymentProvider constants
class PaymentProvider:
    MOCK = 'mock'
    FLUTTERWAVE = 'flutterwave'
    PAYSTACK = 'paystack'
    MPESA = 'mpesa'
    MTN_MOMO = 'mtn_momo'
    AIRTEL_MONEY = 'airtel_money'
    ORANGE_MONEY = 'orange_money'
    PAYNOW = 'paynow'
    PESEPAY = 'pesepay'
    PESAPAL = 'pesapal'
    STRIPE = 'stripe'
    PAYPAL = 'paypal'
    YOCO = 'yoco'
    PAYFAST = 'payfast'
    OZOW = 'ozow'
    SNAPSCAN = 'snapscan'
    INTERSWITCH = 'interswitch'
    REMITA = 'remita'
    CELLULANT = 'cellulant'
    MONNIFY = 'monnify'
    PAYMOB = 'paymob'
    FAWRY = 'fawry'
    WAVE = 'wave'
    CHIPPER_CASH = 'chippercash'
    BANK_TRANSFER = 'bank_transfer'
    CASH = 'cash'

# Core Adapters
FlutterwaveAdapter = _safe_import("flutterwave", "FlutterwaveAdapter")
PaystackAdapter = _safe_import("paystack", "PaystackAdapter")
MpesaAdapter = _safe_import("mpesa", "MpesaAdapter")
MTNMoMoAdapter = _safe_import("mtn_momo", "MTNMoMoAdapter")
AirtelMoneyAdapter = _safe_import("airtel_money", "AirtelMoneyAdapter")
OrangeMoneyAdapter = _safe_import("orange_money", "OrangeMoneyAdapter")
PaynowAdapter = _safe_import("paynow", "PaynowAdapter")
PesepayAdapter = _safe_import("pesepay", "PesepayAdapter")
PesapalAdapter = _safe_import("pesapal", "PesapalAdapter")
StripeAdapter = _safe_import("stripe_adapter", "StripeAdapter")
PayPalAdapter = _safe_import("paypal", "PayPalAdapter")
YocoAdapter = _safe_import("yoco", "YocoAdapter")
PayFastAdapter = _safe_import("payfast", "PayFastAdapter")
OzowAdapter = _safe_import("ozow", "OzowAdapter")
SnapScanAdapter = _safe_import("snapscan", "SnapScanAdapter")
InterswitchAdapter = _safe_import("interswitch", "InterswitchAdapter")
RemitaAdapter = _safe_import("remita", "RemitaAdapter")
CellulantAdapter = _safe_import("cellulant", "CellulantAdapter")
MonnifyAdapter = _safe_import("monnify", "MonnifyAdapter")
PaymobAdapter = _safe_import("paymob", "PaymobAdapter")
FawryAdapter = _safe_import("fawry", "FawryAdapter")
WaveAdapter = _safe_import("wave", "WaveAdapter")
ChipperCashAdapter = _safe_import("chipper_cash", "ChipperCashAdapter")

from .mock import MockAdapter

# Adapter registry
ADAPTER_REGISTRY = {
    PaymentProvider.MOCK: MockAdapter,
    PaymentProvider.FLUTTERWAVE: FlutterwaveAdapter,
    PaymentProvider.PAYSTACK: PaystackAdapter,
    PaymentProvider.MPESA: MpesaAdapter,
    PaymentProvider.MTN_MOMO: MTNMoMoAdapter,
    PaymentProvider.AIRTEL_MONEY: AirtelMoneyAdapter,
    PaymentProvider.ORANGE_MONEY: OrangeMoneyAdapter,
    PaymentProvider.PAYNOW: PaynowAdapter,
    PaymentProvider.PESEPAY: PesepayAdapter,
    PaymentProvider.PESAPAL: PesapalAdapter,
    PaymentProvider.STRIPE: StripeAdapter,
    PaymentProvider.PAYPAL: PayPalAdapter,
    PaymentProvider.YOCO: YocoAdapter,
    PaymentProvider.PAYFAST: PayFastAdapter,
    PaymentProvider.OZOW: OzowAdapter,
    PaymentProvider.SNAPSCAN: SnapScanAdapter,
    PaymentProvider.INTERSWITCH: InterswitchAdapter,
    PaymentProvider.REMITA: RemitaAdapter,
    PaymentProvider.CELLULANT: CellulantAdapter,
    PaymentProvider.MONNIFY: MonnifyAdapter,
    PaymentProvider.PAYMOB: PaymobAdapter,
    PaymentProvider.FAWRY: FawryAdapter,
    PaymentProvider.WAVE: WaveAdapter,
    PaymentProvider.CHIPPER_CASH: ChipperCashAdapter,
}

def get_adapter(provider_code: str, config=None):
    """
    Factory function to get adapter instance
    """
    provider_code = str(provider_code).lower().strip()
    adapter_class = ADAPTER_REGISTRY.get(provider_code)
    
    if not adapter_class:
        logger.warning(f"No adapter found for provider: {provider_code}")
        return None
    
    return adapter_class(config)

def get_supported_providers(country: str = None, method: str = None, currency: str = None) -> list:
    providers = []
    for provider_code, adapter_class in ADAPTER_REGISTRY.items():
        try:
            adapter = adapter_class()
            if country and country not in adapter.get_supported_countries(): continue
            if method and method not in adapter.get_supported_methods(): continue
            if currency and currency not in adapter.get_supported_currencies(): continue
            
            providers.append({
                'code': provider_code,
                'name': adapter.get_provider_name() if hasattr(adapter, 'get_provider_name') else provider_code.title(),
                'methods': adapter.get_supported_methods(),
                'currencies': adapter.get_supported_currencies(),
            })
        except Exception:
            continue
    return providers

__all__ = [
    'BasePaymentAdapter', 'PaymentError', 'SignatureVerificationError',
    'AdapterConfigurationError', 'get_adapter', 'get_supported_providers',
    'ADAPTER_REGISTRY', 'PaymentProvider',
    'FlutterwaveAdapter', 'PaystackAdapter', 'MpesaAdapter', 'MTNMoMoAdapter',
    'AirtelMoneyAdapter', 'OrangeMoneyAdapter', 'PaynowAdapter', 'PesepayAdapter',
    'PesapalAdapter', 'StripeAdapter', 'PayPalAdapter', 'YocoAdapter',
    'PayFastAdapter', 'OzowAdapter', 'SnapScanAdapter', 'InterswitchAdapter',
    'RemitaAdapter', 'CellulantAdapter', 'MonnifyAdapter', 'PaymobAdapter',
    'FawryAdapter', 'WaveAdapter', 'ChipperCashAdapter', 'MockAdapter'
]