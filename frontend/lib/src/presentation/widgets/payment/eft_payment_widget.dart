// lib/src/presentation/widgets/payment/eft_payment_widget.dart
// EFT/BANK TRANSFER - Country-specific banks ONLY

import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../../../core/api/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/constants/african_currencies.dart';
import '../../../core/config/african_banks.dart';

class EftPaymentWidget extends StatefulWidget {
  final double amount;
  final String currency;
  final String programId;
  final String programType;
  final String reference;
  final String country; // CRITICAL: Determines which banks to show
  final Map<String, dynamic>? enrollmentPayload;
  final VoidCallback onPaymentSuccess;
  final Function(String error) onPaymentError;

  const EftPaymentWidget({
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
  State<EftPaymentWidget> createState() => _EftPaymentWidgetState();
}

class _EftPaymentWidgetState extends State<EftPaymentWidget> {
  final _formKey = GlobalKey<FormState>();
  
  // Customer's bank account details
  final _bankNameController = TextEditingController();
  final _accountHolderController = TextEditingController();
  final _accountNumberController = TextEditingController();
  final _branchCodeController = TextEditingController();

  bool _isLoading = false;
  bool _agreedToTerms = false;
  bool _useUniversalBranch = true; // Default to Universal branch

  // Country selection - User can choose ANY country to pay from
  String _selectedCountryCode = 'KE'; // Default to Kenya
  List<AfricanBank> _countryBanks = [];
  String? _selectedBankCode;

  // List of African countries for selection
  final List<Map<String, String>> _availableCountries = [
    {'code': 'KE', 'name': 'Kenya', 'flag': '🇰🇪'},
    {'code': 'ZW', 'name': 'Zimbabwe', 'flag': '🇿🇼'},
    {'code': 'ZA', 'name': 'South Africa', 'flag': '🇿🇦'},
    {'code': 'NG', 'name': 'Nigeria', 'flag': '🇳🇬'},
    {'code': 'GH', 'name': 'Ghana', 'flag': '🇬🇭'},
    {'code': 'UG', 'name': 'Uganda', 'flag': '🇺🇬'},
    {'code': 'TZ', 'name': 'Tanzania', 'flag': '🇹🇿'},
    {'code': 'ZM', 'name': 'Zambia', 'flag': '🇿🇲'},
    {'code': 'RW', 'name': 'Rwanda', 'flag': '🇷🇼'},
    {'code': 'BW', 'name': 'Botswana', 'flag': '🇧🇼'},
    {'code': 'NA', 'name': 'Namibia', 'flag': '🇳🇦'},
    {'code': 'MW', 'name': 'Malawi', 'flag': '🇲🇼'},
    {'code': 'MZ', 'name': 'Mozambique', 'flag': '🇲🇿'},
  ];

  @override
  void initState() {
    super.initState();
    _loadCountryBanks();
  }

  void _loadCountryBanks() {
    // Load banks for the SELECTED country (user can change this)
    final countryData = AfricanBanksData.getBanksByCountry(_selectedCountryCode);
    
    setState(() {
      if (countryData != null) {
        _countryBanks = countryData.banks;
        // Auto-select first bank if available
        if (_countryBanks.isNotEmpty) {
          _selectedBankCode = _countryBanks.first.code;
          _bankNameController.text = _countryBanks.first.name;
        }
      } else {
        _countryBanks = [];
      }
    });
  }

  @override
  void dispose() {
    _bankNameController.dispose();
    _accountHolderController.dispose();
    _accountNumberController.dispose();
    _branchCodeController.dispose();
    super.dispose();
  }

  // Submit customer's bank details for EFT payment
  Future<void> _submitBankDetails() async {
    if (!_formKey.currentState!.validate()) {
      widget.onPaymentError('Please fill in all bank account details');
      return;
    }
    if (!_agreedToTerms) {
      widget.onPaymentError('Please accept the terms and conditions');
      return;
    }

    setState(() => _isLoading = true);

    try {
      // Use default email for payment
      final email = 'mazandotakawira@gmail.com';

      // First, initiate EFT payment to create transaction record
      try {
        final initResult = await ApiClient.initiateEftPayment(
          programId: widget.programId,
          type: widget.programType,
          amount: widget.amount,
          currency: widget.currency,
          country: widget.country,
          metadata: widget.enrollmentPayload ?? {},
        );
        
        // Use the reference from initiation if available
        final effectiveReference = initResult['reference'] ?? widget.reference;
        
        // Submit customer's bank account details to backend
        await ApiClient.submitBankDetails(
          reference: effectiveReference,
          bankName: _bankNameController.text.trim(),
          accountHolder: _accountHolderController.text.trim(),
          accountNumber: _accountNumberController.text.trim(),
          branchCode: _useUniversalBranch ? 'UNIVERSAL' : _branchCodeController.text.trim(),
        );

        // Create provisional enrollment
        final result = await ApiClient.createProvisionalEnrollment(
          programId: widget.programId,
          type: widget.programType,
          userData: {
            'email': email,
            'bank_name': _bankNameController.text.trim(),
            'bank_code': _selectedBankCode,
            'account_holder': _accountHolderController.text.trim(),
            'account_number': _accountNumberController.text.trim(),
            'branch_code': _useUniversalBranch ? 'UNIVERSAL' : _branchCodeController.text.trim(),
            'country': widget.country,
            'reference': effectiveReference,
          },
          method: 'eft',
          amount: widget.amount,
        );

        widget.onPaymentSuccess();
      } catch (e) {
        widget.onPaymentError(e.toString());
      } finally {
        if (mounted) setState(() => _isLoading = false);
      }
    } catch (e) {
      widget.onPaymentError(e.toString());
      if (mounted) setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: SingleChildScrollView(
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
                    child: const Icon(Icons.account_balance, size: 24),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Bank Transfer (EFT)',
                          style: theme.textTheme.titleLarge?.copyWith(
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        Text(
                          '${_countryBanks.length} banks available in ${_getCountryName()}',
                          style: TextStyle(
                            fontSize: 12,
                            color: colors.onSurfaceVariant,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 20),

              // Amount Display - PROPER CURRENCY FORMAT
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    colors: [
                      colors.primaryContainer,
                      colors.primaryContainer.withOpacity(0.5),
                    ],
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                  ),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: colors.primary.withOpacity(0.3)),
                ),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Transfer Amount',
                          style: theme.textTheme.bodyMedium?.copyWith(
                            color: colors.onSurfaceVariant,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          '${_formatCurrency(widget.currency)}${widget.amount.toStringAsFixed(2)}',
                          style: theme.textTheme.headlineSmall?.copyWith(
                            fontWeight: FontWeight.bold,
                            color: colors.primary,
                          ),
                        ),
                      ],
                    ),
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                      decoration: BoxDecoration(
                        color: colors.primary.withOpacity(0.2),
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(Icons.info_outline, size: 14, color: colors.primary),
                          const SizedBox(width: 4),
                          Text(
                            'Direct Bank Transfer',
                            style: TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.w600,
                              color: colors.primary,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),

              // Instructions
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: colors.primaryContainer.withOpacity(0.3),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: colors.primary.withOpacity(0.3)),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.lightbulb_outline, color: colors.primary, size: 20),
                        const SizedBox(width: 8),
                        Text(
                          'How EFT Payment Works',
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            color: colors.primary,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Text(
                      '1. Select your bank and enter your account details\n'
                      '2. We\'ll send you our company bank account details\n'
                      '3. Transfer ${_formatCurrency(widget.currency)}${widget.amount.toStringAsFixed(2)} to our account\n'
                      '4. Use reference: ${widget.reference}\n'
                      '5. We\'ll verify and confirm your enrollment',
                      style: TextStyle(
                        fontSize: 12,
                        color: colors.onSurfaceVariant,
                        height: 1.4,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),

              // COUNTRY SELECTOR - User chooses which country's bank to pay from
              Text(
                'Select Payment Country',
                style: theme.textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                'Choose the country where you have a bank account',
                style: TextStyle(
                  fontSize: 12,
                  color: colors.onSurfaceVariant,
                ),
              ),
              const SizedBox(height: 12),

              // Country Dropdown
              DropdownButtonFormField<String>(
                value: _selectedCountryCode,
                decoration: InputDecoration(
                  labelText: 'Country',
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                  filled: true,
                  fillColor: colors.surfaceContainerHighest.withOpacity(0.3),
                  prefixIcon: const Icon(Icons.public),
                ),
                items: _availableCountries.map((country) {
                  return DropdownMenuItem(
                    value: country['code'],
                    child: Row(
                      children: [
                        Text(country['flag']!, style: const TextStyle(fontSize: 20)),
                        const SizedBox(width: 8),
                        Text(country['name']!),
                      ],
                    ),
                  );
                }).toList(),
                onChanged: (value) {
                  setState(() {
                    _selectedCountryCode = value!;
                    _loadCountryBanks(); // Reload banks for selected country
                  });
                },
              ),
              const SizedBox(height: 24),

              // YOUR BANK SELECTION - COUNTRY SPECIFIC
              Text(
                'Select Your Bank',
                style: theme.textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 12),

              // Bank Dropdown - ONLY banks for selected country
              if (_countryBanks.isNotEmpty)
                DropdownButtonFormField<String>(
                  value: _selectedBankCode,
                  decoration: InputDecoration(
                    labelText: 'Bank',
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(8),
                    ),
                    filled: true,
                    fillColor: colors.surfaceContainerHighest.withOpacity(0.3),
                    prefixIcon: const Icon(Icons.account_balance),
                  ),
                  items: _countryBanks.map((bank) {
                    return DropdownMenuItem(
                      value: bank.code,
                      child: Text(bank.name),
                    );
                  }).toList(),
                  onChanged: (value) {
                    setState(() {
                      _selectedBankCode = value;
                      final selectedBank = _countryBanks.firstWhere(
                        (b) => b.code == value,
                        orElse: () => _countryBanks.isNotEmpty ? _countryBanks.first : AfricanBank(code: '', name: ''),
                      );
                      _bankNameController.text = selectedBank.name;
                    });
                  },
                  validator: (value) {
                    if (value == null || value.isEmpty) {
                      return 'Please select a bank';
                    }
                    return null;
                  },
                )
              else
                Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    color: colors.errorContainer.withOpacity(0.3),
                    borderRadius: BorderRadius.circular(8),
                    border: Border.all(color: colors.error),
                  ),
                  child: Row(
                    children: [
                      Icon(Icons.error_outline, color: colors.onErrorContainer),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Text(
                          'No banks available for ${_getCountryName()}. Please select another payment method.',
                          style: TextStyle(color: colors.onErrorContainer),
                        ),
                      ),
                    ],
                  ),
                ),
              const SizedBox(height: 24),

              // YOUR BANK ACCOUNT DETAILS
              Text(
                'Your Bank Account Details',
                style: theme.textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                'We need your bank details to verify the payment',
                style: TextStyle(
                  fontSize: 12,
                  color: colors.onSurfaceVariant,
                ),
              ),
              const SizedBox(height: 12),

              // Bank Name (auto-filled from selection)
              TextFormField(
                controller: _bankNameController,
                enabled: false, // Auto-filled from bank selection
                decoration: InputDecoration(
                  labelText: 'Bank Name',
                  hintText: 'Selected from list above',
                  prefixIcon: const Icon(Icons.account_balance),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                  filled: true,
                  fillColor: colors.surfaceContainerHighest.withOpacity(0.1),
                ),
              ),
              const SizedBox(height: 16),

              // Account Holder Name
              TextFormField(
                controller: _accountHolderController,
                textCapitalization: TextCapitalization.words,
                decoration: InputDecoration(
                  labelText: 'Account Holder Name',
                  hintText: 'Full name as it appears on your bank account',
                  prefixIcon: const Icon(Icons.person),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                  filled: true,
                  fillColor: colors.surfaceContainerHighest.withOpacity(0.3),
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Account holder name required';
                  }
                  return null;
                },
              ),
              const SizedBox(height: 16),

              // Account Number
              TextFormField(
                controller: _accountNumberController,
                keyboardType: TextInputType.number,
                inputFormatters: [FilteringTextInputFormatter.digitsOnly],
                decoration: InputDecoration(
                  labelText: 'Account Number',
                  hintText: 'Your bank account number',
                  prefixIcon: const Icon(Icons.numbers),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                  filled: true,
                  fillColor: colors.surfaceContainerHighest.withOpacity(0.3),
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Account number required';
                  }
                  if (value.length < 6) {
                    return 'Invalid account number';
                  }
                  return null;
                },
              ),
              const SizedBox(height: 16),

              // Branch Code - Default to Universal
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  CheckboxListTile(
                    title: Text(
                      'Use Universal Branch Code (Recommended)',
                      style: TextStyle(fontSize: 13, color: colors.onSurfaceVariant),
                    ),
                    value: _useUniversalBranch,
                    onChanged: (value) {
                      setState(() {
                        _useUniversalBranch = value ?? true;
                      });
                    },
                    controlAffinity: ListTileControlAffinity.leading,
                    contentPadding: EdgeInsets.zero,
                    activeColor: colors.primary,
                  ),
                  if (!_useUniversalBranch) ...[
                    TextFormField(
                      controller: _branchCodeController,
                      keyboardType: TextInputType.number,
                      inputFormatters: [FilteringTextInputFormatter.digitsOnly],
                      decoration: InputDecoration(
                        labelText: 'Branch Code',
                        hintText: 'Bank branch code',
                        prefixIcon: const Icon(Icons.code),
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(8),
                        ),
                        filled: true,
                        fillColor: colors.surfaceContainerHighest.withOpacity(0.3),
                        helperText: 'Also known as routing number or sort code',
                      ),
                      validator: (value) {
                        if (value == null || value.isEmpty) {
                          return 'Branch code required';
                        }
                        if (value.length < 4) {
                          return 'Invalid branch code';
                        }
                        return null;
                      },
                    ),
                  ],
                ],
              ),
              const SizedBox(height: 24),

              // Terms Acceptance
              CheckboxListTile(
                title: Text(
                  'I authorize the bank transfer and confirm the account details are correct',
                  style: TextStyle(fontSize: 13, color: colors.onSurfaceVariant),
                ),
                value: _agreedToTerms,
                onChanged: (value) {
                  setState(() => _agreedToTerms = value ?? false);
                },
                controlAffinity: ListTileControlAffinity.leading,
                contentPadding: EdgeInsets.zero,
                activeColor: colors.primary,
              ),
              const SizedBox(height: 24),

              // Submit Button
              SizedBox(
                width: double.infinity,
                height: 56,
                child: ElevatedButton(
                  onPressed: (_agreedToTerms && !_isLoading) ? _submitBankDetails : null,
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
                            valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
                          ),
                        )
                      : Row(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            Icon(Icons.send, size: 18),
                            const SizedBox(width: 8),
                            const Text(
                              'Submit Bank Details',
                              style: TextStyle(
                                fontSize: 16,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                          ],
                        ),
                ),
              ),
              const SizedBox(height: 16),

              // Security Notice
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: colors.surfaceVariant.withOpacity(0.3),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Row(
                  children: [
                    Icon(Icons.shield_outlined, size: 16, color: colors.onSurfaceVariant),
                    const SizedBox(width: 8),
                    Flexible(
                      child: Text(
                        'Your bank details are encrypted and stored securely',
                        style: TextStyle(
                          fontSize: 11,
                          color: colors.onSurfaceVariant,
                        ),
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

  String _getCountryName() {
    final country = AfricanCurrencies.getCountryByCode(widget.country);
    return country?.name ?? widget.country.toUpperCase();
  }

  String _formatCurrency(String currency) {
    // PROPER currency formatting - NO MIXING
    switch (currency.toUpperCase()) {
      case 'KES':
        return 'KSh ';  // Kenya Shilling
      case 'USD':
        return '\$';     // US Dollar
      case 'ZAR':
        return 'R';      // South African Rand
      case 'ZMW':
        return 'ZK';     // Zambian Kwacha
      case 'UGX':
        return 'USh ';   // Ugandan Shilling
      case 'TZS':
        return 'TSh ';   // Tanzanian Shilling
      case 'NGN':
        return '₦';      // Nigerian Naira
      case 'GHS':
        return '₵';      // Ghanaian Cedi
      default:
        return '$currency ';
    }
  }
}
