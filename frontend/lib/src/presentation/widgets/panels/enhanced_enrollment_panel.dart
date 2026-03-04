// lib/src/presentation/widgets/panels/enhanced_enrollment_panel.dart

import 'package:flutter/material.dart';
import '../../../data/models/course.dart';
import '../../../core/api/api_client.dart';

/// Enhanced Enrollment Panel — multi-step enrollment dialog for cart checkout.
/// Supports both new and existing students.
/// For existing students it skips the personal information step.
class EnhancedEnrollmentPanel extends StatefulWidget {
  final List<Course> courses;
  final bool isExistingStudent;
  final Map<String, dynamic>? existingStudentData;
  final VoidCallback? onComplete;

  const EnhancedEnrollmentPanel({
    super.key,
    required this.courses,
    this.isExistingStudent = false,
    this.existingStudentData,
    this.onComplete,
  });

  @override
  State<EnhancedEnrollmentPanel> createState() =>
      _EnhancedEnrollmentPanelState();
}

class _EnhancedEnrollmentPanelState extends State<EnhancedEnrollmentPanel> {
  int _currentStep = 0;
  bool _isProcessing = false;
  double _total = 0.0;
  String? _selectedProvider;
  String _enrollmentType = 'individual';
  bool _isCorporate = false;

  // Personal info controllers (used for new students)
  final _firstNameController = TextEditingController();
  final _lastNameController = TextEditingController();
  final _emailController = TextEditingController();
  final _phoneController = TextEditingController();

  // Corporate info controllers
  final _companyNameController = TextEditingController();
  final _companyRegController = TextEditingController();

  final _formKey = GlobalKey<FormState>();

  @override
  void initState() {
    super.initState();
    _calculateTotal();
    if (widget.isExistingStudent && widget.existingStudentData != null) {
      final data = widget.existingStudentData!;
      _firstNameController.text =
          data['first_name']?.toString() ?? '';
      _lastNameController.text =
          data['last_name']?.toString() ?? '';
      _emailController.text =
          data['email']?.toString() ?? '';
    }
  }

  @override
  void dispose() {
    _firstNameController.dispose();
    _lastNameController.dispose();
    _emailController.dispose();
    _phoneController.dispose();
    _companyNameController.dispose();
    _companyRegController.dispose();
    super.dispose();
  }

  void _calculateTotal() {
    _total = widget.courses.fold(0.0, (sum, c) => sum + (c.price ?? 0.0));
  }

  String _getCourseTypeLabel(String type) {
    switch (type) {
      case 'learnership':
        return 'Learnership';
      case 'industry_training':
        return 'Industry Training';
      case 'masterclass':
        return 'Masterclass';
      case 'custom_selection':
        return 'Custom Selection';
      default:
        return type;
    }
  }

  Future<void> _submitEnrollment() async {
    setState(() => _isProcessing = true);
    try {
      for (final course in widget.courses) {
        await ApiClient.post('/api/v1/enrollments/', data: {
          'course_id': course.id,
          'enrollment_type': _enrollmentType,
          if (_isCorporate)
            'company_name': _companyNameController.text.trim(),
        });
      }
      if (mounted) {
        Navigator.pop(context);
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
              content: Text('Enrollment submitted successfully!')),
        );
        widget.onComplete?.call();
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: ${e.toString()}')),
        );
      }
    } finally {
      if (mounted) setState(() => _isProcessing = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Dialog(
      backgroundColor: colors.surface,
      insetPadding: const EdgeInsets.all(16),
      child: ConstrainedBox(
        constraints: BoxConstraints(
          maxWidth: 640,
          maxHeight: MediaQuery.of(context).size.height * 0.9,
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            // Header
            Container(
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                color: colors.primaryContainer.withValues(alpha: 0.3),
                borderRadius: const BorderRadius.vertical(
                    top: Radius.circular(12)),
              ),
              child: Row(
                children: [
                  Icon(Icons.school_outlined, color: colors.primary),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      'Complete Enrollment',
                      style: theme.textTheme.titleLarge
                          ?.copyWith(fontWeight: FontWeight.bold),
                    ),
                  ),
                  IconButton(
                    icon: const Icon(Icons.close),
                    onPressed: () => Navigator.pop(context),
                  ),
                ],
              ),
            ),

            // Stepper
            Flexible(
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(20),
                child: Form(
                  key: _formKey,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      // Step 1: Personal Info (skip for existing students)
                      if (!widget.isExistingStudent) ...[
                        Text(
                          'Personal Information',
                          style: theme.textTheme.titleMedium
                              ?.copyWith(fontWeight: FontWeight.bold),
                        ),
                        const SizedBox(height: 12),
                        Row(
                          children: [
                            Expanded(
                              child: TextFormField(
                                controller: _firstNameController,
                                decoration: const InputDecoration(
                                  labelText: 'First Name *',
                                  border: OutlineInputBorder(),
                                ),
                                validator: (v) => (v == null ||
                                        v.trim().isEmpty)
                                    ? 'Required'
                                    : null,
                              ),
                            ),
                            const SizedBox(width: 12),
                            Expanded(
                              child: TextFormField(
                                controller: _lastNameController,
                                decoration: const InputDecoration(
                                  labelText: 'Last Name *',
                                  border: OutlineInputBorder(),
                                ),
                                validator: (v) => (v == null ||
                                        v.trim().isEmpty)
                                    ? 'Required'
                                    : null,
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 12),
                        TextFormField(
                          controller: _emailController,
                          decoration: const InputDecoration(
                            labelText: 'Email *',
                            border: OutlineInputBorder(),
                          ),
                          validator: (v) =>
                              (v == null || !v.contains('@'))
                                  ? 'Enter a valid email'
                                  : null,
                        ),
                        const SizedBox(height: 12),
                        TextFormField(
                          controller: _phoneController,
                          decoration: const InputDecoration(
                            labelText: 'Phone',
                            border: OutlineInputBorder(),
                          ),
                        ),
                        const SizedBox(height: 20),
                      ] else ...[
                        // Existing student - show readonly info
                        Card(
                          child: Padding(
                            padding: const EdgeInsets.all(12),
                            child: Row(
                              children: [
                                const Icon(Icons.verified_user,
                                    color: Colors.green),
                                const SizedBox(width: 12),
                                Expanded(
                                  child: Column(
                                    crossAxisAlignment:
                                        CrossAxisAlignment.start,
                                    children: [
                                      Text(
                                        '${_firstNameController.text} ${_lastNameController.text}',
                                        style: theme.textTheme.titleSmall,
                                      ),
                                      Text(_emailController.text,
                                          style:
                                              theme.textTheme.bodySmall),
                                    ],
                                  ),
                                ),
                                const Text('Existing Student',
                                    style: TextStyle(
                                        color: Colors.green,
                                        fontWeight: FontWeight.bold)),
                              ],
                            ),
                          ),
                        ),
                        const SizedBox(height: 20),
                      ],

                      // Corporate toggle
                      SwitchListTile(
                        title: const Text('Corporate Enrollment'),
                        subtitle:
                            const Text('Enroll on behalf of a company'),
                        value: _isCorporate,
                        onChanged: (v) =>
                            setState(() => _isCorporate = v),
                      ),

                      if (_isCorporate) ...[
                        const SizedBox(height: 12),
                        TextFormField(
                          controller: _companyNameController,
                          decoration: const InputDecoration(
                            labelText: 'Company Name *',
                            border: OutlineInputBorder(),
                          ),
                          validator: (v) => _isCorporate &&
                                  (v == null || v.trim().isEmpty)
                              ? 'Required'
                              : null,
                        ),
                        const SizedBox(height: 12),
                        TextFormField(
                          controller: _companyRegController,
                          decoration: const InputDecoration(
                            labelText: 'Company Registration Number',
                            border: OutlineInputBorder(),
                          ),
                        ),
                      ],

                      const SizedBox(height: 24),

                      // Order summary
                      Text(
                        'Order Summary',
                        style: theme.textTheme.titleMedium
                            ?.copyWith(fontWeight: FontWeight.bold),
                      ),
                      const SizedBox(height: 12),
                      _buildCoursesListSummary(theme, colors),
                    ],
                  ),
                ),
              ),
            ),

            // Footer
            Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.end,
                children: [
                  TextButton(
                    onPressed: () => Navigator.pop(context),
                    child: const Text('Cancel'),
                  ),
                  const SizedBox(width: 12),
                  ElevatedButton(
                    onPressed: _isProcessing ? null : _submitEnrollment,
                    child: _isProcessing
                        ? const SizedBox(
                            width: 20,
                            height: 20,
                            child: CircularProgressIndicator(
                                strokeWidth: 2),
                          )
                        : Text(
                            'Enroll — \$${_total.toStringAsFixed(2)}'),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildSummaryRow(String label, String value,
      {bool isBold = false}) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label),
          Text(
            value,
            style: TextStyle(
              fontWeight:
                  isBold ? FontWeight.bold : FontWeight.normal,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCoursesListSummary(ThemeData theme, ColorScheme colors) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Selected Courses (${widget.courses.length})',
          style: theme.textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 12),
        ...widget.courses.map((course) => Card(
              margin: const EdgeInsets.only(bottom: 8),
              child: ListTile(
                dense: true,
                leading: ClipRRect(
                  borderRadius: BorderRadius.circular(4),
                  child: course.featureImageUrl != null
                      ? Image.network(
                          course.featureImageUrl!,
                          width: 40,
                          height: 40,
                          fit: BoxFit.cover,
                        )
                      : Container(
                          width: 40,
                          height: 40,
                          color: colors.surfaceContainerHighest,
                        ),
                ),
                title: Text(
                  course.displayTitle,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
                subtitle: Text(_getCourseTypeLabel(
                    course.courseType ?? 'custom_selection')),
                trailing: Text(
                    '\$${course.price?.toStringAsFixed(2) ?? '0.00'}'),
              ),
            )),
        const SizedBox(height: 12),
        Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: colors.primaryContainer.withValues(alpha: 0.3),
            borderRadius: BorderRadius.circular(8),
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'Total:',
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  color: colors.onSurface,
                ),
              ),
              Text(
                '\$${_total.toStringAsFixed(2)}',
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  fontSize: 18,
                  color: colors.primary,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}
