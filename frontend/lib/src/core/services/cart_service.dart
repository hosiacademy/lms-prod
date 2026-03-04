// lib/src/core/services/cart_service.dart

import 'dart:async';
import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../api/api_client.dart';
import '../services/auth_service.dart';
import '../services/currency_service.dart';
import '../../data/models/course.dart';
import '../../data/models/learnership.dart';

/// Shopping Cart Service - Manages cart items across the Student Portal
/// Syndicated with backend via ApiClient
class CartService {
  static final CartService _instance = CartService._private();
  factory CartService() => _instance;
  CartService._private();

  // Cart ID from backend
  int? _cartId;

  // Content Types Map (model name -> id)
  Map<String, int> _contentTypes = {};

  // Cart items organized by type for local access
  final List<Course> _courses = [];
  final List<Learnership> _learnerships = [];
  final Map<String, dynamic> _masterclasses = {}; // id -> masterclass data
  final Map<String, dynamic> _industryTraining = {}; // id -> training data

  // Map to store cart item IDs (object_id -> item_id)
  final Map<String, int> _cartItemIds =
      {}; // key: "type_id", value: cart_item_id

  // Stream controllers for real-time updates
  final StreamController<int> _cartCountController =
      StreamController<int>.broadcast();
  Stream<int> get cartCountStream => _cartCountController.stream;

  final StreamController<void> _cartUpdatedController =
      StreamController<void>.broadcast();
  Stream<void> get cartUpdatedStream => _cartUpdatedController.stream;

  /// Get total number of items in cart
  int get itemCount =>
      _courses.length +
      _learnerships.length +
      _masterclasses.length +
      _industryTraining.length;

  /// Get all courses in cart
  List<Course> get courses => List.unmodifiable(_courses);

  /// Get all learnerships in cart
  List<Learnership> get learnerships => List.unmodifiable(_learnerships);

  /// Get all masterclasses in cart
  Map<String, dynamic> get masterclasses => Map.unmodifiable(_masterclasses);

  /// Get all industry training in cart
  Map<String, dynamic> get industryTraining =>
      Map.unmodifiable(_industryTraining);

  bool _initialized = false;

  /// Initialize service: fetch content types and active cart
  Future<void> init() async {
    try {
      // 1. Fetch content types
      final types = await ApiClient.getContentTypes();
      _contentTypes = types.map((k, v) => MapEntry(k, v as int));

      // 2. Fetch active cart
      await _fetchCart();
      _initialized = true;
    } catch (e) {
      debugPrint('[CartService] Init error: $e');
      // Guest fallback: load locally persisted items
      await _loadLocalCart();
    }
  }

  /// Ensure service is initialized before performing cart operations
  Future<void> _ensureInitialized() async {
    if (!_initialized || _contentTypes.isEmpty) {
      await init();
    }
  }

  /// Fetch and parse active cart from backend
  Future<void> _fetchCart() async {
    try {
      final cartData = await ApiClient.getActiveCart();
      _cartId = cartData['id'];

      _clearLocalState();

      if (cartData['items'] != null) {
        final items = cartData['items'] as List;
        for (var item in items) {
          _processCartItem(item);
        }
      }

      _notifyUpdate();
    } catch (e) {
      debugPrint('[CartService] Fetch cart error: $e');
    }
  }

  void _clearLocalState() {
    _courses.clear();
    _learnerships.clear();
    _masterclasses.clear();
    _industryTraining.clear();
    _cartItemIds.clear();
  }

  void _processCartItem(Map<String, dynamic> item) {
    final trainingType = item['training_type'];
    final objectId = item['object_id'];
    final itemId = item['id']; // Cart item ID
    final details = item['course_details'];
    final title = item['course_title'] ?? 'Unknown';
    final price = item['price'];
    final formattedPrice = item['formatted_price'];

    // Store cart item ID mapping
    final typeKey = _getTypeKey(trainingType, objectId.toString());
    _cartItemIds[typeKey] = itemId;

    // Reconstruct objects based on type
    if (trainingType == 'course' || trainingType == 'aicertscourse') {
      final course = Course(
        id: objectId.toString(),
        title: title,
        description: details?['description'],
        durationHours: details?['duration'] is int ? details['duration'] : null,
        active: true,
        localPrice: price?.toString(), // Already localized from backend
        localCurrency: item['currency'],
      );
      _courses.add(course);
    } else if (trainingType == 'learnership') {
      // Create minimal Learnership object
      final learnership = Learnership(
        id: objectId,
        title: title,
        slug: '',
        specialization: '',
        price: price != null ? double.tryParse(price.toString()) : null,
        currency: item['currency'],
      );
      _learnerships.add(learnership);
    } else if (trainingType == 'masterclass') {
      _masterclasses[objectId.toString()] = {
        'id': objectId.toString(),
        'title': title,
        'price': price,
        'formatted_price': formattedPrice,
        ...details ?? {}
      };
    } else if (trainingType == 'industry_training' ||
        trainingType == 'offering') {
      _industryTraining[objectId.toString()] = {
        'id': objectId.toString(),
        'title': title,
        'price': price,
        'formatted_price': formattedPrice,
        ...details ?? {}
      };
    }
  }

  String _getTypeKey(String type, String id) => '${type}_$id';

  /// Add a course to cart
  Future<bool> addCourse(Course course) async {
    if (_courses.any((c) => c.id == course.id)) return false;

    try {
      // Guest mode: no token → persist locally only
      final token = await AuthService.getAccessToken();
      if (token == null || token.isEmpty) {
        _courses.add(course);
        await _saveLocalCart();
        _notifyUpdate();
        return true;
      }

      await _ensureInitialized();
      if (_cartId == null) return _fallbackToLocal(course);

      // Handle aicerts_ prefix: 'aicerts_120' → 120
      final rawId =
          course.externalId ?? course.id.replaceAll('aicerts_', '');
      final numericId = int.tryParse(rawId);
      if (numericId == null) return _fallbackToLocal(course);

      // Determine model type
      String modelName =
          (course.externalId != null || course.id.startsWith('aicerts_'))
              ? 'aicertscourse'
              : 'course';
      if (!_contentTypes.containsKey(modelName)) modelName = 'course';

      final contentTypeId = _contentTypes[modelName];
      if (contentTypeId == null) return _fallbackToLocal(course);

      await ApiClient.addToCart(
        cartId: _cartId!,
        contentTypeId: contentTypeId,
        objectId: numericId,
        trainingType: modelName,
      );

      await _fetchCart();
      return true;
    } catch (e) {
      debugPrint('[CartService] Add course error: $e');
      return _fallbackToLocal(course);
    }
  }

  /// Degrade gracefully: add item to local state when API is unavailable
  bool _fallbackToLocal(Course course) {
    if (_courses.any((c) => c.id == course.id)) return false;
    _courses.add(course);
    _saveLocalCart();
    _notifyUpdate();
    return true;
  }

  /// Persist guest/offline cart to SharedPreferences
  Future<void> _saveLocalCart() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final jsonList = _courses
          .map((c) => jsonEncode({
                'id': c.id,
                'title': c.title,
                'external_id': c.externalId,
                'feature_image_url': c.featureImageUrl,
                'price': c.price,
                'local_price': c.localPrice,
                'local_currency': c.localCurrency,
                'course_type': c.courseType,
                'description': c.description,
              }))
          .toList();
      await prefs.setStringList('guest_cart_courses', jsonList);
    } catch (e) {
      debugPrint('[CartService] Save local cart error: $e');
    }
  }

  /// Load guest/offline cart from SharedPreferences
  Future<void> _loadLocalCart() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final jsonList = prefs.getStringList('guest_cart_courses') ?? [];
      _courses.clear();
      for (final s in jsonList) {
        try {
          _courses.add(
              Course.fromJson(jsonDecode(s) as Map<String, dynamic>));
        } catch (_) {}
      }
      _notifyUpdate();
    } catch (e) {
      debugPrint('[CartService] Load local cart error: $e');
    }
  }

  /// Remove a course from cart
  Future<bool> removeCourse(String courseId) async {
    // Try both course types to find the item
    int? itemId = _cartItemIds[_getTypeKey('course', courseId)];
    if (itemId == null)
      itemId = _cartItemIds[_getTypeKey('aicertscourse', courseId)];

    if (itemId == null) return false;

    try {
      await ApiClient.removeFromCart(_cartId!, itemId);
      await _fetchCart();
      return true;
    } catch (e) {
      debugPrint('[CartService] Remove course error: $e');
      return false;
    }
  }

  /// Check if a course is in cart
  bool hasCourse(String courseId) {
    return _courses.any((c) => c.id == courseId);
  }

  /// Add a learnership to cart
  Future<bool> addLearnership(Learnership learnership) async {
    if (_learnerships.any((l) => l.id == learnership.id)) return false;

    try {
      await _ensureInitialized();
      if (_cartId == null) return false;

      final contentTypeId = _contentTypes['learnershipprogramme'];
      if (contentTypeId == null) return false;

      await ApiClient.addToCart(
        cartId: _cartId!,
        contentTypeId: contentTypeId,
        objectId: learnership.id,
        trainingType: 'learnership',
      );

      await _fetchCart();
      return true;
    } catch (e) {
      debugPrint('[CartService] Add learnership error: $e');
      return false;
    }
  }

  /// Remove a learnership from cart
  Future<bool> removeLearnership(int learnershipId) async {
    final itemId =
        _cartItemIds[_getTypeKey('learnership', learnershipId.toString())];
    if (itemId == null) return false;

    try {
      await ApiClient.removeFromCart(_cartId!, itemId);
      await _fetchCart();
      return true;
    } catch (e) {
      debugPrint('[CartService] Remove learnership error: $e');
      return false;
    }
  }

  /// Check if a learnership is in cart
  bool hasLearnership(int learnershipId) {
    return _learnerships.any((l) => l.id == learnershipId);
  }

  /// Add a masterclass to cart
  Future<bool> addMasterclass(
      String id, Map<String, dynamic> masterclassData) async {
    if (_masterclasses.containsKey(id)) return false;

    try {
      await _ensureInitialized();
      if (_cartId == null) return false;

      final contentTypeId = _contentTypes['masterclass'];
      if (contentTypeId == null) return false;

      await ApiClient.addToCart(
        cartId: _cartId!,
        contentTypeId: contentTypeId,
        objectId: int.parse(id),
        trainingType: 'masterclass',
      );

      await _fetchCart();
      return true;
    } catch (e) {
      debugPrint('[CartService] Add masterclass error: $e');
      return false;
    }
  }

  /// Remove a masterclass from cart
  Future<bool> removeMasterclass(String id) async {
    final itemId = _cartItemIds[_getTypeKey('masterclass', id)];
    if (itemId == null) return false;

    try {
      await ApiClient.removeFromCart(_cartId!, itemId);
      await _fetchCart();
      return true;
    } catch (e) {
      debugPrint('[CartService] Remove masterclass error: $e');
      return false;
    }
  }

  /// Check if a masterclass is in cart
  bool hasMasterclass(String id) {
    return _masterclasses.containsKey(id);
  }

  /// Add industry training to cart
  Future<bool> addIndustryTraining(
      String id, Map<String, dynamic> trainingData) async {
    if (_industryTraining.containsKey(id)) return false;

    try {
      await _ensureInitialized();
      if (_cartId == null) return false;

      final contentTypeId =
          _contentTypes['offering']; // 'offering' for industry training
      if (contentTypeId == null) return false;

      await ApiClient.addToCart(
        cartId: _cartId!,
        contentTypeId: contentTypeId,
        objectId: int.parse(id),
        trainingType: 'industry_training',
      );

      await _fetchCart();
      return true;
    } catch (e) {
      debugPrint('[CartService] Add industry training error: $e');
      return false;
    }
  }

  /// Remove industry training from cart
  Future<bool> removeIndustryTraining(String id) async {
    final itemId = _cartItemIds[_getTypeKey('industry_training', id)];
    // Try 'offering' as fallback key just in case
    if (itemId == null && _cartItemIds.containsKey('offering_$id')) {
      // ...
    }

    if (itemId == null) return false;

    try {
      await ApiClient.removeFromCart(_cartId!, itemId);
      await _fetchCart();
      return true;
    } catch (e) {
      debugPrint('[CartService] Remove industry training error: $e');
      return false;
    }
  }

  /// Check if industry training is in cart
  bool hasIndustryTraining(String id) {
    return _industryTraining.containsKey(id);
  }

  /// Clear all items from cart
  Future<void> clearCart() async {
    if (_cartId == null) return;
    try {
      await ApiClient.clearCart(_cartId!);
      await _fetchCart(); // confirm clear
    } catch (e) {
      debugPrint('[CartService] Clear cart error: $e');
    }
  }

  /// Proceed to checkout
  Future<Map<String, dynamic>?> checkout(
      {bool usePreviousDetails = false, bool isCorporate = false}) async {
    if (_cartId == null) return null;
    try {
      return await ApiClient.checkoutCart(
        cartId: _cartId!,
        usePreviousDetails: usePreviousDetails,
        isCorporate: isCorporate,
      );
    } catch (e) {
      debugPrint('[CartService] Checkout error: $e');
      return null;
    }
  }

  /// Calculate total in the user's detected local currency.
  /// - Items with a backend-supplied [localPrice] are taken as-is (already
  ///   localised by the server).
  /// - Items with only a USD [price] are converted via [CurrencyService] so
  ///   the sum is always in a single, consistent currency.
  double calculateTotal() {
    final cs = CurrencyService.instance;
    double total = 0.0;

    for (var course in _courses) {
      if (course.localPrice != null && course.localPrice!.isNotEmpty) {
        total += double.tryParse(course.localPrice!) ?? 0.0;
      } else {
        total += cs.convertFromUSD(course.price ?? 0.0);
      }
    }

    for (var item in _learnerships) {
      total += cs.convertFromUSD(item.price ?? 0.0);
    }

    for (var item in _masterclasses.values) {
      total += cs.convertFromUSD((item['price'] as num?)?.toDouble() ?? 0.0);
    }

    for (var item in _industryTraining.values) {
      total += cs.convertFromUSD((item['price'] as num?)?.toDouble() ?? 0.0);
    }

    return total;
  }

  /// The active display currency — always driven by [CurrencyService] so it
  /// stays consistent with the detected user locale even for guest carts.
  String getCurrency() => CurrencyService.instance.userCurrency;

  /// Notify listeners of cart updates
  void _notifyUpdate() {
    _cartCountController.add(itemCount);
    _cartUpdatedController.add(null);
  }

  /// Dispose resources
  void dispose() {
    _cartCountController.close();
    _cartUpdatedController.close();
  }
}

/// Global cart service instance
final cartService = CartService();
