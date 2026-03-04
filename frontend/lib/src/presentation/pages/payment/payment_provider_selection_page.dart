// lib/src/presentation/pages/payment/payment_provider_selection_page.dart

import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';
import '../../../core/api/api_client.dart';
import '../../../core/config/payment_config.dart';
import '../../../core/config/payment_sandbox_data.dart';
import 'payment_result_pages.dart';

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
        insetPadding: const EdgeInsets.all(16),
        child: ClipRRect(
          borderRadius: BorderRadius.circular(16),
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 600, maxHeight: 800),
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
  bool _showCashSuccess = false;
  String? _cashSuccessReference;
  String? _cashExpiresAt;
  Timer? _statusTimer;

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

  Future<void> _loadProviders() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      // Pass country/currency/amount as hints — the backend auto-detects
      // country from IP if not provided
      final response = await ApiClient.getAvailablePaymentProviders(
        country: widget.country.isNotEmpty ? widget.country : '',
        amount: widget.amount,
        currency: widget.currency.isNotEmpty ? widget.currency : '',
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

    // Cash / Manual payment handling
    if (_selectedProviderCode == 'cash' ||
        _selectedMethod!.toLowerCase().contains('cash') ||
        _selectedMethod!.toLowerCase().contains('transfer') ||
        _selectedMethod!.toLowerCase().contains('bank')) {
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
    // Show commitment dialog FIRST — no backend calls until user confirms
    final trainingTitle =
        widget.paymentMetadata?['training_title'] as String? ?? 'Training Program';

    final confirmed = await showDialog<bool>(
      context: context,
      barrierDismissible: false,
      builder: (context) => AlertDialog(
        title: const Row(
          children: [
            Icon(Icons.warning_amber_rounded, color: Colors.orange, size: 28),
            SizedBox(width: 12),
            Expanded(child: Text('Cash Payment – IMPORTANT')),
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
                style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
              ),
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
                  '✓ A payment reference will be generated for you after confirmation. Your seat is secured ONLY after payment is verified by our admin team.',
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

    if (confirmed != true || !mounted) return;

    // User confirmed — NOW create provisional enrollment record
    setState(() => _isProcessing = true);

    try {
      final provisional = await ApiClient.createProvisionalEnrollment(
        programId: widget.programId,
        type: widget.programType,
        userData: widget.enrollmentPayload ?? {},
        method: _selectedMethod ?? 'cash',
        amount: widget.amount,
      );

      if (mounted) {
        setState(() {
          _cashSuccessReference =
              provisional['reference_code'] as String? ??
              provisional['reference'] as String? ??
              widget.reference;
          _cashExpiresAt = provisional['expires_at'] as String?;
          _showCashSuccess = true;
        });
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Failed to register cash enrollment: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    } finally {
      if (mounted) setState(() => _isProcessing = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_showCashSuccess) {
      return _buildCashSuccessWidget();
    }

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
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  const Text('Amount to Pay:', style: TextStyle(fontSize: 16)),
                  Text(
                    '${widget.currency} ${widget.amount.toStringAsFixed(2)}',
                    style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                        color: colorScheme.primary),
                  ),
                ],
              ),
            ),
          ),
          if (!PaymentConfig.isProduction)
            _buildSandboxHelper(theme, colorScheme),
          const SizedBox(height: 24),
          Text(
            'Select Payment Provider',
            style: theme.textTheme.titleLarge
                ?.copyWith(fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 16),
          if (_providers.isEmpty)
            const Center(
                child: Text('No payment options available at this time'))
          else
            ..._providers
                .map((provider) =>
                    _buildProviderCard(provider, theme, colorScheme))
                .toList(),
        ],
      ),
      bottomNavigationBar: _buildBottomBar(colorScheme),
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

  Widget _buildCashSuccessWidget() {
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const SizedBox(height: 32),
              const Icon(Icons.check_circle_outline,
                  color: Colors.green, size: 80),
              const SizedBox(height: 24),
              const Text(
                'Cash Payment Registered',
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 8),
              Text(
                'Your intent to pay has been recorded. Please visit our office to complete payment.',
                textAlign: TextAlign.center,
                style: TextStyle(color: Colors.grey[600], fontSize: 14),
              ),
              const SizedBox(height: 32),
              if (_cashSuccessReference != null)
                Container(
                  padding: const EdgeInsets.all(20),
                  decoration: BoxDecoration(
                    color: Colors.blue.withValues(alpha: 0.08),
                    border: Border.all(
                        color: Colors.blue.withValues(alpha: 0.3), width: 1.5),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Column(
                    children: [
                      const Text(
                        'Your Payment Reference',
                        style: TextStyle(fontSize: 13, color: Colors.grey),
                      ),
                      const SizedBox(height: 12),
                      SelectableText(
                        _cashSuccessReference!,
                        style: const TextStyle(
                          fontWeight: FontWeight.w900,
                          fontSize: 24,
                          color: Colors.blue,
                          letterSpacing: 2,
                        ),
                        textAlign: TextAlign.center,
                      ),
                      const SizedBox(height: 8),
                      const Text(
                        'Quote this reference when making payment',
                        style: TextStyle(fontSize: 12, color: Colors.grey),
                        textAlign: TextAlign.center,
                      ),
                    ],
                  ),
                ),
              if (_cashExpiresAt != null) ...[
                const SizedBox(height: 16),
                Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    color: Colors.orange.withValues(alpha: 0.08),
                    border: Border.all(
                        color: Colors.orange.withValues(alpha: 0.4), width: 1),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Icon(Icons.access_time,
                          color: Colors.orange, size: 20),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Text(
                              'Payment Deadline',
                              style: TextStyle(
                                  fontWeight: FontWeight.bold, fontSize: 13),
                            ),
                            const SizedBox(height: 4),
                            Text(
                              _cashExpiresAt!,
                              style: const TextStyle(
                                color: Colors.orange,
                                fontWeight: FontWeight.w700,
                                fontSize: 15,
                              ),
                            ),
                            const SizedBox(height: 4),
                            const Text(
                              '7 working days or before training commencement (whichever is earlier)',
                              style: TextStyle(
                                  fontSize: 11, fontStyle: FontStyle.italic),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ],
              const SizedBox(height: 24),
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.grey.withValues(alpha: 0.05),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(
                      color: Colors.grey.withValues(alpha: 0.2), width: 1),
                ),
                child: const Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Payment Instructions',
                      style: TextStyle(fontWeight: FontWeight.bold),
                    ),
                    SizedBox(height: 8),
                    Text('• Visit Hosi Training Centre - Pretoria CBD'),
                    Text('• Bring ID/Passport and your payment reference'),
                    Text('• Cash or bank transfer accepted'),
                    Text('• Request a receipt to confirm payment'),
                  ],
                ),
              ),
              const SizedBox(height: 32),
              FilledButton.icon(
                onPressed: () => Navigator.pop(context),
                icon: const Icon(Icons.check),
                label: const Text('Done', style: TextStyle(fontSize: 16)),
                style: FilledButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
              ),
            ],
          ),
        ),
      ),
    );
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
