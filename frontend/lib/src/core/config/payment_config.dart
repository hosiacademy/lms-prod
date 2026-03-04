// payment_config.dart

// ENVIRONMENT FIX: Import environment configuration
import 'environment.dart';

class PaymentConfig {
  // ENVIRONMENT FIX: Use Environment configuration for base URL
  static String get baseUrl => '${Environment.apiBaseUrl}/api';

  // ENVIRONMENT FIX: Use Environment.isProduction
  static bool get isProduction => Environment.isProduction;

  // Payment gateway public keys (for frontend use only)
  static const String stripePublishableKey = String.fromEnvironment(
    'STRIPE_PK',
    defaultValue: '',
  );

  static const String paystackPublicKey = String.fromEnvironment(
    'PAYSTACK_PK',
    defaultValue: '',
  );

  static const String flutterwavePublicKey = String.fromEnvironment(
    'FLUTTERWAVE_PK',
    defaultValue: '',
  );

  // M-Pesa credentials (these would typically be in backend)
  static const String mpesaConsumerKey = String.fromEnvironment(
    'MPESA_CONSUMER_KEY',
    defaultValue: '',
  );

  // Environment-specific configurations
  static String getBaseUrl() => baseUrl;

  // Get payment gateway keys based on environment
  static String getStripeKey() {
    if (isProduction) {
      return String.fromEnvironment('STRIPE_PK_LIVE');
    }
    return stripePublishableKey;
  }

  static String getPaystackKey() {
    if (isProduction) {
      return String.fromEnvironment('PAYSTACK_PK_LIVE');
    }
    return paystackPublicKey;
  }

  static String getFlutterwaveKey() {
    if (isProduction) {
      return String.fromEnvironment('FLUTTERWAVE_PK_LIVE');
    }
    return flutterwavePublicKey;
  }

  // African payment provider configurations
  static const Map<String, Map<String, String>> paymentProviders = {
    'mpesa': {
      'name': 'M-Pesa',
      'supportedCountries': 'KE,TZ,ET,RW,UG',
      'apiVersion': 'v1',
    },
    'paystack': {
      'name': 'Paystack',
      'supportedCountries': 'NG,GH,KE,ZA',
      'apiVersion': 'v1',
    },
    'flutterwave': {
      'name': 'Flutterwave',
      'supportedCountries': 'NG,GH,KE,ZA,UG,TZ,RW,CM,CI',
      'apiVersion': 'v3',
    },
    'airtel_money': {
      'name': 'Airtel Money',
      'supportedCountries': 'KE,UG,TZ,RW,ZM,MW,GH',
      'apiVersion': 'v1',
    },
    'mtn_mobile_money': {
      'name': 'MTN Mobile Money',
      'supportedCountries': 'GH,RW,UG,ZM,ZA',
      'apiVersion': 'v1',
    },
    'orange_money': {
      'name': 'Orange Money',
      'supportedCountries': 'CI,CM,BF,ML,SN,GN,GQ',
      'apiVersion': 'v1',
    },
  };

  // Get provider configuration
  static Map<String, String>? getProviderConfig(String providerId) {
    return paymentProviders[providerId];
  }

  // Check if provider supports a country
  static bool isProviderSupported(String providerId, String countryCode) {
    final config = getProviderConfig(providerId);
    if (config == null) return false;

    final supportedCountries = config['supportedCountries']?.split(',') ?? [];
    return supportedCountries.contains(countryCode);
  }

  // Get all providers for a country
  static List<String> getProvidersForCountry(String countryCode) {
    return paymentProviders.keys
        .where((provider) => isProviderSupported(provider, countryCode))
        .toList();
  }

  // Currency conversion API
  static const String exchangeRateApi = String.fromEnvironment(
    'EXCHANGE_RATE_API',
    defaultValue: 'https://api.exchangerate-api.com/v4/latest/USD',
  );

  // Timeout configurations
  static const int paymentTimeoutSeconds = 120;
  static const int verificationTimeoutSeconds = 300;

  // Retry configurations
  static const int maxPaymentRetries = 3;
  static const int retryDelaySeconds = 5;

  // Webhook/Callback URLs (for mobile money)
  static String getCallbackUrl(String transactionId) {
    return '${getBaseUrl()}/payments/callback/$transactionId';
  }

  // Security note
  static void validateEnvironment() {
    if (isProduction) {
      // In production, ensure test keys are not being used
      if (stripePublishableKey.contains('test') ||
          stripePublishableKey.contains('mock')) {
        throw Exception('Using test Stripe key in production!');
      }
      if (paystackPublicKey.contains('test') ||
          paystackPublicKey.contains('mock')) {
        throw Exception('Using test Paystack key in production!');
      }
      if (flutterwavePublicKey.contains('test') ||
          flutterwavePublicKey.contains('mock')) {
        throw Exception('Using test Flutterwave key in production!');
      }
    }
  }
}

// Environment helper
class PaymentEnvironment {
  static bool get isDebug {
    bool isDebug = false;
    assert(() {
      isDebug = true;
      return true;
    }());
    return isDebug;
  }

  static bool get isRelease => !isDebug;

  static bool get isTest {
    return bool.fromEnvironment('IS_TEST', defaultValue: false);
  }

  static String get environmentName {
    if (isTest) return 'test';
    if (isDebug) return 'debug';
    if (PaymentConfig.isProduction) return 'production';
    return 'development';
  }

  // Get appropriate API URL based on environment
  static String getApiUrl(String endpoint) {
    final baseUrl = PaymentConfig.getBaseUrl();

    // In debug/test environments, you might want to log requests
    if (isDebug || isTest) {
      print('[DEBUG] API Request: $baseUrl/$endpoint');
    }

    return '$baseUrl/$endpoint';
  }
}
