// lib/src/core/config/african_payment_gateways.dart
// REAL payment gateway configurations for African countries
// Each country has its own payment providers with actual API endpoints

class AfricanPaymentGateway {
  final String code;
  final String name;
  final String country;
  final List<String> paymentMethods;
  final String? hostedCheckoutUrl;
  final String? apiEndpoint;
  final Map<String, String> credentials;

  const AfricanPaymentGateway({
    required this.code,
    required this.name,
    required this.country,
    required this.paymentMethods,
    this.hostedCheckoutUrl,
    this.apiEndpoint,
    this.credentials = const {},
  });
}

class AfricanPaymentGateways {
  // ============================================================================
  // ZIMBABWE - PayNow (Primary Gateway)
  // ============================================================================
  static const AfricanPaymentGateway paynowZimbabwe = AfricanPaymentGateway(
    code: 'paynow_zw',
    name: 'PayNow Zimbabwe',
    country: 'ZW',
    paymentMethods: ['card', 'ecocash', 'onemoney', 'bank_transfer'],
    hostedCheckoutUrl: 'https://www.paynow.co.zw/Payment/Initiate',
    apiEndpoint: 'https://www.paynow.co.zw/api/payment',
    credentials: {
      'integration_id': 'PAYNOW_INTEGRATION_ID',
      'integration_key': 'PAYNOW_INTEGRATION_KEY',
    },
  );

  static const AfricanPaymentGateway ecocashZimbabwe = AfricanPaymentGateway(
    code: 'ecocash_zw',
    name: 'EcoCash Zimbabwe',
    country: 'ZW',
    paymentMethods: ['mobile_money'],
    apiEndpoint: 'https://payments.ecocash.co.zw/api/v1',
    credentials: {
      'client_id': 'ECOCASH_CLIENT_ID',
      'client_secret': 'ECOCASH_CLIENT_SECRET',
    },
  );

  // ============================================================================
  // KENYA - M-Pesa Daraja (Primary Gateway)
  // ============================================================================
  static const AfricanPaymentGateway mpesaKenya = AfricanPaymentGateway(
    code: 'mpesa_ke',
    name: 'M-Pesa (Daraja)',
    country: 'KE',
    paymentMethods: ['stk_push', 'lipa_na_mpesa', 'paybill'],
    apiEndpoint: 'https://api.safaricom.co.ke/mpesa/stkpush/v1/processrequest',
    credentials: {
      'consumer_key': 'MPESA_CONSUMER_KEY',
      'consumer_secret': 'MPESA_CONSUMER_SECRET',
      'passkey': 'MPESA_PASSKEY',
      'shortcode': '174379',
    },
  );

  static const AfricanPaymentGateway flutterwaveKenya = AfricanPaymentGateway(
    code: 'flutterwave_ke',
    name: 'Flutterwave Kenya',
    country: 'KE',
    paymentMethods: ['card', 'mpesa', 'bank_transfer'],
    hostedCheckoutUrl: 'https://checkout.flutterwave.com/v3/hosted/pay',
    apiEndpoint: 'https://api.flutterwave.com/v3/payments',
    credentials: {
      'public_key': 'FLUTTERWAVE_PUBLIC_KEY',
      'secret_key': 'FLUTTERWAVE_SECRET_KEY',
    },
  );

  // ============================================================================
  // ZAMBIA - Multiple Gateways
  // ============================================================================
  static const AfricanPaymentGateway airtelMoneyZambia = AfricanPaymentGateway(
    code: 'airtel_zm',
    name: 'Airtel Money Zambia',
    country: 'ZM',
    paymentMethods: ['mobile_money'],
    apiEndpoint: 'https://openapi.airtel.africa/v1/money/debit',
    credentials: {
      'api_key': 'AIRTEL_API_KEY',
      'api_secret': 'AIRTEL_API_SECRET',
    },
  );

  static const AfricanPaymentGateway mtnZambia = AfricanPaymentGateway(
    code: 'mtn_zm',
    name: 'MTN Mobile Money Zambia',
    country: 'ZM',
    paymentMethods: ['mobile_money'],
    apiEndpoint: 'https://momodeveloper.mtn.com/collection/v1_0/requesttopay',
    credentials: {
      'api_key': 'MTN_API_KEY',
      'api_secret': 'MTN_API_SECRET',
    },
  );

  static const AfricanPaymentGateway zanacoZambia = AfricanPaymentGateway(
    code: 'zanaco_zm',
    name: 'Zanaco Pay',
    country: 'ZM',
    paymentMethods: ['card', 'bank_transfer', 'mobile_money'],
    hostedCheckoutUrl: 'https://www.zanaco.co.zm/payments',
    credentials: {
      'merchant_id': 'ZANACO_MERCHANT_ID',
      'merchant_key': 'ZANACO_MERCHANT_KEY',
    },
  );

  static const AfricanPaymentGateway flutterwaveZambia = AfricanPaymentGateway(
    code: 'flutterwave_zm',
    name: 'Flutterwave Zambia',
    country: 'ZM',
    paymentMethods: ['card', 'bank_transfer', 'mobile_money'],
    hostedCheckoutUrl: 'https://checkout.flutterwave.com/v3/hosted/pay',
    apiEndpoint: 'https://api.flutterwave.com/v3/payments',
    credentials: {
      'public_key': 'FLUTTERWAVE_PUBLIC_KEY',
      'secret_key': 'FLUTTERWAVE_SECRET_KEY',
    },
  );

  // ============================================================================
  // SOUTH AFRICA - PayFast, Flutterwave
  // ============================================================================
  static const AfricanPaymentGateway payfastSouthAfrica = AfricanPaymentGateway(
    code: 'payfast_za',
    name: 'PayFast',
    country: 'ZA',
    paymentMethods: ['card', 'instant_eft', 'zapper', 'snapscan'],
    hostedCheckoutUrl: 'https://www.payfast.co.za/eng/process',
    credentials: {
      'merchant_id': 'PAYFAST_MERCHANT_ID',
      'merchant_key': 'PAYFAST_MERCHANT_KEY',
      'passphrase': 'PAYFAST_PASSPHRASE',
    },
  );

  static const AfricanPaymentGateway flutterwaveSouthAfrica = AfricanPaymentGateway(
    code: 'flutterwave_za',
    name: 'Flutterwave South Africa',
    country: 'ZA',
    paymentMethods: ['card', 'bank_transfer', 'ussd'],
    hostedCheckoutUrl: 'https://checkout.flutterwave.com/v3/hosted/pay',
    apiEndpoint: 'https://api.flutterwave.com/v3/payments',
    credentials: {
      'public_key': 'FLUTTERWAVE_PUBLIC_KEY',
      'secret_key': 'FLUTTERWAVE_SECRET_KEY',
    },
  );

  // ============================================================================
  // NIGERIA - Paystack, Flutterwave
  // ============================================================================
  static const AfricanPaymentGateway paystackNigeria = AfricanPaymentGateway(
    code: 'paystack_ng',
    name: 'Paystack',
    country: 'NG',
    paymentMethods: ['card', 'bank_transfer', 'ussd'],
    hostedCheckoutUrl: 'https://checkout.paystack.com',
    apiEndpoint: 'https://api.paystack.co/transaction/initialize',
    credentials: {
      'public_key': 'PAYSTACK_PUBLIC_KEY',
      'secret_key': 'PAYSTACK_SECRET_KEY',
    },
  );

  // ============================================================================
  // GHANA - Paystack, Flutterwave
  // ============================================================================
  static const AfricanPaymentGateway paystackGhana = AfricanPaymentGateway(
    code: 'paystack_gh',
    name: 'Paystack Ghana',
    country: 'GH',
    paymentMethods: ['card', 'mobile_money', 'bank_transfer'],
    hostedCheckoutUrl: 'https://checkout.paystack.com',
    apiEndpoint: 'https://api.paystack.co/transaction/initialize',
    credentials: {
      'public_key': 'PAYSTACK_PUBLIC_KEY',
      'secret_key': 'PAYSTACK_SECRET_KEY',
    },
  );

  // ============================================================================
  // GATEWAYS BY COUNTRY
  // ============================================================================
  static Map<String, List<AfricanPaymentGateway>> getGatewaysByCountry() {
    return {
      // Zimbabwe
      'ZW': [paynowZimbabwe, ecocashZimbabwe],
      
      // Kenya
      'KE': [mpesaKenya, flutterwaveKenya],
      
      // Zambia
      'ZM': [airtelMoneyZambia, mtnZambia, zanacoZambia, flutterwaveZambia],
      
      // South Africa
      'ZA': [payfastSouthAfrica, flutterwaveSouthAfrica],
      
      // Nigeria
      'NG': [paystackNigeria],
      
      // Ghana
      'GH': [paystackGhana],
      
      // Default (use Flutterwave for other countries)
      'DEFAULT': [flutterwaveSouthAfrica],
    };
  }

  // Get gateways for a specific country
  static List<AfricanPaymentGateway> getGatewaysForCountry(String countryCode) {
    final gateways = getGatewaysByCountry();
    return gateways[countryCode.toUpperCase()] ?? gateways['DEFAULT']!;
  }

  // Get gateway by code
  static AfricanPaymentGateway? getGatewayByCode(String code) {
    final allGateways = getGatewaysByCountry().values.expand((g) => g).toList();
    try {
      return allGateways.firstWhere((g) => g.code == code);
    } catch (e) {
      return null;
    }
  }

  // Check if gateway supports hosted checkout
  static bool hasHostedCheckout(String gatewayCode) {
    final gateway = getGatewayByCode(gatewayCode);
    return gateway?.hostedCheckoutUrl != null;
  }

  // Get hosted checkout URL for gateway
  static String? getHostedCheckoutUrl(String gatewayCode) {
    final gateway = getGatewayByCode(gatewayCode);
    return gateway?.hostedCheckoutUrl;
  }
}
