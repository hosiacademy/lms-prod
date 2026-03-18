// payment_config.dart
// CLEANED-UP PAYMENT CONFIGURATION (10 adapters - down from 28)
// Aligned with backend adapter cleanup - March 16, 2026

// ENVIRONMENT FIX: Import environment configuration
import 'environment.dart';

class PaymentConfig {
  // ENVIRONMENT FIX: Use Environment configuration for base URL
  static String get baseUrl => '${Environment.apiBaseUrl}/api';

  // ENVIRONMENT FIX: Use Environment.isProduction
  static bool get isProduction => Environment.isProduction;

  // ==========================================
  // ACTIVE PAYMENT PROVIDERS (10 adapters)
  // ==========================================
  
  // ESSENTIAL (6) - Core payment stack
  // 1. Flutterwave - Pan-African (cards, mobile money, EFT, USSD)
  static const String flutterwavePublicKey = String.fromEnvironment(
    'FLUTTERWAVE_PK_LIVE',
    defaultValue: 'FLWPUBK_TEST-0000000000000000000000000', // Sandbox for testing
  );

  // 2. M-Pesa - Kenya
  static const String mpesaConsumerKey = String.fromEnvironment(
    'MPESA_CONSUMER_KEY_LIVE',
    defaultValue: 'vqyE8i0Od9VgZj4EBjVbUQj3mb3qqN1rj9fBLXVtGRAUo6Id', // Real sandbox key
  );

  // 3. Stripe - International cards
  static const String stripePublishableKey = String.fromEnvironment(
    'STRIPE_PK_LIVE',
    defaultValue: '', // Get from https://dashboard.stripe.com/apikeys
  );

  // 4. Paynow - Zimbabwe (exclusive)
  static const String paynowIntegrationId = String.fromEnvironment(
    'PAYNOW_INTEGRATION_ID',
    defaultValue: '', // Get from https://www.paynow.co.zw/
  );

  // 5. Fawry - Egypt cash network
  static const String fawryMerchantCode = String.fromEnvironment(
    'FAWRY_MERCHANT_CODE',
    defaultValue: '', // Get from https://www.fawry.com/
  );

  // OPTIONAL (4) - Monitor usage, remove if <10% volume
  // 6. Paystack - Nigeria/Ghana (keep if volume >20%)
  static const String paystackPublicKey = String.fromEnvironment(
    'PAYSTACK_PK_LIVE',
    defaultValue: '', // Get from https://dashboard.paystack.com/
  );

  // 7. PayPal - International (keep if diaspora >30%)
  static const String paypalClientId = String.fromEnvironment(
    'PAYPAL_CLIENT_ID',
    defaultValue: '', // Get from https://developer.paypal.com/
  );

  // 8. MTN MoMo - Direct integration (keep if MTN volume >10%)
  static const String mtnMomoApiKey = String.fromEnvironment(
    'MTN_MOMO_API_KEY',
    defaultValue: '', // Get from https://momodeveloper.mtn.com/
  );

  // 9. Airtel Money - Direct integration (keep if Airtel volume >10%)
  static const String airtelMoneyApiKey = String.fromEnvironment(
    'AIRTEL_MONEY_API_KEY',
    defaultValue: '', // Get from Airtel
  );

  // 10. Orange Money - Direct integration (keep if Orange volume >10%)
  static const String orangeMoneyMerchantKey = String.fromEnvironment(
    'ORANGE_MONEY_MERCHANT_KEY',
    defaultValue: '', // Get from Orange
  );

  // ==========================================
  // REMOVED ADAPTERS (18) - Commented out
  // These duplicate Flutterwave and are no longer active
  // ==========================================
  // ❌ Cellulant, Pesapal, Chipper Cash - Duplicates Flutterwave
  // ❌ Yoco, PayFast, Ozow - Duplicates Flutterwave (ZA)
  // ❌ Interswitch, Remita, Monnify - Duplicates Flutterwave (NG)
  // ❌ Paymob, Vodafone Cash - Duplicates Fawry + Flutterwave
  // ❌ Wave, Pesepay, SnapScan - Limited coverage/niche
  // ❌ MTN, Airtel, Orange - Aggregated by Flutterwave (optional direct)

  // ==========================================
  // PAYMENT GATEWAY CONFIGURATION
  // ==========================================

  // Active African payment provider configurations (10 adapters)
  static const Map<String, Map<String, String>> paymentProviders = {
    // ESSENTIAL (6)
    'flutterwave': {
      'name': 'Flutterwave',
      'supportedCountries': 'ZA,KE,NG,GH,UG,TZ,RW,ZM,ZW,MW,BW,NA,MZ,ET,CM,CI,SN,ML,BF,NE,TG,BJ,GA,CG,CD,CF,TD,GQ,MR,GV,SL,LR,BI,DJ,SO,SS,ER,MU,SC,MG,KM',
      'apiVersion': 'v3',
      'methods': 'card,mobile_money,bank_transfer,ussd',
      'priority': '1', // Primary provider
    },
    'mpesa': {
      'name': 'M-Pesa',
      'supportedCountries': 'KE',
      'apiVersion': 'v1',
      'methods': 'stk_push,paybill,till_number',
      'priority': '1', // Kenya primary
    },
    'vodacom_mpesa': {
      'name': 'Vodacom M-Pesa',
      'supportedCountries': 'TZ,MZ,CD,LS',
      'apiVersion': 'v1',
      'methods': 'stk_push,paybill',
      'priority': '1', // Vodacom countries primary
    },
    'paynow': {
      'name': 'Paynow',
      'supportedCountries': 'ZW',
      'apiVersion': 'v1',
      'methods': 'ecocash,onemoney,telecash,card,bank_transfer',
      'priority': '1', // Zimbabwe exclusive
    },
    'fawry': {
      'name': 'Fawry',
      'supportedCountries': 'EG',
      'apiVersion': 'v1',
      'methods': 'cash_network,card,mobile_wallet',
      'priority': '1', // Egypt primary
    },
    'stripe': {
      'name': 'Stripe',
      'supportedCountries': 'US,GB,CA,AU,DE,FR,IT,ES,KE,NG,ZA,GH,EG,MA,TN,TZ,UG',
      'apiVersion': 'v1',
      'methods': 'card,apple_pay,google_pay,bank_transfer',
      'priority': '2', // International fallback
    },
    
    // OPTIONAL (4) - Monitor usage
    'paystack': {
      'name': 'Paystack',
      'supportedCountries': 'NG,GH,KE,ZA',
      'apiVersion': 'v1',
      'methods': 'card,bank_transfer,mobile_money,ussd',
      'priority': '3', // Optional: NG/GH focus
    },
    'paypal': {
      'name': 'PayPal',
      'supportedCountries': 'US,GB,CA,AU,DE,FR,IT,ES,KE,NG,ZA,GH,EG',
      'apiVersion': 'v1',
      'methods': 'paypal_account,card',
      'priority': '3', // Optional: Diaspora
    },
    'mtn_mobile_money': {
      'name': 'MTN MoMo',
      'supportedCountries': 'GH,RW,UG,ZM,BJ,CM,CI,CG,CD,GA,GN,LR,ML,MR,NE,SN,SL,TG',
      'apiVersion': 'v1',
      'methods': 'mobile_money',
      'priority': '3', // Optional: Direct MTN
    },
    'airtel_money': {
      'name': 'Airtel Money',
      'supportedCountries': 'KE,UG,TZ,RW,ZM,MW,GH,NG,TD,CF,CG,CD',
      'apiVersion': 'v1',
      'methods': 'mobile_money',
      'priority': '3', // Optional: Direct Airtel
    },
    'orange_money': {
      'name': 'Orange Money',
      'supportedCountries': 'CI,CM,BF,ML,SN,GN,GQ,CF,TD,CG,CD,GA,MR,NE,TG,BJ',
      'apiVersion': 'v1',
      'methods': 'mobile_money',
      'priority': '3', // Optional: Direct Orange
    },
    
    // EFT/Bank Transfer (handled by Flutterwave + local providers)
    'eft': {
      'name': 'EFT / Bank Transfer',
      'supportedCountries': 'ZA,ZW,ZM,KE,UG,TZ,RW,MW,BW,NA,MZ,SZ,LS',
      'apiVersion': 'v1',
      'methods': 'bank_transfer,instant_eft',
      'priority': '2',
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
    return supportedCountries.contains(countryCode.toUpperCase());
  }

  // Get all providers for a country
  static List<String> getProvidersForCountry(String countryCode) {
    return paymentProviders.keys
        .where((provider) => isProviderSupported(provider, countryCode))
        .toList();
  }

  // Get primary provider for country
  static String getPrimaryProviderForCountry(String countryCode) {
    // South Africa: PayFast + Flutterwave
    if (countryCode.toUpperCase() == 'ZA') return 'flutterwave';
    // Kenya: M-Pesa + Flutterwave
    if (countryCode.toUpperCase() == 'KE') return 'mpesa';
    // Nigeria: Paystack + Flutterwave
    if (countryCode.toUpperCase() == 'NG') return 'paystack';
    // Ghana: Paystack + Flutterwave
    if (countryCode.toUpperCase() == 'GH') return 'paystack';
    // Default: Flutterwave
    return 'flutterwave';
  }

  // ==========================================
  // CURRENCY CONVERSION API
  // ==========================================
  static const String exchangeRateApi = String.fromEnvironment(
    'EXCHANGE_RATE_API',
    defaultValue: 'https://api.exchangerate-api.com/v4/latest/USD',
  );

  // ==========================================
  // TIMEOUT CONFIGURATIONS
  // ==========================================
  static const int paymentTimeoutSeconds = 120; // 2 minutes for card payments
  static const int verificationTimeoutSeconds = 300; // 5 minutes for verification
  static const int eftVerificationHours = 72; // 72 hours for EFT verification

  // ==========================================
  // RETRY CONFIGURATIONS
  // ==========================================
  static const int maxPaymentRetries = 3;
  static const int retryDelaySeconds = 5;

  // ==========================================
  // WEBHOOK/CALLBACK URLs
  // ==========================================
  static String getBaseUrl() => baseUrl;
  
  static String getCallbackUrl(String transactionId) {
    return '${getBaseUrl()}/payments/callback/$transactionId';
  }

  static String getWebhookUrl(String provider) {
    return '${getBaseUrl()}/payments/webhook/$provider';
  }

  // ==========================================
  // PRODUCTION VALIDATION
  // ==========================================
  static void validateProductionKeys() {
    if (isProduction) {
      final errors = <String>[];

      // Validate Flutterwave key (Primary provider)
      if (flutterwavePublicKey.isEmpty || flutterwavePublicKey == 'FLWPUBK_TEST-0000000000000000000000000') {
        errors.add('Flutterwave public key not configured for production');
      }

      // Validate M-Pesa for Kenya
      if (mpesaConsumerKey.isEmpty) {
        errors.add('M-Pesa consumer key not configured');
      }

      // Validate Stripe for international
      if (stripePublishableKey.isEmpty) {
        errors.add('Stripe publishable key not configured');
      }

      if (errors.isNotEmpty) {
        throw Exception('Payment configuration errors:\n${errors.join('\n')}');
      }
    }
  }

  // Get checkout URL for provider
  static String getCheckoutUrl(String provider, String transactionId) {
    switch (provider.toLowerCase()) {
      case 'flutterwave':
        return 'https://checkout.flutterwave.com/v3/hosted/pay?transaction_ref=$transactionId';
      case 'paystack':
        return 'https://checkout.paystack.com/$transactionId';
      case 'mpesa':
      case 'vodacom_mpesa':
        // M-Pesa uses STK push, no redirect needed
        return '${getBaseUrl()}/payments/stk-push/$transactionId';
      case 'paynow':
        // PayNow redirect
        return 'https://www.paynow.co.zw/Interface/Payment?$transactionId';
      case 'stripe':
        return 'https://checkout.stripe.com/c/pay/$transactionId';
      case 'paypal':
        return 'https://www.paypal.com/checkoutnow?token=$transactionId';
      default:
        return '${getBaseUrl()}/payments/checkout/$provider/$transactionId';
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
