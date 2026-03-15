import 'dart:async';
import 'dart:math';
import 'package:flutter/material.dart';
import '../../../../../core/services/aicerts_service.dart';
import '../../../../../data/models/course.dart';
import '../../../../../core/services/cart_service.dart';
import '../../../../widgets/aicerts/aicerts_image_widget.dart';
import '../../../../../core/services/currency_service.dart';
import '../../../../widgets/enrollment/enrollment_form_widget.dart';
import '../../../../pages/payment/payment_provider_selection_page.dart';

/// AICERTS Courses Section with Manual Scrollable Rows
/// Top row scrolls left, Bottom row scrolls right
/// User-controlled scrolling only (no auto-animation)
class AICERTSCoursesSection extends StatefulWidget {
  final Function(String)? onTextClicked;

  const AICERTSCoursesSection({
    super.key,
    this.onTextClicked,
  });

  @override
  State<AICERTSCoursesSection> createState() => _AICERTSCoursesSectionState();
}

class _AICERTSCoursesSectionState extends State<AICERTSCoursesSection> {
  List<Course> _allCourses = [];
  bool _isLoading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadCourses();
  }

  Future<void> _loadCourses() async {
    try {
      final courses = await AICertsService.fetchCourses();
      if (mounted) {
        setState(() {
          _allCourses = courses;
          _isLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _error = 'Failed to load courses';
          _isLoading = false;
        });
      }
    }
  }

  void _handleEnroll(Course course) async {
    // Show new enrollment form widget dialog
    if (!mounted) return;

    try {
      // Determine if this is an industry-specific course
      final isIndustryCourse = course.industry != null && 
                              course.industry!.isNotEmpty && 
                              course.industry != 'all' &&
                              course.industry != 'general';
      
      final enrollmentType = isIndustryCourse ? 'industry_training' : 'course';
      final industry = course.industry ?? 'general';
      
      await showDialog(
        context: context,
        barrierDismissible: false,
        useRootNavigator: true,
        builder: (BuildContext context) {
          return Dialog(
            backgroundColor: Colors.transparent,
            insetPadding: const EdgeInsets.all(16),
            child: SizedBox(
              width: 800,
              height: 700,
              child: ClipRRect(
                borderRadius: BorderRadius.circular(12),
                child: Material(
                  child: Column(
                    children: [
                      // Header
                      Container(
                        color: Theme.of(context).colorScheme.primary,
                        padding: const EdgeInsets.all(16),
                        child: Row(
                          children: [
                            IconButton(
                              icon: const Icon(Icons.close, color: Colors.white),
                              onPressed: () => Navigator.of(context).pop(),
                            ),
                            const SizedBox(width: 16),
                            Expanded(
                              child: Text(
                                'Enroll in ${course.title}',
                                style: const TextStyle(
                                  color: Colors.white,
                                  fontSize: 18,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                      // Content
                      Expanded(
                        child: Padding(
                          padding: const EdgeInsets.all(16),
                          child: EnrollmentFormWidget(
                            enrollmentType: enrollmentType,
                            trainingId: int.tryParse(course.id.toString()) ?? 0,
                            trainingTitle: course.title,
                            enrollmentFee: course.price ?? 0,
                            currency: 'USD',
                            onSubmit: (enrollmentData) async {
                              // Validate enrollment data
                              if (enrollmentData['learner_full_name'] == null || 
                                  enrollmentData['learner_email'] == null) {
                                ScaffoldMessenger.of(context).showSnackBar(
                                  const SnackBar(
                                    content: Text('Please fill in all required fields'),
                                    backgroundColor: Colors.red,
                                  ),
                                );
                                return;
                              }
                              
                              try {
                                // Add course-specific metadata
                                final enhancedData = {
                                  ...enrollmentData,
                                  'industry': industry,
                                  'course_type': 'aicerts_course',
                                  
                                  'is_industry_course': isIndustryCourse,
                                };
                                
                                // Navigate to payment
                                await PaymentProviderSelectionPage.show(
                                  context,
                                  reference: 'AC-${course.id}-${DateTime.now().millisecondsSinceEpoch}',
                                  amount: course.price ?? 0,
                                  currency: 'USD',
                                  country: enrollmentData['selected_country'] != null ? 'ZA' : 'ZA',
                                  programId: course.id.toString(),
                                  programType: enrollmentType,
                                  paymentMetadata: {
                                    'industry': industry,
                                    'is_industry_course': isIndustryCourse,
                                    'course_title': course.title,
                                    'course_type': course.courseType ?? 'general',
                                  },
                                  enrollmentPayload: enhancedData,
                                );
                                
                                Navigator.of(context).pop();
                                ScaffoldMessenger.of(context).showSnackBar(
                                  const SnackBar(
                                    content: Text('Enrollment submitted successfully!'),
                                    backgroundColor: Colors.green,
                                  ),
                                );
                              } catch (e) {
                                ScaffoldMessenger.of(context).showSnackBar(
                                  SnackBar(
                                    content: Text('Error: $e'),
                                    backgroundColor: Colors.red,
                                  ),
                                );
                              }
                            },
                            onCancel: () => Navigator.of(context).pop(),
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          );
        },
      );
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Error starting enrollment: ${e.toString()}'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final screenWidth = MediaQuery.of(context).size.width;

    if (_isLoading) {
      return const SizedBox(
        height: 600,
        child: Center(child: CircularProgressIndicator()),
      );
    }

    if (_error != null || _allCourses.isEmpty) {
      return const SizedBox.shrink();
    }

    // Split courses into two halves
    final midIndex = (_allCourses.length / 2).ceil();
    final firstHalf = _allCourses.sublist(0, midIndex);
    final secondHalf = _allCourses.sublist(midIndex);

    return Container(
      padding: const EdgeInsets.only(top: 49, bottom: 64),
      decoration: BoxDecoration(
        color: theme.brightness == Brightness.dark
            ? colors.surface
            : colors.surfaceContainerHighest.withValues(alpha: 0.3),
        border: Border(
          top: BorderSide(
              color: colors.outline.withValues(alpha: 0.1), width: 1),
          bottom: BorderSide(
              color: colors.outline.withValues(alpha: 0.1), width: 1),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header Section
          Padding(
            padding:
                EdgeInsets.symmetric(horizontal: screenWidth < 768 ? 20 : 64),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'AICERTS COURSES OFFERED',
                  style: TextStyle(
                    fontWeight: FontWeight.w800,
                    color: colors.onSurface,
                    fontSize: screenWidth < 768 ? 28 : 40,
                    letterSpacing: -1,
                  ),
                ),
                const SizedBox(height: 12),
                Text(
                  'Globally recognized self-paced professional certifications',
                  style: theme.textTheme.bodyLarge?.copyWith(
                    color: colors.onSurface.withValues(alpha: 0.6),
                    fontSize: screenWidth < 768 ? 16 : 18,
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 48),

          // First Row - Scrolls Left (courses displayed in reverse order for natural scroll)
          _ScrollableCourseRow(
            courses: firstHalf,
            scrollLeft: true,
            onEnroll: _handleEnroll,
            onTextClicked: widget.onTextClicked,
          ),
          const SizedBox(height: 32),

          // Second Row - Scrolls Right
          _ScrollableCourseRow(
            courses: secondHalf,
            scrollLeft: false,
            onEnroll: _handleEnroll,
            onTextClicked: widget.onTextClicked,
          ),
        ],
      ),
    );
  }
}

/// Scrollable course row - user controls scrolling direction
/// Ensures no card is ever cut off - cards are either fully visible or completely out of view
class _ScrollableCourseRow extends StatelessWidget {
  final List<Course> courses;
  final bool scrollLeft; // true = scroll left (reverse order), false = scroll right
  final Function(Course) onEnroll;
  final Function(String)? onTextClicked;

  const _ScrollableCourseRow({
    required this.courses,
    required this.scrollLeft,
    required this.onEnroll,
    this.onTextClicked,
  });

  @override
  Widget build(BuildContext context) {
    final screenWidth = MediaQuery.of(context).size.width;
    const cardWidth = 340.0;
    const cardSpacing = 16.0;
    const minEdgePadding = 64.0; // Minimum edge padding for desktop
    
    // Calculate how many cards can fit fully on the screen
    int visibleCount = ((screenWidth - 2 * minEdgePadding + cardSpacing) / (cardWidth + cardSpacing)).floor();
    if (visibleCount < 1) visibleCount = 1;
    if (visibleCount > courses.length) visibleCount = courses.length;
    
    // Calculate dynamic edge padding that ensures:
    // 1. Cards are symmetrically centered
    // 2. Exactly `visibleCount` cards fit without any being cut
    final totalVisibleWidth = visibleCount * cardWidth + (visibleCount - 1) * cardSpacing;
    final edgePadding = (screenWidth - totalVisibleWidth) / 2;
    
    // For left-scrolling row, use scroll reverse to anchor to right side
    final displayCourses = courses;
    
    return SizedBox(
      height: 480,
      child: ListView.separated(
        scrollDirection: Axis.horizontal,
        physics: const BouncingScrollPhysics(),
        reverse: scrollLeft, // Reverse scrolling direction
        padding: EdgeInsets.symmetric(horizontal: edgePadding),
        itemCount: displayCourses.length,
        separatorBuilder: (context, index) => const SizedBox(width: cardSpacing),
        itemBuilder: (context, index) {
          return _ModernCourseCard(
            course: displayCourses[index],
            onEnroll: () => onEnroll(displayCourses[index]),
            onTextClicked: onTextClicked,
          );
        },
      ),
    );
  }
}

class _ModernCourseCard extends StatelessWidget {
  final Course course;
  final VoidCallback onEnroll;
  final Function(String)? onTextClicked;

  const _ModernCourseCard({
    required this.course,
    required this.onEnroll,
    this.onTextClicked,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Container(
      width: 340,
      decoration: BoxDecoration(
        color: colors.surface,
        borderRadius: BorderRadius.circular(24),
        border: Border.all(color: colors.outline.withValues(alpha: 0.1)),
        boxShadow: [
          BoxShadow(
            color: colors.shadow.withValues(alpha: 0.08),
            blurRadius: 20,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      clipBehavior: Clip.antiAlias,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Image Block with certificate badge overlay
          AICERTSCourseCardImage(
            featureImageUrl: course.featureImageUrl,
            certificateBadgeUrl: course.certificateBadgeUrl,
            width: 340,
            height: 200,
            showBadge: true,
          ),

          // Content
          Expanded(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  GestureDetector(
                    onTap: () {
                      if (onTextClicked != null) {
                        onTextClicked!(
                            'Explain the ${course.displayTitle} certification');
                      }
                    },
                    child: Text(
                      course.displayTitle,
                      style: TextStyle( 
                        fontWeight: FontWeight.w700,
                        fontSize: 18,
                        color: colors.onSurface,
                        height: 1.2,
                      ),
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Expanded(
                    child: Text(
                      course.description ??
                          'Self-paced industry certification.',
                      style: theme.textTheme.bodySmall?.copyWith(
                        color: colors.onSurface.withValues(alpha: 0.6),
                        height: 1.5,
                      ),
                      maxLines: 3,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                  const SizedBox(height: 16),

                  // Meta Info
                  Row(
                    children: [
                      _MetaChip(
                        icon: Icons.signal_cellular_alt_rounded,
                        label: 'Professional',
                        colors: colors,
                      ),
                      const SizedBox(width: 12),
                      _MetaChip(
                        icon: Icons.timer_outlined,
                        label: 'Self-Paced',
                        colors: colors,
                      ),
                    ],
                  ),
                  const SizedBox(height: 20),

                  // Pricing & CTA
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Price from',
                            style: theme.textTheme.labelSmall?.copyWith(
                              color: colors.onSurface.withValues(alpha: 0.4),
                            ),
                          ),
                          Text(
                            course.localPrice ??
                                CurrencyService.instance
                                    .formatUSDAmount(course.price ?? 199),
                            style: TextStyle( 
                              fontWeight: FontWeight.w800,
                              fontSize: 18,
                              color: const Color(0xFF2E7D32), // Success green
                            ),
                          ),
                        ],
                      ),
                      ElevatedButton(
                        onPressed: onEnroll,
                        style: ElevatedButton.styleFrom(
                          backgroundColor: colors.primary,
                          foregroundColor: colors.onPrimary,
                          padding: const EdgeInsets.symmetric(
                              horizontal: 24, vertical: 12),
                          shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(12)),
                          elevation: 0,
                        ),
                        child: const Text(
                          'Enroll Now',
                          style: TextStyle(fontWeight: FontWeight.bold),
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _MetaChip extends StatelessWidget {
  final IconData icon;
  final String label;
  final ColorScheme colors;

  const _MetaChip(
      {required this.icon, required this.label, required this.colors});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: colors.surfaceContainerHighest.withValues(alpha: 0.3),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 12, color: colors.onSurface.withValues(alpha: 0.5)),
          const SizedBox(width: 6),
          Text(
            label,
            style: TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w600,
              color: colors.onSurface.withValues(alpha: 0.7),
            ),
          ),
        ],
      ),
    );
  }
}
