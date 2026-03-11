// lib/src/presentation/pages/payment/payment_provider_selection_page.dart

import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';
import '../../../core/api/api_client.dart';
import '../../../core/config/payment_config.dart';
import '../../../core/config/payment_sandbox_data.dart';
import 'payment_result_pages.dart';
import 'cash_payment_instructions_page.dart';

class PaymentProviderSelectionPage extends StatefulWidget {
  final String reference; // from initiatePayment
  final double amount;
  final String currency;
  final String country;
  final String programId;
  final String programType;
  final Map<String, dynamic>?
      paymentMetadata; // Minimal data for payment intent
  final Map<String, dynamic>? enrollmentPayload; // Full data for finalization
  final bool isDialog;

  const PaymentProviderSelectionPage({
    super.key,
    required this.reference,
    required this.amount,
    required this.currency,
    required this.country,
    required this.programId,
    required this.programType,
    this.paymentMetadata,
    this.enrollmentPayload,
    this.isDialog = false,
  });

  static Future<void> show(
    BuildContext context, {
    required String reference,
    required double amount,
    required String currency,
    required String country,
    required String programId,
    required String programType,
    Map<String, dynamic>? paymentMetadata,
    Map<String, dynamic>? enrollmentPayload,
  }) {
    return showDialog(
      context: context,
      barrierDismissible: false,
      builder: (context) => Dialog(
        backgroundColor: Colors.transparent,
        insetPadding: const EdgeInsets.all(10), // Reduced from 16 for wider modal
        child: ClipRRect(
          borderRadius: BorderRadius.circular(16),
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 720, maxHeight: 800), // 20% wider: 600 → 720
            child: PaymentProviderSelectionPage(
              reference: reference,
              amount: amount,
              currency: currency,
              country: country,
              programId: programId,
              programType: programType,
              paymentMetadata: paymentMetadata,
              enrollmentPayload: enrollmentPayload,
              isDialog: true,
            ),
          ),
        ),
      ),
    );
  }

  @override
  State<PaymentProviderSelectionPage> createState() =>
      _PaymentProviderSelectionPageState();
}

class _PaymentProviderSelectionPageState
    extends State<PaymentProviderSelectionPage> {
  bool _isLoading = true;
  bool _isProcessing = false;
  List<Map<String, dynamic>> _providers = [];
  String? _selectedProviderCode;
  String? _selectedMethod;
  String? _error;
  String? _paymentUrl;
  bool _showSuccess = false;
  Timer? _statusTimer;
  String? _selectedPaymentCategory; // 'card', 'mobile_money', 'eft', 'qr', 'cash'

  @override
  void dispose() {
    _statusTimer?.cancel();
    super.dispose();
  }

  @override
  void initState() {
    super.initState();
    _loadProviders();
  }

  // ✅ Fetch providers for selected payment category
  Future<void> _loadProvidersForCategory(String category) async {
    setState(() {
      _selectedPaymentCategory = category;
      _isLoading = true;
    });

    try {
      final response = await ApiClient.get(
        '/api/v1/payments/providers-by-category/',
        queryParameters: {
          'country': widget.country.isNotEmpty ? widget.country : null,
          'category': category,
          'amount': widget.amount,
          'currency': widget.currency.isNotEmpty ? widget.currency : null,
        },
      );

      final providers = List<Map<String, dynamic>>.from(
          response.data['providers'] ?? []);

      setState(() {
        _providers = providers;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _error = 'Failed to load payment options: $e';
        _isLoading = false;
      });
    }
  }

  Future<void> _loadProviders() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      // Pass country/currency/amount as hints — the backend auto-detects
      // country from IP if not provided
      final response = await ApiClient.getAvailablePaymentProviders(
        country: widget.country.isNotEmpty ? widget.country : null,
        amount: widget.amount,
        currency: widget.currency.isNotEmpty ? widget.currency : null,
      );

      final detectedCountry =
          response['detected_country'] as String? ?? widget.country;
      final providers = List<Map<String, dynamic>>.from(
          response['available_providers'] ?? []);

      // Only add Cash option for applicable African countries
      const cashCountries = ['ZA', 'ZW', 'KE', 'NG', 'GH', 'UG', 'TZ'];
      if (cashCountries.contains(detectedCountry.toUpperCase())) {
        providers.add({
          'code': 'cash',
          'name': 'Cash / In-Person Payment',
          'methods': ['cash', 'bank_transfer'],
          'fees': {'percentage': 0, 'fixed': 0},
        });
      }

      setState(() {
        _providers = providers;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _error = 'Failed to load payment options: $e';
        _isLoading = false;
      });
    }
  }

  Future<void> _initiatePayment() async {
    if (_selectedProviderCode == null || _selectedMethod == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Please select a provider and payment method'),
          backgroundColor: Colors.orange,
        ),
      );
      return;
    }

    // ✅ FIXED: Only trigger cash payment for EXPLICIT 'cash' provider or 'cash' method
    // Bank transfer and EFT should NOT go to cash payment
    if (_selectedProviderCode == 'cash' || 
        (_selectedMethod != null && _selectedMethod!.toLowerCase().trim() == 'cash')) {
      await _handleCashPayment();
      return;
    }

    setState(() => _isProcessing = true);

    try {
      final result = await ApiClient.initiatePayment(
        programId: widget.programId,
        type: widget.programType,
        amount: widget.amount,
        currency: widget.currency,
        country: widget.country,
        orderId: widget.reference,
        provider: _selectedProviderCode!,
        metadata: widget.paymentMetadata ?? {},
      );

      final checkoutUrl = result['payment_url'] as String?;

      if (checkoutUrl != null && checkoutUrl.isNotEmpty) {
        // Redirect flow → open WebView
        setState(() {
          _paymentUrl = checkoutUrl;
          _isProcessing = false;
          _launchPaymentUrl(checkoutUrl);
        });
      } else {
        throw Exception('No valid payment URL received');
      }
    } catch (e) {
      setState(() => _isProcessing = false);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Payment initiation failed: $e'),
          backgroundColor: Colors.red,
        ),
      );
    }
  }

  Future<void> _handleCashPayment() async {
    setState(() => _isProcessing = true);

    try {
      // First, show the comprehensive cash payment instructions
      final confirmed = await CashPaymentInstructionsPage.show(
        context,
        enrollmentType: widget.programType,
        programId: widget.programId,
        programTitle: widget.paymentMetadata?['program_title'] as String? ?? 'Selected Programme',
        reference: widget.reference,
        amount: widget.amount,
        currency: widget.currency,
      );

      if (!mounted) return;

      // If user confirmed they'll visit the office, create provisional enrollment
      if (confirmed == true) {
        final provisional = await ApiClient.createProvisionalEnrollment(
          programId: widget.programId,
          type: widget.programType,
          userData: widget.enrollmentPayload ?? {},
          method: _selectedMethod ?? 'cash',
          amount: widget.amount,
        );

        final reference = provisional['reference'] as String?;
        final expiresAt = provisional['expires_at'] as String?;

        if (!mounted) return;

        final trainingTitle =
            provisional['training_title'] as String? ?? 'Training Program';
        final trainingDate = provisional['training_date'] as String?;

        // Show success dialog with reference details
        final completed = await showDialog<bool>(
          context: context,
          barrierDismissible: false,
          builder: (context) => AlertDialog(
            title: Row(
              children: [
                Icon(Icons.check_circle, color: Colors.green, size: 28),
                const SizedBox(width: 12),
                const Expanded(child: Text('Payment Reference Generated')),
              ],
            ),
            content: SingleChildScrollView(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: Colors.red.withValues(alpha: 0.1),
                    border: Border.all(color: Colors.red, width: 2),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: const Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        '⚠️ SEAT NOT SECURED UNTIL PAYMENT',
                        style: TextStyle(
                          fontWeight: FontWeight.w900,
                          color: Colors.red,
                          fontSize: 13,
                        ),
                      ),
                      SizedBox(height: 8),
                      Text(
                        'Your seat is NOT reserved. Seats are allocated on a first-come-first-served basis AFTER payment is received.',
                        style: TextStyle(
                          fontWeight: FontWeight.w600,
                          color: Colors.red,
                          fontSize: 12,
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 16),
                Text(
                  'Training: $trainingTitle',
                  style: const TextStyle(
                      fontWeight: FontWeight.bold, fontSize: 14),
                ),
                if (trainingDate != null) ...[
                  const SizedBox(height: 4),
                  Text('Date: $trainingDate',
                      style: const TextStyle(fontWeight: FontWeight.w600)),
                ],
                const SizedBox(height: 16),
                if (reference != null)
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.blue.withValues(alpha: 0.1),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text('Payment Reference:',
                            style: TextStyle(fontSize: 12, color: Colors.grey)),
                        const SizedBox(height: 4),
                        SelectableText(
                          reference,
                          style: const TextStyle(
                            fontWeight: FontWeight.w900,
                            fontSize: 18,
                            color: Colors.blue,
                          ),
                        ),
                        const SizedBox(height: 4),
                        const Text(
                          'Quote this reference when making payment',
                          style: TextStyle(fontSize: 11, color: Colors.grey),
                        ),
                      ],
                    ),
                  ),
                if (expiresAt != null) ...[
                  const SizedBox(height: 12),
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.orange.withValues(alpha: 0.1),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Row(
                          children: [
                            Icon(Icons.access_time,
                                size: 16, color: Colors.orange),
                            SizedBox(width: 8),
                            Text(
                              'Payment Deadline:',
                              style: TextStyle(fontWeight: FontWeight.bold),
                            ),
                          ],
                        ),
                        const SizedBox(height: 4),
                        Text(
                          expiresAt,
                          style: const TextStyle(
                            fontWeight: FontWeight.w700,
                            color: Colors.orange,
                          ),
                        ),
                        const SizedBox(height: 4),
                        const Text(
                          '7 working days OR before training commencement date (whichever is earlier)',
                          style: TextStyle(
                              fontSize: 11, fontStyle: FontStyle.italic),
                        ),
                      ],
                    ),
                  ),
                ],
                const SizedBox(height: 16),
                const Text(
                  'Payment Instructions:',
                  style: TextStyle(fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 8),
                const Text('• Visit Hosi Training Centre - Pretoria CBD'),
                const Text('• Bring ID/Passport and payment reference'),
                const Text('• Cash or bank transfer accepted'),
                const Text('• Request receipt for payment confirmation'),
                const SizedBox(height: 16),
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: Colors.green.withValues(alpha: 0.1),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: const Text(
                    '✓ Your enrollment will be confirmed and seat secured ONLY after payment is verified by our admin team.',
                    style: TextStyle(
                      color: Colors.green,
                      fontWeight: FontWeight.w600,
                      fontSize: 12,
                    ),
                  ),
                ),
              ],
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: const Text('Cancel'),
            ),
            ElevatedButton(
              onPressed: () => Navigator.pop(context, true),
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.orange,
                foregroundColor: Colors.white,
              ),
              child: const Text('I Understand'),
            ),
          ],
        ),
      );

      if (completed == true && mounted) {
        setState(() {
          _showSuccess = true;
          // For cash, we update the reference to the one returned (if any) or keep existing
          // But typically reference is updated before calling this?
          // Actually _handleCashPayment response has 'reference'. We should use it?
          // The widget.reference is final. Safe to just use it if unchanged,
          // or we can pass a new reference to PaymentSuccessPage if we had it.
          // For now, let's stick to simple state switch.
        });
      }
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
              content: Text('Failed to reserve enrollment: $e'),
              backgroundColor: Colors.red),
        );
      }
    } finally {
      if (mounted) setState(() => _isProcessing = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_showSuccess) {
      return PaymentSuccessPage(
        reference: widget.reference,
        programType: widget.programType,
        programId: int.tryParse(widget.programId) ?? 0,
        amount: widget.amount,
        currency: widget.currency,
        metadata: widget.enrollmentPayload,
      );
    }

    final theme = Theme.of(context);
    final colorScheme = theme.colorScheme;

    if (_isLoading) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }

    if (_error != null) {
      return Scaffold(
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(Icons.error_outline, size: 64, color: Colors.red),
                const SizedBox(height: 16),
                Text(_error!, textAlign: TextAlign.center),
                const SizedBox(height: 24),
                FilledButton.icon(
                  onPressed: _loadProviders,
                  icon: const Icon(Icons.refresh),
                  label: const Text('Retry'),
                ),
                if (widget.isDialog) ...[
                  const SizedBox(height: 16),
                  TextButton(
                    onPressed: () => Navigator.pop(context),
                    child: const Text('Close'),
                  ),
                ],
              ],
            ),
          ),
        ),
      );
    }

    return Scaffold(
      appBar: widget.isDialog
          ? AppBar(
              title: const Text('Select Payment Method'),
              elevation: 0,
              automaticallyImplyLeading: false,
              actions: [
                IconButton(
                  icon: const Icon(Icons.close),
                  onPressed: () => Navigator.pop(context),
                ),
              ],
            )
          : AppBar(
              title: const Text('Select Payment Method'),
              elevation: 0,
            ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          // ✅ Amount Display - Clear and Prominent
          Card(
            color: colorScheme.primaryContainer,
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                children: [
                  Text(
                    'Pay Amount:',
                    style: TextStyle(
                      fontSize: 14,
                      color: colorScheme.onPrimaryContainer,
                      fontWeight: FontWeight.w500,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    '${widget.currency} ${widget.amount.toStringAsFixed(2)}',
                    style: TextStyle(
                      fontSize: 32,
                      fontWeight: FontWeight.bold,
                      color: colorScheme.primary,
                    ),
                  ),
                ],
              ),
            ),
          ),

          if (!PaymentConfig.isProduction)
            _buildSandboxHelper(theme, colorScheme),

          const SizedBox(height: 24),

          // ✅ 5 Horizontal Payment Category Buttons
          _buildPaymentCategoryBar(theme, colorScheme),

          const SizedBox(height: 24),

          // ✅ Providers for selected category
          _buildProvidersForSelectedCategory(theme, colorScheme),
        ],
      ),
      bottomNavigationBar: _buildBottomBar(colorScheme),
    );
  }

  // ✅ Horizontal bar with 5 payment category buttons
  Widget _buildPaymentCategoryBar(ThemeData theme, ColorScheme colorScheme) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Select Payment Type:',
          style: theme.textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 12),
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            _buildCategoryButton(
              theme: theme,
              icon: Icons.credit_card,
              label: 'Card Payment',
              category: 'card',
              isSelected: _selectedPaymentCategory == 'card',
              onTap: () => _loadProvidersForCategory('card'),
              colorScheme: colorScheme,
            ),
            _buildCategoryButton(
              theme: theme,
              icon: Icons.phone_android,
              label: 'Mobile Money',
              category: 'mobile_money',
              isSelected: _selectedPaymentCategory == 'mobile_money',
              onTap: () => _loadProvidersForCategory('mobile_money'),
              colorScheme: colorScheme,
            ),
            _buildCategoryButton(
              theme: theme,
              icon: Icons.account_balance,
              label: 'EFT / Bank',
              category: 'eft',
              isSelected: _selectedPaymentCategory == 'eft',
              onTap: () => _loadProvidersForCategory('eft'),
              colorScheme: colorScheme,
            ),
            _buildCategoryButton(
              theme: theme,
              icon: Icons.qr_code,
              label: 'QR Code',
              category: 'qr',
              isSelected: _selectedPaymentCategory == 'qr',
              onTap: () => _loadProvidersForCategory('qr'),
              colorScheme: colorScheme,
            ),
            _buildCategoryButton(
              theme: theme,
              icon: Icons.store,
              label: 'In-Person Payment',
              category: 'cash',
              isSelected: _selectedPaymentCategory == 'cash',
              onTap: () => _loadProvidersForCategory('cash'),
              colorScheme: colorScheme,
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildCategoryButton({
    required ThemeData theme,
    required IconData icon,
    required String label,
    required String category,
    required bool isSelected,
    required VoidCallback onTap,
    required ColorScheme colorScheme,
  }) {
    return Expanded(
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(12),
        child: Container(
          margin: const EdgeInsets.symmetric(horizontal: 4),
          padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 8),
          decoration: BoxDecoration(
            color: isSelected ? colorScheme.primary : colorScheme.surface,
            borderRadius: BorderRadius.circular(12),
            border: Border.all(
              color: isSelected ? colorScheme.primary : colorScheme.outline,
              width: isSelected ? 2 : 1,
            ),
            boxShadow: isSelected
                ? [
                    BoxShadow(
                      color: colorScheme.primary.withOpacity(0.3),
                      blurRadius: 8,
                      offset: const Offset(0, 2),
                    ),
                  ]
                : null,
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(
                icon,
                color: isSelected ? colorScheme.onPrimary : colorScheme.onSurface,
                size: 28,
              ),
              const SizedBox(height: 6),
              Text(
                label,
                textAlign: TextAlign.center,
                style: theme.textTheme.bodySmall?.copyWith(
                color: isSelected ? colorScheme.onPrimary : colorScheme.onSurface,
                fontWeight: isSelected ? FontWeight.bold : FontWeight.normal,
                fontSize: 11,
              ),
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildProvidersForSelectedCategory(ThemeData theme, ColorScheme colorScheme) {
    if (_selectedPaymentCategory == null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Column(
            children: [
              Icon(
                Icons.touch_app_outlined,
                size: 64,
                color: colorScheme.outline,
              ),
              const SizedBox(height: 16),
              Text(
                'Select a payment type above to see available providers',
                textAlign: TextAlign.center,
                style: theme.textTheme.bodyLarge?.copyWith(
                  color: colorScheme.outline,
                ),
              ),
            ],
          ),
        ),
      );
    }

    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_error != null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Column(
            children: [
              Icon(
                Icons.error_outline,
                size: 48,
                color: Colors.orange.shade700,
              ),
              const SizedBox(height: 16),
              Text(
                _error!,
                textAlign: TextAlign.center,
                style: theme.textTheme.bodyMedium?.copyWith(
                  color: Colors.orange.shade800,
                ),
              ),
            ],
          ),
        ),
      );
    }

    if (_providers.isEmpty) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Column(
            children: [
              Icon(
                Icons.info_outline,
                size: 48,
                color: colorScheme.outline,
              ),
              const SizedBox(height: 16),
              Text(
                'No providers available for this payment type in your region',
                textAlign: TextAlign.center,
                style: theme.textTheme.bodyMedium?.copyWith(
                  color: colorScheme.outline,
                ),
              ),
            ],
          ),
        ),
      );
    }

    // Show providers for selected category
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Available Providers:',
          style: theme.textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 16),
        ..._providers.map((p) => _buildProviderCard(p, theme, colorScheme)),
      ],
    );
  }

  Widget _buildOrganizedPaymentSections(ThemeData theme, ColorScheme colorScheme) {
    if (_providers.isEmpty) {
      return Card(
        color: Colors.orange.shade50,
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            children: [
              Icon(Icons.info_outline, size: 48, color: Colors.orange.shade700),
              const SizedBox(height: 16),
              Text(
                'No payment methods available',
                style: theme.textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.bold,
                  color: Colors.orange.shade900,
                ),
              ),
              const SizedBox(height: 8),
              Text(
                'Please check your internet connection or try again',
                textAlign: TextAlign.center,
                style: theme.textTheme.bodyMedium?.copyWith(
                  color: Colors.orange.shade800,
                ),
              ),
            ],
          ),
        ),
      );
    }

    // ✅ Group providers by category
    final cardProviders = _providers.where((p) => 
      p['category'] == 'aggregator' || 
      p['category'] == 'international' ||
      p['name'].toString().toLowerCase().contains('pay') || 
      p['name'].toString().toLowerCase().contains('flutterwave') ||
      p['name'].toString().toLowerCase().contains('stripe') ||
      p['name'].toString().toLowerCase().contains('yoco') ||
      p['methods']?.contains('card') == true
    ).toList();
    
    final mobileMoneyProviders = _providers.where((p) => 
      p['category'] == 'mobile_money' || 
      p['name'].toString().toLowerCase().contains('mpesa') || 
      p['name'].toString().toLowerCase().contains('ecocash') ||
      p['name'].toString().toLowerCase().contains('mtn') ||
      p['name'].toString().toLowerCase().contains('airtel') ||
      p['name'].toString().toLowerCase().contains('orange')
    ).toList();
    
    final eftProviders = _providers.where((p) => 
      p['category'] == 'bank_api' || 
      p['name'].toString().toLowerCase().contains('bank') ||
      p['name'].toString().toLowerCase().contains('ozow') ||
      p['name'].toString().toLowerCase().contains('eft') ||
      p['methods']?.contains('bank_transfer') == true
    ).toList();
    
    final qrProviders = _providers.where((p) => 
      p['category'] == 'pos_qr' || 
      p['name'].toString().toLowerCase().contains('snap') || 
      p['name'].toString().toLowerCase().contains('zapper') ||
      p['methods']?.contains('qr') == true
    ).toList();
    
    final cashProviders = _providers.where((p) => 
      p['code'] == 'cash'
    ).toList();

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // ✅ Card Payment Section - ALWAYS SHOWN
        _buildSectionHeader(
          theme,
          colorScheme,
          icon: Icons.credit_card,
          title: 'Card Payment (Credit/Debit)',
          subtitle: 'Visa, Mastercard, American Express',
        ),
        if (cardProviders.isNotEmpty)
          ...cardProviders.map((p) => _buildProviderCard(p, theme, colorScheme))
        else
          _buildGenericCardOption(theme, colorScheme),
        const SizedBox(height: 24),
        
        // ✅ Mobile Money Section (if available)
        if (mobileMoneyProviders.isNotEmpty) ...[
          _buildSectionHeader(
            theme,
            colorScheme,
            icon: Icons.phone_android,
            title: 'Mobile Money',
            subtitle: 'M-Pesa, EcoCash, MTN MoMo, etc.',
          ),
          ...mobileMoneyProviders.map((p) => _buildProviderCard(p, theme, colorScheme)),
          const SizedBox(height: 24),
        ],
        
        // ✅ EFT/Bank Transfer Section (if available)
        if (eftProviders.isNotEmpty) ...[
          _buildSectionHeader(
            theme,
            colorScheme,
            icon: Icons.account_balance,
            title: 'Bank Transfer / EFT',
            subtitle: 'Instant Electronic Funds Transfer',
          ),
          ...eftProviders.map((p) => _buildProviderCard(p, theme, colorScheme)),
          const SizedBox(height: 24),
        ],
        
        // ✅ QR Code Section (if available)
        if (qrProviders.isNotEmpty) ...[
          _buildSectionHeader(
            theme,
            colorScheme,
            icon: Icons.qr_code,
            title: 'QR Code Payment',
            subtitle: 'SnapScan, Zapper',
          ),
          ...qrProviders.map((p) => _buildProviderCard(p, theme, colorScheme)),
          const SizedBox(height: 24),
        ],
        
        // ✅ Cash Payment Section (if available)
        if (cashProviders.isNotEmpty) ...[
          _buildSectionHeader(
            theme,
            colorScheme,
            icon: Icons.money,
            title: 'Cash / In-Person Payment',
            subtitle: 'Pay at office or authorized agent',
          ),
          ...cashProviders.map((p) => _buildProviderCard(p, theme, colorScheme)),
        ],
      ],
    );
  }

  Widget _buildSectionHeader(
    ThemeData theme,
    ColorScheme colorScheme, {
    required IconData icon,
    required String title,
    required String subtitle,
  }) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              color: colorScheme.primaryContainer,
              borderRadius: BorderRadius.circular(8),
            ),
            child: Icon(icon, color: colorScheme.onPrimaryContainer),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: colorScheme.primary,
                  ),
                ),
                Text(
                  subtitle,
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: Colors.grey[600],
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildGenericCardOption(ThemeData theme, ColorScheme colorScheme) {
    // ✅ Generic card payment fallback (like Stripe/PayPal)
    final isSelected = _selectedProviderCode == 'generic_card';
    
    return Card(
      margin: const EdgeInsets.only(bottom: 16),
      elevation: isSelected ? 4 : 1,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
        side: BorderSide(
          color: isSelected ? colorScheme.primary : Colors.grey.shade300,
          width: isSelected ? 2 : 1,
        ),
      ),
      child: InkWell(
        onTap: () => setState(() {
          _selectedProviderCode = 'generic_card';
          _selectedMethod = 'card';
        }),
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            children: [
              Row(
                children: [
                  Container(
                    width: 48,
                    height: 48,
                    decoration: BoxDecoration(
                      color: Colors.blue.shade50,
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: const Icon(Icons.credit_card, color: Colors.blue),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Credit/Debit Card',
                          style: theme.textTheme.titleMedium?.copyWith(
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        Text(
                          'Secure international payment',
                          style: theme.textTheme.bodySmall?.copyWith(
                            color: Colors.grey[600],
                          ),
                        ),
                      ],
                    ),
                  ),
                  if (isSelected)
                    Icon(Icons.check_circle, color: colorScheme.primary),
                ],
              ),
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: colorScheme.primaryContainer.withOpacity(0.3),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: colorScheme.primary.withOpacity(0.3)),
                ),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Text(
                      'Pay Amount:',
                      style: theme.textTheme.titleSmall?.copyWith(
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    Text(
                      '${widget.currency} ${widget.amount.toStringAsFixed(2)}',
                      style: theme.textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.bold,
                        color: colorScheme.primary,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildProviderCard(
      Map<String, dynamic> provider, ThemeData theme, ColorScheme colorScheme) {
    final code = provider['code'] as String;
    final name = provider['name'] as String;
    final methods = List<String>.from(provider['methods'] ?? []);
    final fees = provider['fees'] as Map<String, dynamic>?;

    final isSelected = _selectedProviderCode == code;

    return Card(
      margin: const EdgeInsets.only(bottom: 16),
      elevation: isSelected ? 4 : 1,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
        side: BorderSide(
            color: isSelected ? colorScheme.primary : Colors.transparent,
            width: 2),
      ),
      child: InkWell(
        onTap: () => setState(() {
          _selectedProviderCode = code;
          _selectedMethod = null;
        }),
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    width: 48,
                    height: 48,
                    decoration: BoxDecoration(
                      color: colorScheme.primaryContainer,
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Icon(Icons.payment,
                        color: colorScheme.onPrimaryContainer),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(name,
                            style: theme.textTheme.titleMedium
                                ?.copyWith(fontWeight: FontWeight.bold)),
                        if (fees != null)
                          Text(
                            _getFeeText(fees),
                            style: theme.textTheme.bodySmall
                                ?.copyWith(color: Colors.grey[600]),
                          ),
                      ],
                    ),
                  ),
                  if (isSelected)
                    Icon(Icons.check_circle, color: colorScheme.primary),
                ],
              ),
              if (isSelected && methods.isNotEmpty) ...[
                const SizedBox(height: 16),
                const Divider(),
                const SizedBox(height: 8),
                Text('Select Payment Method:',
                    style: theme.textTheme.titleSmall
                        ?.copyWith(fontWeight: FontWeight.bold)),
                const SizedBox(height: 12),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: methods.map((method) {
                    final isMethodSelected = _selectedMethod == method;
                    return ChoiceChip(
                      label: Text(_formatMethodName(method)),
                      selected: isMethodSelected,
                      onSelected: (selected) => setState(
                          () => _selectedMethod = selected ? method : null),
                      avatar: Icon(_getMethodIcon(method), size: 18),
                    );
                  }).toList(),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _launchPaymentUrl(String url) async {
    final uri = Uri.parse(url);
    if (await canLaunchUrl(uri)) {
      await launchUrl(uri, mode: LaunchMode.externalApplication);
      if (mounted) {
        _showVerificationDialog();
        _startPolling();
      }
    } else {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Could not launch payment page')),
        );
      }
    }
  }

  void _startPolling() {
    _statusTimer?.cancel();
    // Poll every 5 seconds
    _statusTimer = Timer.periodic(const Duration(seconds: 5), (timer) async {
      try {
        final verification =
            await ApiClient.verifyPaymentStatus(widget.reference);
        final status = verification['status']?.toString().toLowerCase();

        if (status == 'success' || status == 'successful') {
          timer.cancel();
          if (mounted) {
            // Close the dialog if open
            if (Navigator.canPop(context)) {
              Navigator.pop(context);
            }
            setState(() => _showSuccess = true);
          }
        } else if (status == 'failed') {
          timer.cancel();
          if (mounted) {
            // Close dialog
            if (Navigator.canPop(context)) {
              Navigator.pop(context);
            }
            ScaffoldMessenger.of(context).showSnackBar(
              const SnackBar(
                content: Text('Payment failed. Please try again.'),
                backgroundColor: Colors.red,
              ),
            );
          }
        }
      } catch (e) {
        // Ignore polling errors, just retry next tick
        print('Polling error: $e');
      }
    });

    // Stop polling after 10 minutes
    Timer(const Duration(minutes: 10), () {
      _statusTimer?.cancel();
    });
  }

  void _showVerificationDialog() {
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (context) => AlertDialog(
        title: const Text('Payment in Progress'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const CircularProgressIndicator(),
            const SizedBox(height: 16),
            const Text(
              'Please complete the payment in the browser/app that opened.',
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 16),
            Text(
              'We are verifying your payment status...',
              style: TextStyle(fontSize: 12, color: Colors.grey[600]),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () {
              // Cancel polling if user cancels
              _statusTimer?.cancel();
              Navigator.pop(context);
            },
            child: const Text('Cancel'),
          ),
          FilledButton(
            onPressed: () {
              // Manual check
              _checkPaymentStatus();
            },
            child: const Text('I Have Completed Payment'),
          ),
        ],
      ),
    );
  }

  Future<void> _checkPaymentStatus() async {
    try {
      final verification =
          await ApiClient.verifyPaymentStatus(widget.reference);
      final status = verification['status']?.toString().toLowerCase();

      if (mounted) {
        if (status == 'success' || status == 'successful') {
          _statusTimer?.cancel();
          Navigator.pop(context); // Close dialog
          setState(() => _showSuccess = true);
        } else {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text('Status: ${status ?? "Pending"}. Please wait...'),
              duration: const Duration(seconds: 2),
            ),
          );
        }
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Check failed: $e')),
        );
      }
    }
  }

  Widget _buildBottomBar(ColorScheme colorScheme) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: colorScheme.surface,
        boxShadow: [
          BoxShadow(
              color: Colors.black.withValues(alpha: 0.1),
              blurRadius: 8,
              offset: const Offset(0, -2))
        ],
      ),
      child: SafeArea(
        child: FilledButton(
          onPressed: _isProcessing ||
                  _selectedProviderCode == null ||
                  _selectedMethod == null
              ? null
              : _initiatePayment,
          style: FilledButton.styleFrom(
              padding: const EdgeInsets.symmetric(vertical: 16)),
          child: _isProcessing
              ? const SizedBox(
                  height: 20,
                  width: 20,
                  child: CircularProgressIndicator(
                      strokeWidth: 2, color: Colors.white))
              : const Text('Continue to Payment',
                  style: TextStyle(fontSize: 16)),
        ),
      ),
    );
  }

  String _getFeeText(Map<String, dynamic> fees) {
    final percentage = fees['percentage'] ?? 0;
    final fixed = fees['fixed'] ?? 0.0;
    if (percentage > 0 && fixed > 0)
      return '$percentage% + ${widget.currency} $fixed fee';
    if (percentage > 0) return '$percentage% fee';
    if (fixed > 0) return '${widget.currency} $fixed fee';
    return 'No additional fees';
  }

  IconData _getMethodIcon(String method) {
    final m = method.toLowerCase();
    if (m.contains('card')) return Icons.credit_card;
    if (m.contains('mobile') || m.contains('momo') || m.contains('mpesa'))
      return Icons.phone_android;
    if (m.contains('bank') || m.contains('transfer'))
      return Icons.account_balance;
    if (m.contains('ussd')) return Icons.dialpad;
    if (m.contains('qr')) return Icons.qr_code;
    return Icons.payment;
  }

  String _formatMethodName(String method) {
    return method
        .replaceAll('_', ' ')
        .split(' ')
        .map((w) => w[0].toUpperCase() + w.substring(1))
        .join(' ');
  }

  Widget _buildSandboxHelper(ThemeData theme, ColorScheme colorScheme) {
    return Container(
      margin: const EdgeInsets.only(top: 16),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.orange.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: Colors.orange.withValues(alpha: 0.5)),
      ),
      child: Row(
        children: [
          const Icon(Icons.bug_report, color: Colors.orange),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Sandbox Mode Active',
                  style: TextStyle(
                      fontWeight: FontWeight.bold, color: Colors.orange),
                ),
                Text(
                  'Payments are in test mode.',
                  style: theme.textTheme.bodySmall,
                ),
              ],
            ),
          ),
          TextButton(
            onPressed: _showSandboxDialog,
            child: const Text('Get Test Cards'),
          ),
          const SizedBox(width: 8),
          FilledButton.tonal(
            onPressed: _simulateSuccess,
            style: FilledButton.styleFrom(
              backgroundColor: Colors.green.withValues(alpha: 0.1),
              foregroundColor: Colors.green,
            ),
            child: const Text('Simulate Success'),
          ),
        ],
      ),
    );
  }

  Future<void> _simulateSuccess() async {
    setState(() => _isProcessing = true);
    try {
      // We need the transaction ID (uuid). The widget.reference might be the provider reference.
      // Actually initiatePayment returns the internal transaction.
      // But verifyPaymentStatus also works.

      await ApiClient.simulatePaymentSuccess(widget.reference);

      if (mounted) {
        setState(() {
          _isProcessing = false;
          _showSuccess = true;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() => _isProcessing = false);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
              content: Text('Simulation failed: $e'),
              backgroundColor: Colors.red),
        );
      }
    }
  }

  void _showSandboxDialog() {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Sandbox Test Credentials'),
        content: SizedBox(
          width: double.maxFinite,
          child: DefaultTabController(
            length: 2,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const TabBar(
                  tabs: [
                    Tab(text: 'Cards'),
                    Tab(text: 'Mobile Money'),
                  ],
                ),
                SizedBox(
                  height: 300,
                  child: TabBarView(
                    children: [
                      _buildCredentialList(
                          PaymentSandboxData.testCards['generic']!),
                      _buildCredentialList(
                          PaymentSandboxData.testMobileMoney[widget.country] ??
                              PaymentSandboxData.testMobileMoney['KE']!),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Close'),
          ),
        ],
      ),
    );
  }

  Widget _buildCredentialList(List<SandboxCredential> credentials) {
    if (credentials.isEmpty) {
      return const Center(
          child: Text('No specific credentials for this region.'));
    }
    return ListView.separated(
      padding: const EdgeInsets.all(16),
      itemCount: credentials.length,
      separatorBuilder: (_, __) => const Divider(),
      itemBuilder: (context, index) {
        final cred = credentials[index];
        return ListTile(
          title: Text(cred.type,
              style: const TextStyle(fontWeight: FontWeight.bold)),
          subtitle: Text('${cred.value}\n${cred.details}'),
          isThreeLine: true,
          trailing: IconButton(
            icon: const Icon(Icons.copy),
            onPressed: () {
              Clipboard.setData(ClipboardData(text: cred.value));
              ScaffoldMessenger.of(context).showSnackBar(
                SnackBar(content: Text('Copied ${cred.value}')),
              );
            },
          ),
        );
      },
    );
  }
}
