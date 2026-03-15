// lib/src/presentation/widgets/payment/credit_card_payment_form.dart

import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:mask_text_input_formatter/mask_text_input_formatter.dart';
import 'package:url_launcher/url_launcher.dart';
import '../../../core/api/api_client.dart';
import '../../../core/theme/app_theme.dart';

class CreditCardPaymentForm extends StatefulWidget {
  final double amount;
  final String currency;
  final String programId;
  final String programType;
  final String reference;
  final String country;
  final Map<String, dynamic>? enrollmentPayload;
  final VoidCallback onPaymentSuccess;
  final Function(String error) onPaymentError;

  const CreditCardPaymentForm({
    super.key,
    required this.amount,
    required this.currency,
    required this.programId,
    required this.programType,
    required this.reference,
    required this.country,
    required this.enrollmentPayload,
    required this.onPaymentSuccess,
    required this.onPaymentError,
  });

  @override
  State<CreditCardPaymentForm> createState() => _CreditCardPaymentFormState();
}

class _CreditCardPaymentFormState extends State<CreditCardPaymentForm> {
  final _formKey = GlobalKey<FormState>();
  final _cardNumberController = TextEditingController();
  final _expiryController = TextEditingController();
  final _cvvController = TextEditingController();
  final _cardHolderController = TextEditingController();
  
  bool _isLoading = false;
  bool _saveCard = false;
  String _selectedCardType = 'Unknown';
  
  // Card number formatter (XXXX XXXX XXXX XXXX)
  final _cardNumberFormatter = MaskTextInputFormatter(
    mask: '#### #### #### ####',
    filter: {"#": RegExp(r'[0-9]')},
    type: MaskAutoCompletionType.lazy,
  );
  
  // Expiry date formatter (MM/YY)
  final _expiryFormatter = MaskTextInputFormatter(
    mask: '##/##',
    filter: {"#": RegExp(r'[0-9]')},
    type: MaskAutoCompletionType.lazy,
  );

  @override
  void initState() {
    super.initState();
    _cardNumberController.addListener(_detectCardType);
  }

  @override
  void dispose() {
    _cardNumberController.removeListener(_detectCardType);
    _cardNumberController.dispose();
    _expiryController.dispose();
    _cvvController.dispose();
    _cardHolderController.dispose();
    super.dispose();
  }

  void _detectCardType() {
    String cardNumber = _cardNumberController.text.replaceAll(' ', '');
    String cardType = 'Unknown';
    
    if (cardNumber.startsWith('4')) {
      cardType = 'Visa';
    } else if (RegExp(r'^5[1-5]').hasMatch(cardNumber)) {
      cardType = 'Mastercard';
    } else if (RegExp(r'^3[47]').hasMatch(cardNumber)) {
      cardType = 'Amex';
    } else if (RegExp(r'^6(?:011|5[0-9]{2})').hasMatch(cardNumber)) {
      cardType = 'Discover';
    }
    
    if (_selectedCardType != cardType) {
      setState(() => _selectedCardType = cardType);
    }
  }

  Future<void> _processPayment() async {
    if (!_formKey.currentState!.validate()) return;
    
    setState(() => _isLoading = true);
    
    try {
      // For card payments, we use Flutterwave as the generic processor
      // The backend will handle the actual card processing via Flutterwave
      final result = await ApiClient.initiatePayment(
        programId: widget.programId,
        type: widget.programType,
        amount: widget.amount,
        currency: widget.currency,
        country: widget.country,
        provider: 'flutterwave', // Use Flutterwave for all card payments
        metadata: {
          'enrollment_type': widget.programType,
          'program_id': widget.programId,
          'payment_method': 'card',
          'card_type': _selectedCardType,
          'save_card': _saveCard,
          'individual_details': widget.enrollmentPayload?['individual_details'],
          'corporate_details': widget.enrollmentPayload?['corporate_details'],
        },
      );

      if (result['checkout_url'] != null) {
        // Open Flutterwave checkout in browser/webview
        final Uri checkoutUrl = Uri.parse(result['checkout_url']);
        if (await canLaunchUrl(checkoutUrl)) {
          await launchUrl(checkoutUrl, mode: LaunchMode.externalApplication);
          
          // Start polling for payment status
          _startPaymentPolling();
        } else {
          throw Exception('Could not open payment page');
        }
      } else {
        throw Exception('No checkout URL received');
      }
    } catch (e) {
      widget.onPaymentError(e.toString());
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  void _startPaymentPolling() {
    // Poll for payment completion every 3 seconds
    Timer.periodic(const Duration(seconds: 3), (timer) async {
      try {
        final status = await ApiClient.verifyPaymentStatus(widget.reference);
        
        if (status['status'] == 'completed' || status['status'] == 'successful') {
          timer.cancel();
          widget.onPaymentSuccess();
        } else if (status['status'] == 'failed' || status['status'] == 'cancelled') {
          timer.cancel();
          widget.onPaymentError('Payment ${status['status']}');
        }
      } catch (e) {
        // Continue polling on error
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Header
              Row(
                children: [
                  Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      color: colors.primary.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Icon(Icons.credit_card, color: colors.primary),
                  ),
                  const SizedBox(width: 12),
                  Text(
                    'Credit / Debit Card',
                    style: theme.textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 20),

              // Amount Summary
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: colors.surfaceVariant,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: colors.outline.withOpacity(0.3)),
                ),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Text(
                      'Amount Due:',
                      style: theme.textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                    Text(
                      '${widget.currency} ${widget.amount.toStringAsFixed(2)}',
                      style: theme.textTheme.titleLarge?.copyWith(
                        fontWeight: FontWeight.bold,
                        color: colors.primary,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),

              // Card Type Detection
              if (_selectedCardType != 'Unknown') ...[
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                  decoration: BoxDecoration(
                    color: colors.primary.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(8),
                    border: Border.all(color: colors.primary.withOpacity(0.3)),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(Icons.check_circle, size: 16, color: colors.primary),
                      const SizedBox(width: 8),
                      Text(
                        '$_selectedCardType detected',
                        style: TextStyle(
                          fontSize: 12,
                          fontWeight: FontWeight.w600,
                          color: colors.primary,
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 16),
              ],

              // Card Number
              TextFormField(
                controller: _cardNumberController,
                inputFormatters: [_cardNumberFormatter],
                keyboardType: TextInputType.number,
                decoration: InputDecoration(
                  labelText: 'Card Number',
                  hintText: '1234 5678 9012 3456',
                  prefixIcon: const Icon(Icons.credit_card),
                  suffixIcon: _selectedCardType != 'Unknown'
                      ? Padding(
                          padding: const EdgeInsets.all(8.0),
                          child: Text(
                            _selectedCardType.toUpperCase(),
                            style: TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.bold,
                              color: colors.primary,
                            ),
                          ),
                        )
                      : null,
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Required';
                  }
                  if (value.replaceAll(' ', '').length < 15) {
                    return 'Invalid card number';
                  }
                  return null;
                },
              ),
              const SizedBox(height: 16),

              // Expiry and CVV Row
              Row(
                children: [
                  Expanded(
                    child: TextFormField(
                      controller: _expiryController,
                      inputFormatters: [_expiryFormatter],
                      keyboardType: TextInputType.number,
                      decoration: InputDecoration(
                        labelText: 'Expiry Date',
                        hintText: 'MM/YY',
                        prefixIcon: const Icon(Icons.calendar_today),
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(8),
                        ),
                      ),
                      validator: (value) {
                        if (value == null || value.isEmpty) {
                          return 'Required';
                        }
                        if (value.length < 5) {
                          return 'Invalid date';
                        }
                        return null;
                      },
                    ),
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: TextFormField(
                      controller: _cvvController,
                      keyboardType: TextInputType.number,
                      obscureText: true,
                      maxLength: 4,
                      decoration: InputDecoration(
                        labelText: 'CVV',
                        hintText: '123',
                        prefixIcon: const Icon(Icons.security),
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(8),
                        ),
                        counterText: '',
                      ),
                      validator: (value) {
                        if (value == null || value.isEmpty) {
                          return 'Required';
                        }
                        if (value.length < 3) {
                          return 'Invalid CVV';
                        }
                        return null;
                      },
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),

              // Cardholder Name
              TextFormField(
                controller: _cardHolderController,
                textCapitalization: TextCapitalization.words,
                decoration: InputDecoration(
                  labelText: 'Cardholder Name',
                  hintText: 'John Doe',
                  prefixIcon: const Icon(Icons.person),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Required';
                  }
                  return null;
                },
              ),
              const SizedBox(height: 16),

              // Save Card Option
              CheckboxListTile(
                title: Text('Save card for future payments'),
                value: _saveCard,
                onChanged: (value) {
                  setState(() => _saveCard = value ?? false);
                },
                controlAffinity: ListTileControlAffinity.leading,
                contentPadding: EdgeInsets.zero,
                activeColor: colors.primary,
              ),
              const SizedBox(height: 24),

              // Pay Button
              SizedBox(
                width: double.infinity,
                height: 56,
                child: ElevatedButton(
                  onPressed: _isLoading ? null : _processPayment,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: colors.primary,
                    foregroundColor: colors.onPrimary,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(8),
                    ),
                    elevation: 2,
                  ),
                  child: _isLoading
                      ? const SizedBox(
                          height: 24,
                          width: 24,
                          child: CircularProgressIndicator(
                            strokeWidth: 2,
                          ),
                        )
                      : Text(
                          'PAY ${widget.currency} ${widget.amount.toStringAsFixed(2)}',
                          style: const TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                ),
              ),
              const SizedBox(height: 16),

              // Security Footer
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(Icons.lock_outline, size: 16, color: colors.onSurfaceVariant),
                  const SizedBox(width: 8),
                  Text(
                    'Secured by SSL | 256-bit encryption',
                    style: TextStyle(
                      fontSize: 12,
                      color: colors.onSurfaceVariant,
                    ),
                  ),
                ],
              ),

              // Accepted Cards
              const SizedBox(height: 12),
              Center(
                child: Text(
                  'We accept Visa, Mastercard, American Express & Discover',
                  style: TextStyle(
                    fontSize: 11,
                    color: colors.onSurfaceVariant,
                  ),
                  textAlign: TextAlign.center,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
