import 'package:flutter/material.dart';
import 'package:intl_phone_number_input/intl_phone_number_input.dart';
import '../../../data/models/learnership.dart';
import '../../../core/api/api_client.dart';
import '../../widgets/enrollment/company_enrollment_form.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import '../../blocs/student_portal/location_bloc.dart';
import '../../widgets/student_portal/cascading_location_dropdowns.dart';
import '../../../data/models/location.dart' as location_models;

class MultiStepLearnershipEnrollmentModal extends StatefulWidget {
  final Learnership learnership;
  final VoidCallback? onEnrollmentComplete;

  const MultiStepLearnershipEnrollmentModal({
    super.key,
    required this.learnership,
    this.onEnrollmentComplete,
  });

  @override
  State<MultiStepLearnershipEnrollmentModal> createState() =>
      _MultiStepLearnershipEnrollmentModalState();
}

class _MultiStepLearnershipEnrollmentModalState
    extends State<MultiStepLearnershipEnrollmentModal> {
  int _currentStep = 0;
  int _quantity = 1;
  bool _isCorporate = false;
  int _currentLearnerIndex = 0;
  List<LearnerFormData> _learners = [];
  bool _isSubmitting = false;
  Map<String, dynamic>? _companyData;

  @override
  void initState() {
    super.initState();
    _learners.add(LearnerFormData());
  }

  @override
  void dispose() {
    for (var learner in _learners) {
      learner.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Dialog(
      backgroundColor: Colors.transparent,
      insetPadding: const EdgeInsets.all(16),
      child: Container(
        constraints: const BoxConstraints(maxWidth: 800, maxHeight: 900),
        decoration: BoxDecoration(
          color: colors.surface,
          borderRadius: BorderRadius.circular(16),
        ),
        child: Column(
          children: [
            Container(
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                color: colors.primaryContainer,
                borderRadius:
                    const BorderRadius.vertical(top: Radius.circular(16)),
              ),
              child: Row(
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Learnership Enrollment',
                          style: theme.textTheme.titleLarge?.copyWith(
                            fontWeight: FontWeight.bold,
                            color: colors.onPrimaryContainer,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          widget.learnership.title,
                          style: theme.textTheme.bodyMedium?.copyWith(
                            color: colors.onPrimaryContainer
                                .withValues(alpha: 0.8),
                          ),
                        ),
                      ],
                    ),
                  ),
                  IconButton(
                    icon: const Icon(Icons.close),
                    onPressed: () => Navigator.of(context).pop(),
                    color: colors.onPrimaryContainer,
                  ),
                ],
              ),
            ),
            _buildProgressIndicator(colors),
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(24),
                child: _buildStepContent(theme, colors),
              ),
            ),
            _buildNavigationButtons(colors),
          ],
        ),
      ),
    );
  }

  Widget _buildProgressIndicator(ColorScheme colors) {
    final steps = _isCorporate ? 4 : 3;
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 16, horizontal: 24),
      decoration: BoxDecoration(
        color: colors.surfaceContainerHighest.withValues(alpha: 0.3),
        border: Border(bottom: BorderSide(color: colors.outlineVariant)),
      ),
      child: Row(
        children: [
          _buildStepIndicator(0, 'Quantity', colors),
          _buildStepDivider(colors),
          _buildStepIndicator(1, 'Type', colors),
          if (_isCorporate) ...[
            _buildStepDivider(colors),
            _buildStepIndicator(2, 'Company', colors),
          ],
          _buildStepDivider(colors),
          _buildStepIndicator(_isCorporate ? 3 : 2, 'Learners', colors),
          _buildStepDivider(colors),
          _buildStepIndicator(_isCorporate ? 4 : 3, 'Review', colors),
        ],
      ),
    );
  }

  Widget _buildStepIndicator(int step, String label, ColorScheme colors) {
    final isActive = _currentStep == step;
    final isCompleted = _currentStep > step;

    return Expanded(
      child: Column(
        children: [
          Container(
            width: 32,
            height: 32,
            decoration: BoxDecoration(
              color: isCompleted
                  ? colors.primary
                  : isActive
                      ? colors.primary
                      : colors.surfaceContainerHighest,
              shape: BoxShape.circle,
              border: Border.all(
                color: isActive ? colors.primary : colors.outline,
                width: 2,
              ),
            ),
            child: Center(
              child: isCompleted
                  ? Icon(Icons.check, color: colors.onPrimary, size: 18)
                  : Text(
                      '${step + 1}',
                      style: TextStyle(
                        color: isActive ? colors.onPrimary : colors.onSurface,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
            ),
          ),
          const SizedBox(height: 4),
          Text(
            label,
            style: TextStyle(
              fontSize: 11,
              color: isActive ? colors.primary : colors.onSurface,
              fontWeight: isActive ? FontWeight.w600 : FontWeight.normal,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildStepDivider(ColorScheme colors) {
    return Container(
      width: 20,
      height: 2,
      color: colors.outlineVariant,
      margin: const EdgeInsets.only(bottom: 20),
    );
  }

  Widget _buildStepContent(ThemeData theme, ColorScheme colors) {
    switch (_currentStep) {
      case 0:
        return _buildQuantitySelection(theme, colors);
      case 1:
        return _buildEnrollmentTypeSelection(theme, colors);
      case 2:
        return _isCorporate
            ? _buildCompanyForm(theme, colors)
            : _buildLearnerInformation(theme, colors);
      case 3:
        return _isCorporate
            ? _buildLearnerInformation(theme, colors)
            : _buildReviewAndSubmit(theme, colors);
      case 4:
        return _buildReviewAndSubmit(theme, colors);
      default:
        return const SizedBox.shrink();
    }
  }

  Widget _buildQuantitySelection(ThemeData theme, ColorScheme colors) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'How many participants?',
          style: theme.textTheme.headlineSmall?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 8),
        Text(
          'Select the number of people you want to enroll in this learnership.',
          style: theme.textTheme.bodyMedium?.copyWith(
            color: colors.onSurface,
          ),
        ),
        const SizedBox(height: 24),
        Row(
          children: [
            IconButton.filled(
              onPressed:
                  _quantity > 1 ? () => setState(() => _quantity--) : null,
              icon: const Icon(Icons.remove),
            ),
            const SizedBox(width: 16),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
              decoration: BoxDecoration(
                color: colors.primaryContainer,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                '$_quantity',
                style: theme.textTheme.headlineMedium?.copyWith(
                  fontWeight: FontWeight.bold,
                  color: colors.onPrimaryContainer,
                ),
              ),
            ),
            const SizedBox(width: 16),
            IconButton.filled(
              onPressed:
                  _quantity < 50 ? () => setState(() => _quantity++) : null,
              icon: const Icon(Icons.add),
            ),
          ],
        ),
        const SizedBox(height: 24),
        Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: colors.surfaceContainerHighest.withValues(alpha: 0.5),
            borderRadius: BorderRadius.circular(8),
            border: Border.all(color: colors.outline.withValues(alpha: 0.2)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(Icons.info_outline, size: 20, color: colors.primary),
                  const SizedBox(width: 8),
                  Text(
                    'Learnership Details',
                    style: TextStyle(
                      fontWeight: FontWeight.w600,
                      color: colors.primary,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              _buildInfoRow('Duration', widget.learnership.formattedDuration,
                  Icons.schedule),
              const SizedBox(height: 8),
              _buildInfoRow('NQF Level', widget.learnership.nqfLevel ?? 'N/A',
                  Icons.workspace_premium),
              const SizedBox(height: 8),
              _buildInfoRow('Location', widget.learnership.displayLocation,
                  Icons.location_on),
              if (widget.learnership.stipendAmount != null) ...[
                const SizedBox(height: 8),
                _buildInfoRow('Stipend', widget.learnership.formattedStipend,
                    Icons.attach_money),
              ],
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildInfoRow(String label, String value, IconData icon) {
    return Row(
      children: [
        Icon(icon, size: 16, color: Colors.grey[600]),
        const SizedBox(width: 8),
        Text(
          '$label: ',
          style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w500),
        ),
        Text(
          value,
          style: const TextStyle(fontSize: 13),
        ),
      ],
    );
  }

  Widget _buildEnrollmentTypeSelection(ThemeData theme, ColorScheme colors) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Enrollment Type',
          style: theme.textTheme.headlineSmall?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 8),
        Text(
          'Are you enrolling as an individual or on behalf of a company?',
          style: theme.textTheme.bodyMedium?.copyWith(
            color: colors.onSurface,
          ),
        ),
        const SizedBox(height: 24),
        _buildEnrollmentTypeCard(
          title: 'Individual Enrollment',
          subtitle: 'Enroll yourself or individuals',
          icon: Icons.person,
          isSelected: !_isCorporate,
          onTap: () => setState(() => _isCorporate = false),
          colors: colors,
        ),
        const SizedBox(height: 16),
        _buildEnrollmentTypeCard(
          title: 'Corporate Enrollment',
          subtitle: 'Enroll multiple employees under a company',
          icon: Icons.business,
          isSelected: _isCorporate,
          onTap: () => setState(() => _isCorporate = true),
          colors: colors,
        ),
      ],
    );
  }

  Widget _buildEnrollmentTypeCard({
    required String title,
    required String subtitle,
    required IconData icon,
    required bool isSelected,
    required VoidCallback onTap,
    required ColorScheme colors,
  }) {
    return InkWell(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: isSelected
              ? colors.primaryContainer
              : colors.surfaceContainerHighest.withValues(alpha: 0.3),
          borderRadius: BorderRadius.circular(12),
          border: Border.all(
            color: isSelected
                ? colors.primary
                : colors.outline.withValues(alpha: 0.5),
            width: 2,
          ),
        ),
        child: Row(
          children: [
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: isSelected
                    ? colors.primary
                    : colors.surfaceContainerHighest,
                shape: BoxShape.circle,
              ),
              child: Icon(
                icon,
                color: isSelected ? colors.onPrimary : colors.onSurface,
                size: 28,
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                      color: isSelected
                          ? colors.onPrimaryContainer
                          : colors.onSurface,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    subtitle,
                    style: TextStyle(
                      fontSize: 13,
                      color: isSelected
                          ? colors.onPrimaryContainer.withValues(alpha: 0.7)
                          : colors.onSurface,
                    ),
                  ),
                ],
              ),
            ),
            if (isSelected)
              Icon(Icons.check_circle, color: colors.primary, size: 28),
          ],
        ),
      ),
    );
  }

  Widget _buildCompanyForm(ThemeData theme, ColorScheme colors) {
    return CompanyEnrollmentForm(
      programmeId: widget.learnership.id,
      programmeTitle: widget.learnership.title,
      onSubmit: (companyData) {
        setState(() {
          _companyData = companyData;
          _currentStep++;
        });
      },
      onCancel: () => setState(() => _currentStep--),
    );
  }

  Widget _buildLearnerInformation(ThemeData theme, ColorScheme colors) {
    final learnerData = _learners[_currentLearnerIndex];
    final learnerNumber = _currentLearnerIndex + 1;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(
              'Learner $learnerNumber of $_quantity',
              style: theme.textTheme.headlineSmall?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            if (_quantity > 1)
              Container(
                padding:
                    const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                decoration: BoxDecoration(
                  color: colors.primaryContainer,
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Text(
                  'Step $learnerNumber/$_quantity',
                  style: TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                    color: colors.onPrimaryContainer,
                  ),
                ),
              ),
          ],
        ),
        const SizedBox(height: 8),
        Text(
          'Please provide complete information for this learner.',
          style: theme.textTheme.bodyMedium?.copyWith(
            color: colors.onSurface,
          ),
        ),
        const SizedBox(height: 24),
        LearnerInformationForm(learnerData: learnerData),
      ],
    );
  }

  Widget _buildReviewAndSubmit(ThemeData theme, ColorScheme colors) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Review & Submit',
          style: theme.textTheme.headlineSmall?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 8),
        Text(
          'Please review your enrollment details before submitting.',
          style: theme.textTheme.bodyMedium?.copyWith(
            color: colors.onSurface,
          ),
        ),
        const SizedBox(height: 24),
        Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: colors.primaryContainer.withValues(alpha: 0.3),
            borderRadius: BorderRadius.circular(8),
            border: Border.all(color: colors.primary.withValues(alpha: 0.3)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Learnership Details',
                style: TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                  color: colors.primary,
                ),
              ),
              const SizedBox(height: 12),
              Text(widget.learnership.title,
                  style: const TextStyle(fontWeight: FontWeight.w600)),
              const SizedBox(height: 4),
              Text(
                  '${widget.learnership.formattedDuration} • ${widget.learnership.displayLocation}'),
              if (widget.learnership.nqfLevel != null)
                Text('NQF Level: ${widget.learnership.nqfLevel}'),
            ],
          ),
        ),
        const SizedBox(height: 16),
        if (_isCorporate && _companyData != null) ...[
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: colors.primaryContainer.withValues(alpha: 0.2),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Company Details',
                    style: theme.textTheme.titleMedium
                        ?.copyWith(fontWeight: FontWeight.w600)),
                const SizedBox(height: 8),
                Text('Company: ${_companyData!['company_name']}'),
                Text('Contact: ${_companyData!['company_contact_person']}'),
                Text('Email: ${_companyData!['company_email']}'),
                Text('Learners: ${_companyData!['number_of_learners']}'),
              ],
            ),
          ),
          const SizedBox(height: 24),
        ],
        Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: colors.surfaceContainerHighest.withValues(alpha: 0.5),
            borderRadius: BorderRadius.circular(8),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Enrollment Summary',
                style: TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                  color: colors.onSurface,
                ),
              ),
              const SizedBox(height: 12),
              _buildSummaryRow(
                  'Enrollment Type', _isCorporate ? 'Corporate' : 'Individual'),
              _buildSummaryRow('Total Participants', '$_quantity'),
            ],
          ),
        ),
        const SizedBox(height: 16),
        Text(
          'Participants',
          style: theme.textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 12),
        ..._learners.asMap().entries.map((entry) {
          final index = entry.key;
          final learner = entry.value;
          return Container(
            margin: const EdgeInsets.only(bottom: 8),
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: colors.surface,
              borderRadius: BorderRadius.circular(8),
              border: Border.all(color: colors.outlineVariant),
            ),
            child: Row(
              children: [
                CircleAvatar(
                  backgroundColor: colors.primary.withValues(alpha: 0.1),
                  child: Text(
                    '${index + 1}',
                    style: TextStyle(
                      color: colors.primary,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        learner.fullNameController.text,
                        style: const TextStyle(fontWeight: FontWeight.w600),
                      ),
                      Text(
                        learner.emailController.text,
                        style: TextStyle(
                          fontSize: 13,
                          color: colors.onSurface,
                        ),
                      ),
                    ],
                  ),
                ),
                Icon(Icons.check_circle, color: colors.primary, size: 20),
              ],
            ),
          );
        }).toList(),
      ],
    );
  }

  Widget _buildSummaryRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: const TextStyle(fontWeight: FontWeight.w500)),
          Text(value),
        ],
      ),
    );
  }

  Widget _buildNavigationButtons(ColorScheme colors) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: colors.surface,
        border: Border(top: BorderSide(color: colors.outlineVariant)),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          if (_currentStep > 0)
            TextButton(
              onPressed: _isSubmitting ? null : _previousStep,
              child: const Text('Back'),
              style: TextButton.styleFrom(
                foregroundColor: colors.primary,
                padding:
                    const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                textStyle: const TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                ),
              ),
            )
          else
            const SizedBox.shrink(),
          ElevatedButton.icon(
            onPressed: _isSubmitting ? null : _handleNextButton,
            icon: _isSubmitting
                ? const SizedBox(
                    width: 18,
                    height: 18,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : Icon(_currentStep == (_isCorporate ? 4 : 3)
                    ? Icons.check
                    : Icons.arrow_forward),
            label: Text(
              _currentStep == (_isCorporate ? 4 : 3)
                  ? 'Submit Enrollment'
                  : _currentStep == (_isCorporate ? 3 : 2) &&
                          _currentLearnerIndex < _quantity - 1
                      ? 'Next Learner'
                      : 'Next',
            ),
            style: ElevatedButton.styleFrom(
              backgroundColor: colors.primary,
              foregroundColor: colors.onPrimary,
              padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
              textStyle: const TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
        ],
      ),
    );
  }

  void _previousStep() {
    if (_currentStep == 0) return;
    if (_currentStep == 3 && _isCorporate) {
      setState(() => _currentStep = 2);
    } else if (_currentStep == (_isCorporate ? 3 : 2) &&
        _currentLearnerIndex > 0) {
      setState(() => _currentLearnerIndex--);
    } else {
      setState(() {
        _currentStep--;
        if (_currentStep == (_isCorporate ? 3 : 2)) _currentLearnerIndex = 0;
      });
    }
  }

  void _handleNextButton() {
    if (_currentStep == 0) {
      if (_quantity < 1) {
        _showError('Please select at least one participant');
        return;
      }
      // Adjust learners list
      while (_learners.length < _quantity) {
        _learners.add(LearnerFormData());
      }
      while (_learners.length > _quantity) {
        _learners.removeLast().dispose();
      }
      setState(() => _currentStep = 1);
    } else if (_currentStep == 1) {
      setState(() => _currentStep = _isCorporate ? 2 : 2);
    } else if (_currentStep == 2 && _isCorporate) {
      // Validate company data before proceeding
      if (_companyData == null || !_validateCompanyData()) {
        _showError('Please complete all required company information');
        return;
      }
      setState(() => _currentStep = 3);
    } else if (_currentStep == (_isCorporate ? 3 : 2)) {
      if (!_learners[_currentLearnerIndex].validate()) {
        _showError('Please complete all required fields for this learner');
        return;
      }
      if (_currentLearnerIndex < _quantity - 1) {
        setState(() => _currentLearnerIndex++);
      } else {
        setState(() => _currentStep = _isCorporate ? 4 : 3);
      }
    } else if (_currentStep == (_isCorporate ? 4 : 3)) {
      _submitEnrollment();
    }
  }

  void _showError(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: Theme.of(context).colorScheme.error,
      ),
    );
  }

  bool _validateCompanyData() {
    if (_companyData == null) return false;

    // Validate required fields for invoicing
    final requiredFields = [
      'name',
      'registration_number',
      'tax_number',
      'email',
      'phone',
      'address',
      'city',
      'country',
      'postal_code',
      'billing_contact_name',
      'billing_contact_email',
      'billing_contact_phone',
    ];

    for (final field in requiredFields) {
      if (_companyData![field] == null ||
          _companyData![field].toString().trim().isEmpty) {
        return false;
      }
    }

    return true;
  }

  Future<void> _submitEnrollment() async {
    setState(() {
      _isSubmitting = true;
    });

    try {
      if (_isCorporate) {
        await _submitBulkEnrollment();
      } else {
        await _submitIndividualEnrollments();
      }

      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Enrollment submitted successfully!'),
          backgroundColor: Colors.green,
        ),
      );
      Navigator.of(context).pop();

      if (widget.onEnrollmentComplete != null) {
        widget.onEnrollmentComplete!();
      }
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Failed to submit enrollment: $e'),
          backgroundColor: Colors.red,
        ),
      );
    } finally {
      if (mounted) {
        setState(() {
          _isSubmitting = false;
        });
      }
    }
  }

  Future<void> _submitIndividualEnrollments() async {
    for (var learner in _learners) {
      final enrollmentData = {
        'enrollment_type': 'learnership',
        'training_id': widget.learnership.id,
        'learner_full_name': learner.fullNameController.text,
        'learner_email': learner.emailController.text,
        'learner_phone': learner.phoneController.text,
        'learner_id_number': learner.idNumberController.text,
        'learner_dob': learner.dobController.text,
        'learner_gender': learner.selectedGender,
        'learner_address': learner.addressController.text,
        'learner_state': learner.selectedState?.id,
        'learner_city': learner.selectedCity?.id,
        'learner_country': learner.selectedCountry?.id,
        'learner_postal_code': learner.postalCodeController.text,
        'current_occupation': learner.occupationController.text,
        'education_level': learner.selectedEducationLevel,
        'institution': learner.institutionController.text,
        'emergency_contact_name': learner.emergencyNameController.text,
        'emergency_contact_phone': learner.emergencyPhoneController.text,
        'emergency_contact_relationship': learner.selectedEmergencyRelationship,
        'dietary_requirements': learner.dietaryController.text,
        'accessibility_needs': learner.accessibilityController.text,
        'additional_notes': learner.notesController.text,
        'enrollment_fee': 0.0,
        'currency': widget.learnership.currency ?? 'USD',
        'final_amount': 0.0,
        'terms_accepted': learner.termsAccepted,
      };
      await ApiClient.post('/api/v1/payments/enrollments/',
          data: enrollmentData);
    }
  }

  Future<void> _submitBulkEnrollment() async {
    final learnersData = _learners
        .map((learner) => {
              'full_name': learner.fullNameController.text,
              'email': learner.emailController.text,
              'phone': learner.phoneController.text,
              'id_number': learner.idNumberController.text,
              'dob': learner.dobController.text,
              'gender': learner.selectedGender,
              'address': learner.addressController.text,
              'state': learner.selectedState?.id,
              'city': learner.selectedCity?.id,
              'country': learner.selectedCountry?.id,
              'postal_code': learner.postalCodeController.text,
              'occupation': learner.occupationController.text,
              'education_level': learner.selectedEducationLevel,
              'institution': learner.institutionController.text,
              'emergency_contact_name': learner.emergencyNameController.text,
              'emergency_contact_phone': learner.emergencyPhoneController.text,
              'emergency_contact_relationship':
                  learner.selectedEmergencyRelationship,
              'dietary_requirements': learner.dietaryController.text,
              'accessibility_needs': learner.accessibilityController.text,
              'additional_notes': learner.notesController.text,
            })
        .toList();

    final bulkEnrollmentData = {
      'enrollment_type': 'learnership',
      'training_id': widget.learnership.id,
      'company_id': null,
      'total_learners': _learners.length,
      'total_amount': 0.0,
      'currency': widget.learnership.currency ?? 'USD',
      'contact_name': _companyData?['company_contact_person'] ?? '',
      'contact_email': _companyData?['company_email'] ?? '',
      'contact_phone': _companyData?['company_phone'] ?? '',
      'learners': learnersData,
    };

    await ApiClient.post('/api/v1/payments/bulk-enrollments/',
        data: bulkEnrollmentData);
  }
}

class LearnerFormData {
  final fullNameController = TextEditingController();
  final emailController = TextEditingController();
  final phoneController = TextEditingController();
  final idNumberController = TextEditingController();
  final dobController = TextEditingController();
  String? selectedGender;
  final addressController = TextEditingController();
  location_models.Country? selectedCountry;
  location_models.State? selectedState;
  location_models.City? selectedCity;
  String phoneIsoCode = 'ZA';
  String emergencyPhoneIsoCode = 'ZA';
  String? phoneCode;
  final postalCodeController = TextEditingController();
  final occupationController = TextEditingController();
  String? selectedEducationLevel;
  final institutionController = TextEditingController();
  final emergencyNameController = TextEditingController();
  final emergencyPhoneController = TextEditingController();
  String? selectedEmergencyRelationship;
  final dietaryController = TextEditingController();
  final accessibilityController = TextEditingController();
  final notesController = TextEditingController();
  bool termsAccepted = false;

  bool validate() {
    return fullNameController.text.isNotEmpty &&
        emailController.text.isNotEmpty &&
        phoneController.text.isNotEmpty &&
        idNumberController.text.isNotEmpty &&
        dobController.text.isNotEmpty &&
        selectedGender != null &&
        addressController.text.isNotEmpty &&
        selectedCountry != null &&
        selectedState != null &&
        selectedCity != null &&
        postalCodeController.text.isNotEmpty &&
        occupationController.text.isNotEmpty &&
        selectedEducationLevel != null &&
        institutionController.text.isNotEmpty &&
        emergencyNameController.text.isNotEmpty &&
        emergencyPhoneController.text.isNotEmpty &&
        selectedEmergencyRelationship != null &&
        termsAccepted;
  }

  void dispose() {
    fullNameController.dispose();
    emailController.dispose();
    phoneController.dispose();
    idNumberController.dispose();
    dobController.dispose();
    addressController.dispose();
    postalCodeController.dispose();
    occupationController.dispose();
    institutionController.dispose();
    emergencyNameController.dispose();
    emergencyPhoneController.dispose();
    dietaryController.dispose();
    accessibilityController.dispose();
    notesController.dispose();
  }

  String? validatePhone(String? value) {
    if (value == null || value.isEmpty) return 'Phone number is required';
    String digitsOnly = value.replaceAll(RegExp(r'\D'), '');
    int targetLength = selectedCountry?.phoneLength ?? 10;
    if (digitsOnly.length != targetLength) {
      return 'Must be exactly $targetLength digits (including country code)';
    }
    return null;
  }
}

class LearnerInformationForm extends StatefulWidget {
  final LearnerFormData learnerData;

  const LearnerInformationForm({
    super.key,
    required this.learnerData,
  });

  @override
  State<LearnerInformationForm> createState() => _LearnerInformationFormState();
}

class _LearnerInformationFormState extends State<LearnerInformationForm> {
  @override
  Widget build(BuildContext context) {
    final learnerData = widget.learnerData;
    final colors = Theme.of(context).colorScheme;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _buildSectionHeader('Personal Information', Icons.person),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.fullNameController,
          label: 'Full Name *',
          icon: Icons.person_outline,
        ),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.emailController,
          label: 'Email Address *',
          icon: Icons.email_outlined,
          keyboardType: TextInputType.emailAddress,
        ),
        const SizedBox(height: 12),
        InternationalPhoneNumberInput(
          key: ValueKey('learner_phone_${learnerData.phoneIsoCode}'),
          onInputChanged: (PhoneNumber number) {
            learnerData.phoneIsoCode =
                number.isoCode ?? learnerData.phoneIsoCode;
            learnerData.phoneController.text = number.phoneNumber ?? '';
          },
          selectorConfig: const SelectorConfig(
            selectorType: PhoneInputSelectorType.DROPDOWN,
            showFlags: true,
            setSelectorButtonAsPrefixIcon: true,
          ),
          ignoreBlank: false,
          autoValidateMode: AutovalidateMode.onUserInteraction,
          initialValue: PhoneNumber(isoCode: learnerData.phoneIsoCode),
          textFieldController: learnerData.phoneController,
          formatInput: true,
          keyboardType: const TextInputType.numberWithOptions(
            signed: true,
            decimal: true,
          ),
          inputDecoration: const InputDecoration(
            labelText: 'Phone Number *',
            border: OutlineInputBorder(),
            prefixIcon: Icon(Icons.phone_outlined),
          ),
        ),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.idNumberController,
          label: 'ID/Passport Number *',
          icon: Icons.badge_outlined,
        ),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.dobController,
          label: 'Date of Birth (YYYY-MM-DD) *',
          icon: Icons.calendar_today_outlined,
          hint: 'e.g., 1990-01-15',
        ),
        const SizedBox(height: 12),
        _buildDropdown(
          value: learnerData.selectedGender,
          label: 'Gender *',
          icon: Icons.wc_outlined,
          items: ['Male', 'Female', 'Other', 'Prefer not to say'],
          onChanged: (value) {
            setState(() {
              learnerData.selectedGender = value;
            });
          },
        ),
        const SizedBox(height: 24),
        _buildSectionHeader('Address Information', Icons.location_on),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.addressController,
          label: 'Physical Address *',
          icon: Icons.home_outlined,
        ),
        const SizedBox(height: 12),
        BlocProvider(
          create: (context) => LocationBloc(),
          child: CascadingLocationDropdowns(
            key: ObjectKey(learnerData),
            isRequired: true,
            initialCountry: learnerData.selectedCountry,
            initialState: learnerData.selectedState,
            initialCity: learnerData.selectedCity,
            onLocationChanged: (country, state, city) {
              setState(() {
                learnerData.selectedCountry = country;
                learnerData.selectedState = state;
                learnerData.selectedCity = city;

                if (country != null) {
                  learnerData.phoneIsoCode = country.code;
                  learnerData.emergencyPhoneIsoCode = country.code;
                }
              });
            },
          ),
        ),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.postalCodeController,
          label: 'Postal Code *',
          icon: Icons.markunread_mailbox_outlined,
        ),
        const SizedBox(height: 24),
        _buildSectionHeader('Professional Information', Icons.work),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.occupationController,
          label: 'Current Occupation *',
          icon: Icons.work_outline,
        ),
        const SizedBox(height: 12),
        _buildDropdown(
          value: learnerData.selectedEducationLevel,
          label: 'Education Level *',
          icon: Icons.school_outlined,
          items: [
            'High School',
            'Some College',
            'Associate Degree',
            'Bachelor\'s Degree',
            'Master\'s Degree',
            'Doctorate',
            'Other',
          ],
          onChanged: (value) {
            setState(() {
              learnerData.selectedEducationLevel = value;
            });
          },
        ),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.institutionController,
          label: 'Institution/Company *',
          icon: Icons.business_outlined,
        ),
        const SizedBox(height: 24),
        _buildSectionHeader('Emergency Contact', Icons.emergency),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.emergencyNameController,
          label: 'Emergency Contact Name *',
          icon: Icons.person_outline,
        ),
        const SizedBox(height: 12),
        InternationalPhoneNumberInput(
          key: ValueKey(
              'learner_emergency_phone_${learnerData.emergencyPhoneIsoCode}'),
          onInputChanged: (PhoneNumber number) {
            learnerData.emergencyPhoneIsoCode =
                number.isoCode ?? learnerData.emergencyPhoneIsoCode;
            learnerData.emergencyPhoneController.text =
                number.phoneNumber ?? '';
          },
          selectorConfig: const SelectorConfig(
            selectorType: PhoneInputSelectorType.DROPDOWN,
            showFlags: true,
            setSelectorButtonAsPrefixIcon: true,
          ),
          ignoreBlank: false,
          autoValidateMode: AutovalidateMode.onUserInteraction,
          initialValue: PhoneNumber(isoCode: learnerData.emergencyPhoneIsoCode),
          textFieldController: learnerData.emergencyPhoneController,
          formatInput: true,
          keyboardType: const TextInputType.numberWithOptions(
            signed: true,
            decimal: true,
          ),
          inputDecoration: const InputDecoration(
            labelText: 'Emergency Contact Phone *',
            border: OutlineInputBorder(),
            prefixIcon: Icon(Icons.phone_outlined),
          ),
        ),
        const SizedBox(height: 12),
        _buildDropdown(
          value: learnerData.selectedEmergencyRelationship,
          label: 'Relationship *',
          icon: Icons.family_restroom_outlined,
          items: ['Parent', 'Spouse', 'Sibling', 'Friend', 'Other'],
          onChanged: (value) {
            setState(() {
              learnerData.selectedEmergencyRelationship = value;
            });
          },
        ),
        const SizedBox(height: 24),
        _buildSectionHeader(
            'Additional Information (Optional)', Icons.info_outline),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.dietaryController,
          label: 'Dietary Requirements',
          icon: Icons.restaurant_outlined,
          maxLines: 2,
        ),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.accessibilityController,
          label: 'Accessibility Needs',
          icon: Icons.accessible_outlined,
          maxLines: 2,
        ),
        const SizedBox(height: 12),
        _buildTextField(
          controller: learnerData.notesController,
          label: 'Additional Notes',
          icon: Icons.note_outlined,
          maxLines: 3,
        ),
        const SizedBox(height: 24),
        CheckboxListTile(
          value: learnerData.termsAccepted,
          onChanged: (value) {
            setState(() {
              learnerData.termsAccepted = value ?? false;
            });
          },
          title: const Text('I accept the terms and conditions *'),
          subtitle: const Text('Required to complete enrollment'),
          controlAffinity: ListTileControlAffinity.leading,
          contentPadding: EdgeInsets.zero,
          activeColor: colors.primary,
        ),
      ],
    );
  }

  Widget _buildSectionHeader(String title, IconData icon) {
    final colors = Theme.of(context).colorScheme;
    return Row(
      children: [
        Icon(icon, color: colors.primary, size: 20),
        const SizedBox(width: 8),
        Text(
          title,
          style: TextStyle(
            fontSize: 16,
            fontWeight: FontWeight.w600,
            color: colors.primary,
          ),
        ),
      ],
    );
  }

  Widget _buildTextField({
    required TextEditingController controller,
    required String label,
    required IconData icon,
    TextInputType? keyboardType,
    int maxLines = 1,
    String? hint,
  }) {
    return TextField(
      controller: controller,
      decoration: InputDecoration(
        labelText: label,
        hintText: hint,
        border: const OutlineInputBorder(),
        prefixIcon: Icon(icon),
      ),
      keyboardType: keyboardType,
      maxLines: maxLines,
    );
  }

  Widget _buildDropdown({
    required String? value,
    required String label,
    required IconData icon,
    required List<String> items,
    required ValueChanged<String?> onChanged,
  }) {
    return DropdownButtonFormField<String>(
      initialValue: value,
      decoration: InputDecoration(
        labelText: label,
        border: const OutlineInputBorder(),
        prefixIcon: Icon(icon),
      ),
      items: items.map((item) {
        return DropdownMenuItem(
          value: item,
          child: Text(item),
        );
      }).toList(),
      onChanged: onChanged,
    );
  }
}
