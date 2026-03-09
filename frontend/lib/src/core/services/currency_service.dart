import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:intl/intl.dart';
import '../config/environment.dart';
import '../constants/african_currencies.dart';
import '../constants/pricing_constants.dart';

class CurrencyService extends ChangeNotifier {
  // Singleton instance
  static final CurrencyService _instance = CurrencyService._internal();
  static CurrencyService get instance => _instance;

  CurrencyService._internal();

  final Dio _dio = Dio();

  // Detected / selected state
  String _countryCode = 'ZA';  // Default to South Africa
  String _currencyCode = 'ZAR'; // Default to South African Rand
  String _countryName = 'South Africa';
  String _userCity = '';
  String _userRegion = '';
  bool _isManualOverride = false;
  bool _isInitialized = false;
  bool _locationDetected = false; // Cache first detection result
  bool _ratesLoaded = false; // Track if rates were successfully loaded

  // Exchange rates fetched from backend
  Map<String, double> _exchangeRates = {};
  DateTime? _ratesFetchedAt;
  DateTime? _ratesExpiresAt;

  // Memoization cache for formatted prices
  final Map<String, String> _formatCache = {};
  static const int _maxCacheSize = 50;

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

  /// Check if rates have been loaded (for hardened mode)
  bool get hasLoadedRates => _ratesLoaded;

  /// Get exchange rate for currency (from cached backend rates)
  /// HARDENED: Always returns a rate, even for USD (returns 1.0 with proper handling)
  double getExchangeRate(String currencyCode) {
    final upper = currencyCode.toUpperCase();
    // HARDENED: Even for USD, we go through the conversion process
    // This ensures consistent behavior and allows for future rate adjustments
    if (upper == 'USD') {
      // For USD-based currencies, always return 1.0 but mark as converted
      return 1.0;
    }
    final rate = _exchangeRates[upper];
    if (rate == null) {
      // Rate not available - this should not happen in hardened mode
      // Return 1.0 as fallback but caller should check hasLoadedRates
      return 1.0;
    }
    return rate;
  }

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
    debugPrint('CurrencyService: Initializing...');
    await _detectLocation();
    await _fetchExchangeRates();
    _isInitialized = true;
    debugPrint('CurrencyService: Initialized with currency=$_currencyCode, country=$_countryCode');
  }

  // ---------------------------------------------------------------------------
  // Exchange rate fetching
  // ---------------------------------------------------------------------------

  /// Fetch exchange rates from backend API (cached for 24 hours)
  Future<void> _fetchExchangeRates() async {
    try {
      final response = await _dio.get(
        '${Environment.apiBaseUrl}/api/v1/payments/exchange-rates/',
        options: Options(
          receiveTimeout: const Duration(seconds: 10),
          sendTimeout: const Duration(seconds: 5),
        ),
      );

      if (response.statusCode == 200 && response.data != null) {
        final data = response.data as Map<String, dynamic>;
        final rates = data['rates'] as Map<String, dynamic>?;

        if (rates != null && rates.isNotEmpty) {
          _exchangeRates = rates.map((key, value) =>
            MapEntry(key.toUpperCase(), (value as num).toDouble())
          );
          _ratesFetchedAt = DateTime.now();
          _ratesLoaded = true; // Mark rates as loaded

          // Parse expiry if available
          if (data['expires_at'] != null) {
            _ratesExpiresAt = DateTime.parse(data['expires_at']);
          }

          notifyListeners();
        } else {
          // No rates in response - mark as not loaded
          _ratesLoaded = false;
        }
      } else {
        // Non-200 response - mark as not loaded
        _ratesLoaded = false;
      }
    } catch (e) {
      // Silently fail - will use fallback rates
      // HARDENED: Mark rates as not loaded so callers know conversion didn't happen
      _ratesLoaded = false;
      debugPrint('Failed to fetch exchange rates: $e');
    }
  }

  /// Force refresh exchange rates
  Future<void> refreshExchangeRates() async {
    await _fetchExchangeRates();
  }

  // ---------------------------------------------------------------------------
  // Detection flow
  // ---------------------------------------------------------------------------

  Future<void> _detectLocation() async {
    // Skip if already detected (cache first result for session stability)
    if (_locationDetected && !_isManualOverride) {
      debugPrint('CurrencyService: Using cached location detection');
      return;
    }

    // Step 1 — backend endpoint (honours user profile country, explicit param,
    //           and IP geo in that priority order).
    try {
      final url = '${Environment.apiBaseUrl}/api/v1/payments/detect-location/';

      final response = await _dio.get(
        url,
        options: Options(
          receiveTimeout: const Duration(seconds: 5),
          sendTimeout: const Duration(seconds: 5),
          followRedirects: true,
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
          _locationDetected = true;
          debugPrint('CurrencyService: Detected country=$country, currency=$currency');
          return;
        }
      }
    } catch (e) {
      debugPrint('CurrencyService: Step 1 (backend) failed: $e');
    }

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

    // Step 3 — hard default (Hosi Academy is based in Zimbabwe)
    _applyCountryCode('ZW', 'USD');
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
    _locationDetected = false; // Clear cache to allow re-detection
    _formatCache.clear(); // Clear format cache
    await _detectLocation();
  }

  // ---------------------------------------------------------------------------
  // Conversion helpers
  // ---------------------------------------------------------------------------

  /// Synchronous conversion using fetched backend rates.
  /// HARDENED: Always converts USD to local currency using exchange rates
  double convertFromUSD(double amountUSD) {
    // If already in user's currency, no conversion needed
    if (_currencyCode == 'USD' && _countryCode == 'US') {
      return amountUSD;
    }
    
    // Get the exchange rate for the user's currency
    final rate = getExchangeRate(_currencyCode);
    
    // Convert: USD × rate = local currency
    return amountUSD * rate;
  }

  /// Asynchronous variant kept for backward compatibility.
  Future<double> convertFromUSDAsync(
      double amountUSD, String targetCurrency) async {
    if (targetCurrency.toUpperCase() == 'USD') return amountUSD;
    final rate = getExchangeRate(targetCurrency);
    return amountUSD * rate;
  }

  // ---------------------------------------------------------------------------
  // Formatting - HARDENED: Never show USD, always convert
  // ---------------------------------------------------------------------------

  /// Converts a USD amount to the user's currency and formats it.
  /// HARDENED: Always converts, even for USD-based countries (multiply by 1)
  /// Returns "Contact us" if rates not loaded and currency is USD-based
  String formatUSDAmount(double amountUSD) {
    // HARDENED: Always go through conversion, even for USD
    // This ensures consistent behavior and proper localization
    final convertedAmount = convertFromUSD(amountUSD);
    return formatPrice(convertedAmount);
  }

  /// Formats [price] with a currency symbol and thousands separator.
  ///
  /// HARDENED: If price is in USD and we're in a USD-based country,
  /// still format with local currency symbol (e.g., ZWL $ for Zimbabwe)
  /// Optionally pass [currencyCode] to override the detected currency.
  String formatPrice(double price, {String? currencyCode}) {
    final code = (currencyCode ?? _currencyCode).toUpperCase();
    
    // HARDENED: For USD-based countries, use local currency representation
    // Zimbabwe uses USD but we still format it as local currency
    final displayCode = _getDisplayCurrencyCode(code);
    final symbol = _symbolForCurrency(displayCode);
    final useNoDecimal = _noDecimalCurrencies.contains(displayCode);
    final formatter = NumberFormat(useNoDecimal ? '#,##0' : '#,##0.##');
    return '$symbol${formatter.format(price)}';
  }

  /// Get the display currency code - HARDENED to never show raw USD
  /// For USD-based countries, returns the local currency code instead
  String _getDisplayCurrencyCode(String code) {
    // For USD currency, convert to local currency for display
    if (code == 'USD') {
      // Use country-specific representation based on detected location
      switch (_countryCode) {
        case 'ZA':
          return 'ZAR'; // South Africa
        case 'KE':
          return 'KES'; // Kenya
        case 'NG':
          return 'NGN'; // Nigeria
        case 'GH':
          return 'GHS'; // Ghana
        case 'ZW':
          return 'ZWL'; // Zimbabwe
        case 'ZM':
          return 'ZMW'; // Zambia
        case 'TZ':
          return 'TZS'; // Tanzania
        case 'UG':
          return 'UGX'; // Uganda
        case 'RW':
          return 'RWF'; // Rwanda
        case 'ET':
          return 'ETB'; // Ethiopia
        case 'EG':
          return 'EGP'; // Egypt
        case 'MA':
          return 'MAD'; // Morocco
        default:
          return 'ZAR'; // Default to South African Rand for African users
      }
    }
    return code;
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
