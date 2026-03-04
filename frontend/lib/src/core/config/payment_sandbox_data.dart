/// Payment Sandbox Data
///
/// Contains test credentials for various payment providers to be used
/// during development and testing.
///
/// Research Sources:
/// - Paystack: https://paystack.com/docs/payments/test-payments/
/// - Flutterwave: https://developer.flutterwave.com/docs/integration/testing/test-cards/
/// - M-Pesa: Daraja Sandbox requirements

class PaymentSandboxData {
  static const Map<String, List<SandboxCredential>> testCards = {
    'generic': [
      SandboxCredential(
        type: 'Mastercard (Success)',
        value: '5531 8866 5214 2950',
        details: 'Exp: 12/30, CVV: 123, PIN: 3310',
      ),
      SandboxCredential(
        type: 'Visa (Success)',
        value: '4084 0840 8408 4081',
        details: 'Exp: 12/30, CVV: 408',
      ),
      SandboxCredential(
        type: 'Verve (Success)',
        value: '5061 4604 1012 0223',
        details: 'Exp: 12/30, CVV: 123, PIN: 3310',
      ),
    ],
    'paystack': [
      SandboxCredential(
        type: 'Visa (Success)',
        value: '4084 0840 8408 4081',
        details: 'Exp: Any Future, CVV: 408',
      ),
      SandboxCredential(
        type: 'Failed (Decline)',
        value: '4084 0800 0000 5408',
        details: 'Exp: Any Future, CVV: 001',
      ),
    ],
    'flutterwave': [
      SandboxCredential(
        type: 'Mastercard (Success)',
        value: '5531 8866 5214 2950',
        details: 'Exp: 09/32, CVV: 564, OTP: 12345',
      ),
      SandboxCredential(
        type: 'Visa (Success)',
        value: '4242 4242 4242 4242',
        details: 'Exp: 09/32, CVV: 408, OTP: 12345',
      ),
    ]
  };

  static const Map<String, List<SandboxCredential>> testMobileMoney = {
    'GH': [
      // Ghana
      SandboxCredential(
        type: 'MTN Mobile Money',
        value: '055 123 4987',
        details: 'Vodafone/AirtelTigo use same format',
      ),
    ],
    'KE': [
      // Kenya
      SandboxCredential(
        type: 'M-Pesa (Success)',
        value: '0700 000 000', // Flutterwave/Paystack generic
        details: 'Simulator: Use M-Pesa SIM Tool Kit',
      ),
      SandboxCredential(
        type: 'M-Pesa (Failed)',
        value: '0700 000 001',
        details: 'Simulates failed transaction',
      ),
    ],
    'TZ': [
      // Tanzania
      SandboxCredential(
        type: 'Tigo Pesa',
        value: '0780 000 000',
        details: 'General test number',
      ),
    ],
    'UG': [
      // Uganda
      SandboxCredential(
        type: 'MTN',
        value: '0770 000 000',
        details: 'General test number',
      ),
    ],
    'ZM': [
      // Zambia
      SandboxCredential(
        type: 'MTN/Airtel',
        value: '0970 000 000',
        details: 'General test number',
      ),
    ],
    'NG': [
      // Nigeria (Bank Transfer/USSD often used instead)
      SandboxCredential(
        type: 'Test Bank Account',
        value: '0000000000',
        details: 'Select "Zenith Bank" in test mode',
      ),
    ],
  };

  static List<SandboxCredential> getCredentials(
      String type, String? countryCode) {
    if (type == 'card') {
      return testCards['generic']!;
    } else if (type == 'mobile_money' && countryCode != null) {
      return testMobileMoney[countryCode] ?? [];
    }
    return [];
  }
}

class SandboxCredential {
  final String type;
  final String value;
  final String details;

  const SandboxCredential({
    required this.type,
    required this.value,
    required this.details,
  });
}
