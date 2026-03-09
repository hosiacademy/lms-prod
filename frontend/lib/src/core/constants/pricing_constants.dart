// pricing_constants.dart
// Centralized pricing model for all courses and training programs
// All prices in USD - will be converted to local currency for display

/// Pricing constants in USD
class PricingConstants {
  // Masterclass pricing based on stream type and attendance mode
  static const double masterclassTechnicalPhysical = 1100.0;
  static const double masterclassTechnicalOnline = 700.0;
  static const double masterclassProfessionalPhysical = 700.0;
  static const double masterclassProfessionalOnline = 500.0;

  // AICERTS course pricing based on stream type
  static const double aicertsTechnical = 420.0;
  static const double aicertsProfessional = 250.0;

  /// Get masterclass price based on stream type and attendance mode
  static double getMasterclassPrice({
    required String streamType,
    required bool isOnline,
  }) {
    final isTechnical = streamType.toLowerCase() == 'technical';
    
    if (isTechnical) {
      return isOnline ? masterclassTechnicalOnline : masterclassTechnicalPhysical;
    } else {
      return isOnline ? masterclassProfessionalOnline : masterclassProfessionalPhysical;
    }
  }

  /// Get AICERTS course price based on stream type
  static double getAICertsPrice({
    required String streamType,
  }) {
    final isTechnical = streamType.toLowerCase() == 'technical';
    return isTechnical ? aicertsTechnical : aicertsProfessional;
  }

  /// Check if a currency code is USD or USD-pegged
  static bool isUSDBasedCurrency(String currencyCode) {
    final upper = currencyCode.toUpperCase();
    // These currencies are USD-pegged or equivalent
    return upper == 'USD' || upper == 'ZWL' || upper == 'USDC';
  }
}
