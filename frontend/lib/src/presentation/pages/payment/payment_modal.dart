// lib/src/presentation/pages/payment/payment_modal.dart
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../../core/api/api_client.dart';
import '../../../core/services/auth_service.dart';

class PaymentModal extends StatefulWidget {
  final double totalAmount;
  final String currency;
  final String enrollmentType;
  final int objectId;
  final VoidCallback onPaymentComplete;

  const PaymentModal({
    super.key,
    required this.totalAmount,
    required this.currency,
    required this.enrollmentType,
    required this.objectId,
    required this.onPaymentComplete,
  });

  @override
  State<PaymentModal> createState() => _PaymentModalState();
}

class _PaymentModalState extends State<PaymentModal> {
  bool _isLoading = true;
  bool _isProcessing = false;
  Map<String, dynamic>? _locationData;
  List<dynamic> _providers = [];
  String? _selectedProvider;
  String? _selectedMethod;

  @override
  void initState() {
    super.initState();
    _fetchAvailableProviders();
  }

  Future<void> _fetchAvailableProviders() async {
    setState(() => _isLoading = true);

    try {
      // Step 1: Detect location from IP
      final locationResponse = await ApiClient.get('/api/v1/payments/detect-location/');
      setState(() => _locationData = locationResponse.data);

      // Step 2: Fetch available providers for detected country
      final providersResponse = await ApiClient.get(
        '/api/v1/payments/providers-list/',
        queryParameters: {
          'country': _locationData!['country_code'],
          'amount': widget.totalAmount.toString(),
          'currency': widget.currency,
        },
      );

      setState(() {
        _providers = providersResponse.data['providers'] ?? [];
        _isLoading = false;
      });
    } catch (e) {
      print('Failed to fetch payment providers: $e');
      setState(() => _isLoading = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Failed to load payment methods: $e')),
        );
      }
    }
  }

  Future<void> _initiatePayment() async {
    if (_selectedProvider == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please select a payment method')),
      );
      return;
    }

    setState(() => _isProcessing = true);

    try {
      final response = await ApiClient.post(
        '/api/v1/payments/initiate/',
        data: {
          'program_id': widget.objectId.toString(),
          'type': widget.enrollmentType,
          'amount': widget.totalAmount,
          'currency': widget.currency,
          'provider': _selectedProvider,
          'payment_method': _selectedMethod,
          'metadata': {
            'country_code': _locationData?['country_code'],
            'detected_currency': _locationData?['currency'],
          },
        },
      );

      if (response.data['success'] == true) {
        // Payment initiated successfully
        if (mounted) {
          _showPaymentInstructions(response.data);
        }
      } else {
        throw Exception(response.data['error'] ?? 'Payment initiation failed');
      }
    } catch (e) {
      print('Payment initiation failed: $e');
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Payment failed: $e')),
        );
      }
    } finally {
      setState(() => _isProcessing = false);
    }
  }

  void _showPaymentInstructions(Map<String, dynamic> paymentData) {
    final provider = _providers.firstWhere(
      (p) => p['code'] == _selectedProvider,
      orElse: () => {'name': 'Payment Provider'},
    );

    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (context) => AlertDialog(
        title: const Text('Payment Instructions'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Provider: ${provider['name']}'),
            const SizedBox(height: 16),
            if (paymentData['payment_url'] != null) ...[
              const Text('Click the button below to complete payment:'),
              const SizedBox(height: 8),
              ElevatedButton(
                onPressed: () {
                  // Open payment URL in browser
                  launchUrl(paymentData['payment_url']);
                },
                child: const Text('Continue to Payment'),
              ),
            ] else if (paymentData['instructions'] != null) ...[
              Text(paymentData['instructions']),
            ] else ...[
              const Text('Please complete the payment process.'),
            ],
            const SizedBox(height: 16),
            Text('Reference: ${paymentData['transaction_id'] ?? 'N/A'}'),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () {
              Navigator.pop(context); // Close instructions
              widget.onPaymentComplete();
              Navigator.pop(context); // Close payment modal
            },
            child: const Text('I\'ve Completed Payment'),
          ),
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Cancel'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Dialog(
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: Container(
        constraints: const BoxConstraints(maxWidth: 600, maxHeight: 800),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            // Header
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: Theme.of(context).colorScheme.primary,
                borderRadius: const BorderRadius.vertical(top: Radius.circular(16)),
              ),
              child: Row(
                children: [
                  Icon(Icons.payment, color: Theme.of(context).colorScheme.onPrimary),
                  const SizedBox(width: 8),
                  Text(
                    'Complete Payment',
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                          color: Theme.of(context).colorScheme.onPrimary,
                        ),
                  ),
                ],
              ),
            ),

            // Content
            Flexible(
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(16),
                child: _isLoading
                    ? const Center(child: CircularProgressIndicator())
                    : Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          // Amount Summary
                          _buildAmountSummary(),
                          const SizedBox(height: 24),

                          // Location Detection
                          if (_locationData != null) _buildLocationInfo(),
                          const SizedBox(height: 24),

                          // Payment Methods
                          Text(
                            'Select Payment Method',
                            style: Theme.of(context).textTheme.titleMedium,
                          ),
                          const SizedBox(height: 12),
                          _buildPaymentMethods(),
                        ],
                      ),
              ),
            ),

            // Action Buttons
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: Theme.of(context).colorScheme.surfaceContainerHighest,
                borderRadius: const BorderRadius.vertical(bottom: Radius.circular(16)),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.end,
                children: [
                  TextButton(
                    onPressed: _isProcessing ? null : () => Navigator.pop(context),
                    child: const Text('Cancel'),
                  ),
                  const SizedBox(width: 8),
                  ElevatedButton.icon(
                    onPressed: _isProcessing || _selectedProvider == null
                        ? null
                        : _initiatePayment,
                    icon: _isProcessing
                        ? const SizedBox(
                            width: 20,
                            height: 20,
                            child: CircularProgressIndicator(strokeWidth: 2),
                          )
                        : const Icon(Icons.lock),
                    label: Text(_isProcessing ? 'Processing...' : 'Pay ${widget.totalAmount.toStringAsFixed(2)} ${widget.currency}'),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildAmountSummary() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.primaryContainer,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text('Total Amount', style: Theme.of(context).textTheme.titleMedium),
              Text(
                '${widget.totalAmount.toStringAsFixed(2)} ${widget.currency}',
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.bold,
                      color: Theme.of(context).colorScheme.primary,
                    ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Row(
            children: [
              Icon(Icons.info_outline, size: 16, color: Theme.of(context).colorScheme.onSurfaceVariant),
              const SizedBox(width: 4),
              Expanded(
                child: Text(
                  'Price locked - no VAT, no additional fees',
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: Theme.of(context).colorScheme.onSurfaceVariant,
                      ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildLocationInfo() {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.secondaryContainer,
        borderRadius: BorderRadius.circular(8),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.public, size: 16, color: Theme.of(context).colorScheme.onSecondaryContainer),
              const SizedBox(width: 8),
              Text(
                'Detected Location',
                style: Theme.of(context).textTheme.titleSmall?.copyWith(
                      color: Theme.of(context).colorScheme.onSecondaryContainer,
                    ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Text(
            '${_locationData!['country_name']} (${_locationData!['country_code']})',
            style: Theme.of(context).textTheme.bodyLarge,
          ),
          Text(
            'Currency: ${_locationData!['currency']}',
            style: Theme.of(context).textTheme.bodyMedium,
          ),
        ],
      ),
    );
  }

  Widget _buildPaymentMethods() {
    if (_providers.isEmpty) {
      return const Text('No payment methods available for your location.');
    }

    return Column(
      children: _providers.map((provider) {
        final isSelected = _selectedProvider == provider['code'];
        return Card(
          margin: const EdgeInsets.only(bottom: 8),
          color: isSelected
              ? Theme.of(context).colorScheme.primaryContainer
              : null,
          child: RadioListTile<String>(
            value: provider['code'],
            groupValue: _selectedProvider,
            onChanged: (value) {
              setState(() {
                _selectedProvider = value;
                _selectedMethod = provider['default_method'];
              });
            },
            title: Text(provider['name']),
            subtitle: Text(provider['type'].toString().replaceAll('_', ' ').toUpperCase()),
            secondary: _getProviderIcon(provider['type']),
          ),
        );
      }).toList(),
    );
  }

  Widget _getProviderIcon(String? type) {
    switch (type) {
      case 'mobile_money':
        return const Icon(Icons.phone_android);
      case 'card':
        return const Icon(Icons.credit_card);
      case 'bank_transfer':
        return const Icon(Icons.account_balance);
      case 'cash':
        return const Icon(Icons.money);
      default:
        return const Icon(Icons.payment);
    }
  }
}

// Helper function to launch URL (implement with url_launcher package)
void launchUrl(String url) {
  // TODO: Implement with url_launcher package
  print('Opening URL: $url');
}
