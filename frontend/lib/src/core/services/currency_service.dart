import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:intl/intl.dart';
import '../config/environment.dart';
import '../constants/african_currencies.dart';

class CurrencyService extends ChangeNotifier {
  // Singleton instance
  static final CurrencyService _instance = CurrencyService._internal();
  static CurrencyService get instance => _instance;

  CurrencyService._internal();

  final Dio _dio = Dio();

  // Detected / selected state
  String _countryCode = 'ZA';
  String _currencyCode = 'ZAR';
  String _countryName = 'South Africa';
  String _userCity = '';
  String _userRegion = '';
  bool _isManualOverride = false;

  // Public getters
  bool get isManualOverride => _isManualOverride;
  String get countryCode => _countryCode;
  String get currencyCode => _currencyCode;

  /// Alias kept for backward compatibility with existing callers
  String get userCurrency => _currencyCode;

  String get countryName => _countryName;
  String get userCity => _userCity;
  String get userRegion => _userRegion;

  /// Backward-compatibility aliases
  String get userCountryCode => _countryCode;
  String get userCountryName => _countryName;

  // Hard-coded fallback exchange rates (1 USD = N local currency)
  static const Map<String, double> _exchangeRates = {
    'USD': 1.0,
    // Original coverage
    'ZAR': 18.5,
    'KES': 130.0,
    'NGN': 1550.0,
    'GHS': 12.5,
    'TZS': 2500.0,
    'UGX': 3750.0,
    'ETB': 56.0,
    'RWF': 1280.0,
    'ZMW': 27.0,
    'ZWL': 361.0,
    // Southern Africa (expanded)
    'BWP': 13.5,
    'MZN': 63.5,
    'MWK': 1020.0,
    'NAD': 18.5,
    'SZL': 18.5,
    'LSL': 18.5,
    // North Africa
    'EGP': 30.5,
    'MAD': 10.0,
    'TND': 3.1,
    'DZD': 135.0,
    // West / Central Africa
    'XOF': 600.0,
    'XAF': 600.0,
    'CDF': 2800.0,
    'BIF': 2850.0,
    'GNF': 8600.0,
    'LRD': 154.0,
    'SLL': 19750.0,
    'AOA': 830.0,
    // East / Indian Ocean Africa
    'MGA': 4500.0,
    'MUR': 45.0,
    'SCR': 13.5,
    'SDG': 600.0,
    'SOS': 570.0,
    'DJF': 177.0,
    'MRU': 36.5,
    'GMD': 64.0,
    // Major world currencies
    'EUR': 0.92,
    'GBP': 0.79,
    'CNY': 7.15,
    'INR': 83.0,
    'AED': 3.67,
    'JPY': 148.0,
    'CAD': 1.35,
    'AUD': 1.52,
    'KRW': 1320.0,
  };

  // Currencies that never show decimal places
  static const Set<String> _noDecimalCurrencies = {
    'UGX', 'RWF', 'BIF', 'GNF', 'DJF', 'MGA', 'JPY', 'KRW', 'VND',
  };

  // ---------------------------------------------------------------------------
  // Initialisation
  // ---------------------------------------------------------------------------

  /// Call once at app startup. Subsequent calls are no-ops if manual override
  /// is active.
  Future<void> initialize() async {
    if (_isManualOverride) return;
    await _detectLocation();
  }

  // ---------------------------------------------------------------------------
  // Detection flow
  // ---------------------------------------------------------------------------

  Future<void> _detectLocation() async {
    // Step 1 — backend endpoint (honours user profile country, explicit param,
    //           and IP geo in that priority order).
    try {
      final response = await _dio.get(
        '${Environment.apiBaseUrl}/api/v1/payments/detect-location/',
        options: Options(
          receiveTimeout: const Duration(seconds: 5),
          sendTimeout: const Duration(seconds: 5),
        ),
      );
      if (response.statusCode == 200 && response.data != null) {
        final data = response.data as Map<String, dynamic>;
        final country = (data['country_code'] as String?)?.toUpperCase();
        final currency = (data['currency'] as String?)?.toUpperCase();
        _userCity = (data['city'] as String?) ?? '';
        _userRegion = (data['region'] as String?) ?? '';
        if (country != null && currency != null) {
          _applyCountryCode(country, currency);
          return;
        }
      }
    } catch (_) {}

    // Step 2 — ipapi.co direct IP lookup
    try {
      final response = await _dio.get(
        'https://ipapi.co/json/',
        options: Options(
          receiveTimeout: const Duration(seconds: 5),
          sendTimeout: const Duration(seconds: 5),
        ),
      );
      if (response.statusCode == 200 && response.data != null) {
        final data = response.data as Map<String, dynamic>;
        final country = (data['country_code'] as String?)?.toUpperCase();
        if (country != null) {
          final currency = AfricanCurrencies.getCurrencyCode(country);
          _applyCountryCode(country, currency);
          return;
        }
      }
    } catch (_) {}

    // Step 3 — hard default
    _applyCountryCode('ZA', 'ZAR');
  }

  void _applyCountryCode(String country, String currency) {
    _countryCode = country;
    _currencyCode = currency;
    final africanCountry = AfricanCurrencies.getCountryByCode(country);
    _countryName = africanCountry?.name ?? country;
    notifyListeners();
  }

  // ---------------------------------------------------------------------------
  // Manual override
  // ---------------------------------------------------------------------------

  /// Set country explicitly (e.g., from authenticated user profile).
  void setUserCountryCode(String countryCode) {
    _isManualOverride = true;
    final upper = countryCode.toUpperCase();
    final currency = AfricanCurrencies.getCurrencyCode(upper);
    _applyCountryCode(upper, currency);
  }

  /// Reset to automatic detection and re-run the detection flow.
  Future<void> resetToAutoDetect() async {
    _isManualOverride = false;
    await _detectLocation();
  }

  // ---------------------------------------------------------------------------
  // Conversion helpers
  // ---------------------------------------------------------------------------

  /// Synchronous conversion using hard-coded rates.
  double convertFromUSD(double amountUSD) {
    if (_currencyCode == 'USD') return amountUSD;
    final rate = _exchangeRates[_currencyCode] ?? 1.0;
    return amountUSD * rate;
  }

  /// Asynchronous variant kept for backward compatibility.
  Future<double> convertFromUSDAsync(
      double amountUSD, String targetCurrency) async {
    if (targetCurrency.toUpperCase() == 'USD') return amountUSD;
    final rate = _exchangeRates[targetCurrency.toUpperCase()] ?? 1.0;
    return amountUSD * rate;
  }

  // ---------------------------------------------------------------------------
  // Formatting
  // ---------------------------------------------------------------------------

  /// Converts a USD amount to the user's currency and formats it.
  String formatUSDAmount(double amountUSD) {
    return formatPrice(convertFromUSD(amountUSD));
  }

  /// Formats [price] with a currency symbol and thousands separator.
  ///
  /// Optionally pass [currencyCode] to override the detected currency.
  String formatPrice(double price, {String? currencyCode}) {
    final code = (currencyCode ?? _currencyCode).toUpperCase();
    final symbol = _symbolForCurrency(code);
    final useNoDecimal = _noDecimalCurrencies.contains(code);
    final formatter = NumberFormat(useNoDecimal ? '#,##0' : '#,##0.##');
    return '$symbol${formatter.format(price)}';
  }

  String _symbolForCurrency(String currencyCode) {
    for (final country in AfricanCurrencies.countries) {
      if (country.currencyCode == currencyCode) {
        return country.currencySymbol;
      }
    }
    switch (currencyCode) {
      case 'USD':
        return '\$';
      case 'EUR':
        return '€';
      case 'GBP':
        return '£';
      case 'JPY':
      case 'CNY':
        return '¥';
      case 'INR':
        return '₹';
      case 'KRW':
        return '₩';
      case 'AED':
        return 'د.إ';
      default:
        return '$currencyCode ';
    }
  }
}
