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
  String _countryCode = 'ZW';  // Default to Zimbabwe
  String _currencyCode = 'USD'; // Default to USD (Zimbabwe's currency)
  String _countryName = 'Zimbabwe';
  String _userCity = '';
  String _userRegion = '';
  bool _isManualOverride = false;
  bool _isInitialized = false;
  bool _locationDetected = false; // Cache first detection result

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

  /// Get exchange rate for currency (from cached backend rates)
  double getExchangeRate(String currencyCode) {
    if (currencyCode.toUpperCase() == 'USD') return 1.0;
    return _exchangeRates[currencyCode.toUpperCase()] ?? 1.0;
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
          
          // Parse expiry if available
          if (data['expires_at'] != null) {
            _ratesExpiresAt = DateTime.parse(data['expires_at']);
          }
          
          notifyListeners();
        }
      }
    } catch (e) {
      // Silently fail - will use fallback rates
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
  double convertFromUSD(double amountUSD) {
    if (_currencyCode == 'USD') return amountUSD;
    final rate = getExchangeRate(_currencyCode);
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
  // Formatting
  // ---------------------------------------------------------------------------

  /// Converts a USD amount to the user's currency and formats it.
  /// Uses memoization to avoid redundant computations.
  String formatUSDAmount(double amountUSD) {
    // Create cache key from amount and current currency
    final cacheKey = '${amountUSD.toStringAsFixed(2)}_$_currencyCode';
    
    // Return cached value if available
    if (_formatCache.containsKey(cacheKey)) {
      return _formatCache[cacheKey]!;
    }
    
    // Compute and cache
    final result = formatPrice(convertFromUSD(amountUSD));
    
    // Evict oldest entry if cache is full
    if (_formatCache.length >= _maxCacheSize) {
      final firstKey = _formatCache.keys.first;
      _formatCache.remove(firstKey);
    }
    
    _formatCache[cacheKey] = result;
    return result;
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
