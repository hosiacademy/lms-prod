// lib/src/presentation/widgets/payment/eft_payment_widget.dart

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'dart:async';
import '../../../core/api/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/services/currency_service.dart';
import '../../../core/constants/african_currencies.dart';
import '../country_selector.dart';

class EftPaymentWidget extends StatefulWidget {
  final double amount;
  final String currency;
  final String programId;
  final String programType;
  final String reference;
  final String country;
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
  final _bankNameController = TextEditingController();
  final _accountNumberController = TextEditingController();
  final _accountHolderController = TextEditingController();
  final _branchCodeController = TextEditingController();

  bool _isLoading = false;
  bool _agreedToTerms = false;
  bool _bankDetailsCopied = false;
  String? _selectedBank;
  bool _loadingBanks = false;
  List<Map<String, dynamic>> _availableBanks = [];
  
  // Country selection
  String _selectedCountry = 'ZA'; // Default to South Africa
  double _convertedAmount = 0;
  String _targetCurrency = 'ZAR';
  bool _countrySelected = false;
  bool _showingCountrySelector = true;

  Timer? _paymentVerificationTimer;
  int _verificationAttempts = 0;
  static const int _maxVerificationAttempts = 8640; // 72 hours at 30s intervals
  static const Duration _verificationInterval = Duration(seconds: 30);

  // Dynamic bank details from API response
  Map<String, dynamic>? _companyBankDetailsFromApi;

  // Dynamic banks list for the country
  List<Map<String, dynamic>> get _countryBanks {
    if (_availableBanks.isNotEmpty) {
      return _availableBanks;
    }
    // Fallback to South African banks if no API banks loaded
    return [
      {'name': 'Absa', 'code': '632005'},
      {'name': 'Capitec', 'code': '470010'},
      {'name': 'FNB (First National Bank)', 'code': '250655'},
      {'name': 'Investec', 'code': '580135'},
      {'name': 'Nedbank', 'code': '198765'},
      {'name': 'Standard Bank', 'code': '051001'},
      {'name': 'TymeBank', 'code': '679000'},
      {'name': 'African Bank', 'code': '430000'},
      {'name': 'Bidvest Bank', 'code': '462005'},
      {'name': 'Discovery Bank', 'code': '679008'},
      {'name': 'Other', 'code': ''}, // For banks not listed
    ];
  }

  // Get bank details with fallback
  Map<String, String> get _companyBankDetails {
    if (_companyBankDetailsFromApi != null) {
      return {
        ...Map<String, String>.from(_companyBankDetailsFromApi!),
        'reference': widget.reference,
      };
    }
    return {
      'bank_name': 'FNB Business',
      'account_number': '123456789',
      'account_name': 'HosiTech LMS (Pty) Ltd',
      'branch_code': '250655',
      'account_type': 'Current Account',
      'reference': widget.reference,
    };
  }

  @override
  void initState() {
    super.initState();
    _initializeCurrency();
  }

  Future<void> _initializeCurrency() async {
    try {
      // Get initial country from CurrencyService or use default
      final currencyService = CurrencyService.instance;
      _selectedCountry = currencyService.countryCode;
      _targetCurrency = currencyService.currencyCode;
      
      // Convert amount if needed
      await _convertAmount();
      
      // Don't initiate payment until country is confirmed
      setState(() {
        _countrySelected = true;
      });
    } catch (e) {
      print('Error initializing currency: $e');
      setState(() {
        _selectedCountry = 'ZA'; // Default
        _targetCurrency = 'ZAR';
        _convertedAmount = widget.amount;
        _countrySelected = true;
      });
    }
  }

  Future<void> _convertAmount() async {
    try {
      final currencyService = CurrencyService.instance;
      
      // If USD, convert to local currency
      if (widget.currency.toUpperCase() == 'USD') {
        final converted = await currencyService.convertFromUSDAsync(
          widget.amount,
          _targetCurrency,
        );
        setState(() {
          _convertedAmount = converted;
        });
      } else {
        // Already in local currency
        setState(() {
          _convertedAmount = widget.amount;
          _targetCurrency = widget.currency;
        });
      }
    } catch (e) {
      print('Error converting amount: $e');
      setState(() {
        _convertedAmount = widget.amount;
        _targetCurrency = widget.currency;
      });
    }
  }

  Future<void> _handleCountryChange(String countryCode) async {
    setState(() {
      _selectedCountry = countryCode;
      _isLoading = true;
    });
    
    try {
      // Update CurrencyService
      CurrencyService.instance.setUserCountryCode(countryCode);
      
      // Get updated currency
      final currencyService = CurrencyService.instance;
      _targetCurrency = currencyService.currencyCode;
      
      // Convert amount
      await _convertAmount();
      
      setState(() {
        _countrySelected = true;
        _showingCountrySelector = false;
      });
      
      // Now initiate payment with selected country
      _initiateEftPayment();
      
    } catch (e) {
      print('Error handling country change: $e');
      setState(() {
        _isLoading = false;
      });
    }
  }

  void _returnToCountrySelector() {
    setState(() {
      _showingCountrySelector = true;
      _companyBankDetailsFromApi = null;
      _availableBanks.clear();
    });
  }

  @override
  void dispose() {
    _paymentVerificationTimer?.cancel();
    _bankNameController.dispose();
    _accountNumberController.dispose();
    _accountHolderController.dispose();
    _branchCodeController.dispose();
    super.dispose();
  }

  Future<void> _initiateEftPayment() async {
    setState(() => _isLoading = true);

    try {
      // Initiate EFT payment via dedicated endpoint - use selected country & converted amount
      final result = await ApiClient.initiateEftPayment(
        programId: widget.programId,
        type: widget.programType,
        amount: _convertedAmount,
        currency: _targetCurrency,
        country: _selectedCountry,
        metadata: {
          'enrollment_type': widget.programType,
          'program_id': widget.programId,
          'payment_method': 'eft',
          'payment_flow': 'asynchronous',
          'original_amount': widget.amount,
          'original_currency': widget.currency,
          'converted_amount': _convertedAmount,
          'converted_currency': _targetCurrency,
        },
        individualDetails: widget.enrollmentPayload?['individual_details'],
        corporateDetails: widget.enrollmentPayload?['corporate_details'],
      );

      if (result['status'] == 'pending' || result['reference'] != null) {
        // Store dynamic bank details from API response
        if (result['bank_details'] != null) {
          setState(() {
            _companyBankDetailsFromApi = Map<String, dynamic>.from(result['bank_details']);
          });
        }
        
        // Load banks for the country
        _loadCountryBanks();
        
        setState(() => _isLoading = false);
        _startPaymentVerification();
      } else {
        throw Exception('Failed to initiate EFT payment');
      }
    } catch (e) {
      setState(() => _isLoading = false);
      widget.onPaymentError('Failed to initiate EFT: ${e.toString()}');
    }
  }

  void _startPaymentVerification() {
    // Long-running verification for EFT (up to 72 hours)
    _paymentVerificationTimer = Timer.periodic(_verificationInterval, (timer) async {
      if (_verificationAttempts >= _maxVerificationAttempts) {
        timer.cancel();
        widget.onPaymentError('Payment verification timeout after 72 hours');
        return;
      }

      try {
        final status = await ApiClient.verifyPaymentStatus(widget.reference);

        if (status['status'] == 'completed' || status['status'] == 'successful') {
          timer.cancel();
          if (mounted) {
            setState(() => _bankDetailsCopied = true);
            widget.onPaymentSuccess();
          }
        } else if (status['status'] == 'failed' || status['status'] == 'cancelled') {
          timer.cancel();
          widget.onPaymentError('Payment ${status['status']}');
        }
      } catch (e) {
        // Continue polling on error - EFT verification can take time
      }

      _verificationAttempts++;
    });
  }

  Future<void> _copyBankDetails() async {
    final details = _companyBankDetails;
    final bankDetailsText = '''
Bank Transfer Details
=====================
Bank: ${details['bank_name']}
Account Number: ${details['account_number']}
Account Name: ${details['account_name']}
Branch Code: ${details['branch_code']}
Account Type: ${details['account_type']}
Reference: ${details['reference']}
=====================
Amount: ${CurrencyService.instance.formatPrice(_convertedAmount)}
''';

    await Clipboard.setData(ClipboardData(text: bankDetailsText));
    
    if (mounted) {
      setState(() => _bankDetailsCopied = true);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Row(
            children: [
              Icon(Icons.check_circle, color: Colors.white),
              SizedBox(width: 12),
              Text('Bank details copied! Use the reference number when making payment.'),
            ],
          ),
          backgroundColor: Colors.green,
          duration: Duration(seconds: 5),
          behavior: SnackBarBehavior.floating,
        ),
      );
    }
  }

  Future<void> _copyReference() async {
    await Clipboard.setData(ClipboardData(text: widget.reference));
    
    if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Reference number copied!'),
          duration: Duration(seconds: 2),
          behavior: SnackBarBehavior.floating,
        ),
      );
    }
  }

  Future<void> _loadCountryBanks() async {
    setState(() => _loadingBanks = true);
    
    try {
      final banks = await ApiClient.getAfricanBanks(
        countryCode: widget.country,
        recommendedOnly: true,
      );
      
      if (mounted) {
        setState(() {
          _availableBanks = banks;
          // Add "Other" option for banks not listed
          if (banks.isNotEmpty) {
            _availableBanks.add({'name': 'Other', 'code': ''});
          }
        });
      }
    } catch (e) {
      print('Error loading country banks: $e');
      // Keep fallback banks
    } finally {
      if (mounted) {
        setState(() => _loadingBanks = false);
      }
    }
  }

  void _showBankSelectionDialog() {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Select Your Bank (${widget.country})'),
        content: SizedBox(
          width: double.maxFinite,
          child: _loadingBanks 
            ? Center(child: CircularProgressIndicator())
            : ListView.builder(
                shrinkWrap: true,
                itemCount: _countryBanks.length,
                itemBuilder: (context, index) {
                  final bank = _countryBanks[index];
              return ListTile(
                leading: CircleAvatar(
                  backgroundColor: Theme.of(context).colorScheme.primary,
                  child: Text(
                    bank['name'][0],
                    style: TextStyle(color: Colors.white),
                  ),
                ),
                title: Text(bank['name']),
                subtitle: bank['code'].isNotEmpty
                    ? Text('Branch Code: ${bank['code']}')
                    : null,
                onTap: () {
                  setState(() {
                    _selectedBank = bank['name'];
                    if (bank['code'].isNotEmpty) {
                      _branchCodeController.text = bank['code'];
                    }
                  });
                  Navigator.pop(context);
                },
              );
            },
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text('Cancel'),
          ),
        ],
      ),
    );
  }

  Future<void> _submitBankDetails() async {
    if (!_formKey.currentState!.validate()) return;
    if (!_agreedToTerms) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Please accept the terms and conditions'),
          backgroundColor: Colors.red,
        ),
      );
      return;
    }

    setState(() => _isLoading = true);

    try {
      // Submit customer's bank details for verification
      await ApiClient.submitBankDetails(
        reference: widget.reference,
        bankName: _bankNameController.text,
        accountNumber: _accountNumberController.text,
        accountHolder: _accountHolderController.text,
        branchCode: _branchCodeController.text,
      );

      setState(() => _isLoading = false);
      
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Bank details submitted successfully. Please complete the transfer.'),
            backgroundColor: Colors.green,
          ),
        );
      }
    } catch (e) {
      setState(() => _isLoading = false);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Failed to submit bank details: ${e.toString()}'),
          backgroundColor: Colors.red,
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final details = _companyBankDetails;

    if (_isLoading && !_bankDetailsCopied) {
      return Card(
        elevation: 4,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        child: Padding(
          padding: const EdgeInsets.all(48.0),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              CircularProgressIndicator(color: colors.primary),
              SizedBox(height: 24),
              Text(
                'Initiating EFT Payment...',
                style: theme.textTheme.titleMedium,
              ),
              SizedBox(height: 8),
              Text(
                'Please wait while we prepare your payment details',
                style: theme.textTheme.bodyMedium?.copyWith(
                  color: colors.onSurfaceVariant,
                ),
                textAlign: TextAlign.center,
              ),
            ],
          ),
        ),
      );
    }

    // Show country selector before payment details
    if (_showingCountrySelector) {
      return Card(
        elevation: 4,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      color: colors.primary.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Icon(Icons.public, color: colors.primary),
                  ),
                  const SizedBox(width: 12),
                  Text(
                    'Select Your Country',
                    style: theme.textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 20),
              
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: colors.surfaceVariant,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: colors.outline.withOpacity(0.3)),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Choose your country to see correct bank details and local currency:',
                      style: theme.textTheme.bodyMedium,
                    ),
                    const SizedBox(height: 16),
                    
                    // Amount Display
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: colors.primary.withOpacity(0.05),
                        borderRadius: BorderRadius.circular(8),
                      ),
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Text(
                            'Original Amount:',
                            style: theme.textTheme.bodyMedium,
                          ),
                          Text(
                            '\$${widget.amount.toStringAsFixed(2)} USD',
                            style: theme.textTheme.titleMedium?.copyWith(
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 16),
                    
                    // Country Selector
                    CountrySelector(
                      selectedCountryCode: _selectedCountry,
                      onCountrySelected: _handleCountryChange,
                      showCurrencyInfo: true,
                    ),
                    const SizedBox(height: 16),
                    
                    // Currency Conversion Info
                    if (_convertedAmount > 0 && _targetCurrency.isNotEmpty)
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: colors.surfaceVariant,
                          borderRadius: BorderRadius.circular(8),
                          border: Border.all(color: colors.primary.withOpacity(0.2)),
                        ),
                        child: Column(
                          children: [
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                Text(
                                  '↳ Converted Amount:',
                                  style: theme.textTheme.bodyMedium?.copyWith(
                                    fontWeight: FontWeight.w500,
                                  ),
                                ),
                                Text(
                                  '${CurrencyService.instance.formatPrice(_convertedAmount)}',
                                  style: theme.textTheme.titleMedium?.copyWith(
                                    fontWeight: FontWeight.bold,
                                    color: colors.primary,
                                  ),
                                ),
                              ],
                            ),
                            if (_selectedCountry != null)
                              Padding(
                                padding: const EdgeInsets.only(top: 8),
                                child: Text(
                                  'Bank details will show for ${AfricanCurrencies.getCountryByCode(_selectedCountry)?.name ?? _selectedCountry}',
                                  style: TextStyle(
                                    fontSize: 12,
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
              
              const SizedBox(height: 24),
              Text(
                'Why select country? Payment accounts differ by region.\nYou\'ll get the correct bank account for your country.',
                style: TextStyle(
                  fontSize: 12,
                  color: colors.onSurfaceVariant,
                ),
              ),
            ],
          ),
        ),
      );
    }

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
                    child: Icon(Icons.account_balance, color: colors.primary),
                  ),
                  const SizedBox(width: 12),
                  Text(
                    'EFT / Bank Transfer',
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
                child: Column(
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                         Text(
                           'Amount to Transfer:',
                           style: theme.textTheme.titleMedium?.copyWith(
                             fontWeight: FontWeight.w500,
                           ),
                         ),
                         Column(
                           crossAxisAlignment: CrossAxisAlignment.end,
                           children: [
                             Text(
                               CurrencyService.instance.formatPrice(_convertedAmount),
                               style: theme.textTheme.titleLarge?.copyWith(
                                 fontWeight: FontWeight.bold,
                                 color: colors.primary,
                               ),
                             ),
                             if (_convertedAmount != widget.amount)
                               Text(
                                 '(~${widget.currency} ${widget.amount.toStringAsFixed(2)})',
                                 style: TextStyle(
                                   fontSize: 12,
                                   color: colors.onSurfaceVariant,
                                 ),
                               ),
                           ],
                         ),
                      ],
                    ),
                    SizedBox(height: 8),
                    Row(
                      children: [
                        Icon(Icons.info_outline, size: 16, color: colors.onSurfaceVariant),
                        SizedBox(width: 8),
                        Expanded(
                          child: Text(
                            'Transfer this exact amount to the account details below',
                            style: TextStyle(
                              fontSize: 12,
                              color: colors.onSurfaceVariant,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
              
              const SizedBox(height: 24),
              
              if (details != null)
                Container(
                  decoration: BoxDecoration(
                    border: Border.all(color: colors.outline.withOpacity(0.3)),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Column(
                    children: [
                      _buildDetailRow(
                        'Bank Name',
                        details['bank_name']!,
                        Icons.account_balance,
                      ),
                      Divider(height: 24),
                      _buildDetailRow(
                        'Account Number',
                        details['account_number']!,
                        Icons.numbers,
                        onCopy: () async {
                          await Clipboard.setData(
                            ClipboardData(text: details['account_number']!),
                          );
                          ScaffoldMessenger.of(context).showSnackBar(
                                SnackBar(
                                  content: Text('Account number copied!'),
                                  duration: Duration(seconds: 2),
                                ),
                              );
                            },
                          ),
                          Divider(height: 24),
                          _buildDetailRow(
                            'Account Name',
                            details['account_name']!,
                            Icons.person,
                            onCopy: () async {
                              await Clipboard.setData(
                                ClipboardData(text: details['account_name']!),
                              );
                              ScaffoldMessenger.of(context).showSnackBar(
                                SnackBar(
                                  content: Text('Account name copied!'),
                                  duration: Duration(seconds: 2),
                                ),
                              );
                            },
                          ),
                          Divider(height: 24),
                          _buildDetailRow(
                            'Branch Code',
                            details['branch_code']!,
                            Icons.business,
                            onCopy: () async {
                              await Clipboard.setData(
                                ClipboardData(text: details['branch_code']!),
                              );
                              ScaffoldMessenger.of(context).showSnackBar(
                                SnackBar(
                                  content: Text('Branch code copied!'),
                                  duration: Duration(seconds: 2),
                                ),
                              );
                            },
                          ),
                          Divider(height: 24),
                          _buildDetailRow(
                            'Account Type',
                            details['account_type']!,
                            Icons.work,
                          ),
                          Divider(height: 24),
                          // Reference Number - Most Important
                          Container(
                            padding: const EdgeInsets.all(12),
                            decoration: BoxDecoration(
                              color: colors.primary.withOpacity(0.1),
                              borderRadius: BorderRadius.circular(8),
                              border: Border.all(color: colors.primary.withOpacity(0.3)),
                            ),
                            child: Row(
                              children: [
                                Expanded(
                                  child: Column(
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Text(
                                        'REFERENCE NUMBER',
                                        style: TextStyle(
                                          fontSize: 10,
                                          fontWeight: FontWeight.bold,
                                          color: colors.primary,
                                          letterSpacing: 1,
                                        ),
                                      ),
                                      SizedBox(height: 4),
                                      Text(
                                        details['reference']!,
                                        style: TextStyle(
                                          fontSize: 18,
                                          fontWeight: FontWeight.bold,
                                          color: colors.primary,
                                          fontFamily: 'monospace',
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                                IconButton(
                                  icon: Icon(Icons.copy, color: colors.primary),
                                  onPressed: _copyReference,
                                  tooltip: 'Copy reference',
                                  padding: EdgeInsets.zero,
                                  constraints: BoxConstraints(),
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
              const SizedBox(height: 24),

              // Customer's Bank Details (Optional - for verification)
              Text(
                'Your Bank Details (Optional)',
                style: theme.textTheme.titleSmall?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              SizedBox(height: 8),
              Text(
                'Provide your bank details for faster verification',
                style: TextStyle(
                  fontSize: 12,
                  color: colors.onSurfaceVariant,
                ),
              ),
              SizedBox(height: 12),

              // Bank Selection
              InkWell(
                onTap: _showBankSelectionDialog,
                borderRadius: BorderRadius.circular(8),
                child: Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    border: Border.all(color: colors.outline),
                    borderRadius: BorderRadius.circular(8),
                    color: colors.surface,
                  ),
                  child: Row(
                    children: [
                      Icon(Icons.account_balance, color: colors.primary),
                      SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Select Bank',
                              style: TextStyle(
                                fontSize: 12,
                                color: colors.onSurfaceVariant,
                              ),
                            ),
                            Text(
                              _selectedBank ?? 'Tap to select your bank',
                              style: theme.textTheme.bodyMedium?.copyWith(
                                fontWeight: FontWeight.w500,
                              ),
                            ),
                          ],
                        ),
                      ),
                      Icon(Icons.arrow_drop_down, color: colors.onSurface),
                    ],
                  ),
                ),
              ),
              SizedBox(height: 16),

              // Account Number
              TextFormField(
                controller: _accountNumberController,
                keyboardType: TextInputType.number,
                decoration: InputDecoration(
                  labelText: 'Account Number',
                  hintText: 'Your account number',
                  prefixIcon: Icon(Icons.numbers),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Required';
                  }
                  if (value.length < 8) {
                    return 'Invalid account number';
                  }
                  return null;
                },
              ),
              SizedBox(height: 16),

              // Account Holder Name
              TextFormField(
                controller: _accountHolderController,
                textCapitalization: TextCapitalization.words,
                decoration: InputDecoration(
                  labelText: 'Account Holder Name',
                  hintText: 'Name on the account',
                  prefixIcon: Icon(Icons.person),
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
              SizedBox(height: 16),

              // Branch Code
              TextFormField(
                controller: _branchCodeController,
                keyboardType: TextInputType.number,
                decoration: InputDecoration(
                  labelText: 'Branch Code',
                  hintText: '6-digit branch code',
                  prefixIcon: Icon(Icons.business),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Required';
                  }
                  if (value.length != 6) {
                    return 'Branch code must be 6 digits';
                  }
                  return null;
                },
              ),
              SizedBox(height: 24),

              // Terms and Conditions
              CheckboxListTile(
                title: RichText(
                  text: TextSpan(
                    text: 'I understand that payment will be verified within 24-72 hours. My enrollment will be activated only after payment confirmation. ',
                    style: TextStyle(fontSize: 12, color: colors.onSurface),
                    children: [
                      TextSpan(
                        text: 'Read Terms',
                        style: TextStyle(
                          color: colors.primary,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ],
                  ),
                ),
                value: _agreedToTerms,
                onChanged: (value) {
                  setState(() => _agreedToTerms = value ?? false);
                },
                controlAffinity: ListTileControlAffinity.leading,
                contentPadding: EdgeInsets.zero,
                activeColor: colors.primary,
              ),
              SizedBox(height: 24),

              // Action Buttons
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: _copyBankDetails,
                      icon: Icon(Icons.copy),
                      label: Text('Copy Details'),
                      style: OutlinedButton.styleFrom(
                        foregroundColor: colors.primary,
                        side: BorderSide(color: colors.primary),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(8),
                        ),
                        padding: EdgeInsets.symmetric(vertical: 16),
                      ),
                    ),
                  ),
                  SizedBox(width: 16),
                  Expanded(
                    flex: 2,
                    child: ElevatedButton.icon(
                      onPressed: _agreedToTerms ? _submitBankDetails : null,
                      icon: _isLoading
                          ? SizedBox(
                              height: 20,
                              width: 20,
                              child: CircularProgressIndicator(
                                strokeWidth: 2,
                                color: colors.onPrimary,
                              ),
                            )
                          : Icon(Icons.check),
                      label: Text('I\'ve Made Payment'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: colors.primary,
                        foregroundColor: colors.onPrimary,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(8),
                        ),
                        padding: EdgeInsets.symmetric(vertical: 16),
                        elevation: 2,
                      ),
                    ),
                  ),
                ],
              ),
              SizedBox(height: 16),

              // Payment Status Banner
              if (_bankDetailsCopied)
                Container(
                  padding: EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: Colors.green.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(8),
                    border: Border.all(color: Colors.green.withOpacity(0.3)),
                  ),
                  child: Row(
                    children: [
                      Icon(Icons.check_circle, color: Colors.green, size: 20),
                      SizedBox(width: 8),
                      Expanded(
                        child: Text(
                          'Payment verification in progress. You will be notified once confirmed.',
                          style: TextStyle(
                            fontSize: 12,
                            color: Colors.green.shade800,
                            fontWeight: FontWeight.w500,
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              SizedBox(height: 16),

              // Security Footer
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(Icons.security, size: 16, color: colors.onSurfaceVariant),
                  SizedBox(width: 8),
                  Text(
                    'Secure bank transfer | SSL encrypted',
                    style: TextStyle(
                      fontSize: 12,
                      color: colors.onSurfaceVariant,
                    ),
                  ),
                ],
              ),
              SizedBox(height: 8),
              Center(
                child: Text(
                  'Payment reference valid for 72 hours',
                  style: TextStyle(
                    fontSize: 11,
                    color: colors.onSurfaceVariant,
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildInstructionStep(String number, String text) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 24,
            height: 24,
            decoration: BoxDecoration(
              color: Theme.of(context).colorScheme.primary.withOpacity(0.2),
              shape: BoxShape.circle,
            ),
            child: Center(
              child: Text(
                number,
                style: TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.bold,
                  color: Theme.of(context).colorScheme.primary,
                ),
              ),
            ),
          ),
          SizedBox(width: 12),
          Expanded(
            child: Text(
              text,
              style: TextStyle(
                fontSize: 13,
                color: Theme.of(context).colorScheme.onSurface,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildDetailRow(
    String label,
    String value,
    IconData icon, {
    VoidCallback? onCopy,
  }) {
    return Row(
      children: [
        Icon(icon, size: 18, color: Theme.of(context).colorScheme.onSurfaceVariant),
        SizedBox(width: 12),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                label,
                style: TextStyle(
                  fontSize: 11,
                  color: Theme.of(context).colorScheme.onSurfaceVariant,
                  fontWeight: FontWeight.w500,
                ),
              ),
              SizedBox(height: 2),
              Text(
                value,
                style: TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                  fontFamily: 'monospace',
                ),
              ),
            ],
          ),
        ),
        if (onCopy != null)
          IconButton(
            icon: Icon(Icons.copy, size: 18),
            onPressed: onCopy,
            padding: EdgeInsets.zero,
            constraints: BoxConstraints(),
          ),
      ],
    );
  }
}
