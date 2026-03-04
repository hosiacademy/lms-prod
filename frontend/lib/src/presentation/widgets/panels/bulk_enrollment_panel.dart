// lib/src/presentation/widgets/panels/bulk_enrollment_panel.dart

import 'package:flutter/material.dart';
import '../../../data/models/course.dart';
import '../../../core/api/api_client.dart';

/// Bulk Enrollment Panel — multi-step enrollment wizard for one or more courses.
/// Used by ShoppingCartPanel and CourseDetailsPanel.
class BulkEnrollmentPanel extends StatefulWidget {
  final List<Course> courses;
  final VoidCallback? onComplete;

  const BulkEnrollmentPanel({
    super.key,
    required this.courses,
    this.onComplete,
  });

  @override
  State<BulkEnrollmentPanel> createState() => _BulkEnrollmentPanelState();
}

class _BulkEnrollmentPanelState extends State<BulkEnrollmentPanel> {
  int _currentStep = 0;
  String _enrollmentType = 'individual';
  String? _selectedProvider;
  double _total = 0.0;

  final _companyNameController = TextEditingController();
  bool _isProcessing = false;

  @override
  void initState() {
    super.initState();
    _calculateTotal();
  }

  @override
  void dispose() {
    _companyNameController.dispose();
    super.dispose();
  }

  void _calculateTotal() {
    _total = widget.courses.fold(
        0.0, (sum, c) => sum + (c.price ?? 0.0));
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

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Scaffold(
      backgroundColor: colors.surface,
      appBar: AppBar(
        title: const Text('Enrollment'),
        backgroundColor: colors.surface,
        elevation: 0,
        leading: IconButton(
          icon: const Icon(Icons.close),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: Stepper(
        currentStep: _currentStep,
        onStepContinue: () {
          if (_currentStep < 2) {
            setState(() => _currentStep++);
          } else {
            _submitEnrollment();
          }
        },
        onStepCancel: () {
          if (_currentStep > 0) {
            setState(() => _currentStep--);
          }
        },
        controlsBuilder: (context, details) {
          return Padding(
            padding: const EdgeInsets.only(top: 16),
            child: Row(
              children: [
                ElevatedButton(
                  onPressed: _isProcessing ? null : details.onStepContinue,
                  child: _isProcessing
                      ? const SizedBox(
                          width: 16,
                          height: 16,
                          child:
                              CircularProgressIndicator(strokeWidth: 2),
                        )
                      : Text(
                          _currentStep < 2 ? 'Continue' : 'Submit'),
                ),
                const SizedBox(width: 12),
                if (_currentStep > 0)
                  TextButton(
                    onPressed: details.onStepCancel,
                    child: const Text('Back'),
                  ),
              ],
            ),
          );
        },
        steps: [
          Step(
            title: const Text('Select Courses'),
            isActive: _currentStep >= 0,
            state: _currentStep > 0
                ? StepState.complete
                : StepState.indexed,
            content: _buildStep1(),
          ),
          Step(
            title: const Text('Payment Method'),
            isActive: _currentStep >= 1,
            state: _currentStep > 1
                ? StepState.complete
                : StepState.indexed,
            content: _buildStep2(),
          ),
          Step(
            title: const Text('Confirm & Submit'),
            isActive: _currentStep >= 2,
            content: _buildStep3(),
          ),
        ],
      ),
    );
  }

  Widget _buildStep1() {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Selected Courses (${widget.courses.length})',
          style: theme.textTheme.titleMedium
              ?.copyWith(fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 12),
        ...widget.courses.map((course) => Card(
              margin: const EdgeInsets.only(bottom: 8),
              child: ListTile(
                leading: course.featureImageUrl != null
                    ? ClipRRect(
                        borderRadius: BorderRadius.circular(4),
                        child: Image.network(
                          course.featureImageUrl!,
                          width: 50,
                          height: 50,
                          fit: BoxFit.cover,
                        ),
                      )
                    : Container(
                        width: 50,
                        height: 50,
                        color: colors.surfaceContainerHighest,
                        child:
                            Icon(Icons.school, color: colors.onSurface),
                      ),
                title: Text(
                  course.displayTitle,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
                subtitle: Text(
                    '\$${course.price?.toStringAsFixed(2) ?? '0.00'}'),
              ),
            )),
      ],
    );
  }

  Widget _buildStep2() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Payment method selection will go here'),
        const SizedBox(height: 16),
        const Text(
            'TODO: Integrate with existing payment provider selection'),
      ],
    );
  }

  Widget _buildStep3() {
    final theme = Theme.of(context);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Order Summary',
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const Divider(),
                _buildSummaryRow('Enrollment Type:', _enrollmentType),
                _buildSummaryRow(
                    'Number of Courses:', widget.courses.length.toString()),
                _buildSummaryRow(
                    'Payment Method:', _selectedProvider ?? 'Not selected'),
                const Divider(),
                _buildSummaryRow(
                  'Total:',
                  '\$${_total.toStringAsFixed(2)}',
                  isBold: true,
                ),
              ],
            ),
          ),
        ),
      ],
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

  Future<void> _submitEnrollment() async {
    setState(() => _isProcessing = true);
    try {
      // Submit enrollment via API
      for (final course in widget.courses) {
        await ApiClient.post('/api/v1/enrollments/', data: {
          'course_id': course.id,
          'enrollment_type': _enrollmentType,
        });
      }
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
              content: Text('Enrollment submitted successfully!')),
        );
        widget.onComplete?.call();
        Navigator.pop(context);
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
}
