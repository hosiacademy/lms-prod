import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../../../core/services/aicerts_service.dart';
import '../../../../../data/models/course.dart';
import '../../../../../core/services/cart_service.dart';
import '../../../../widgets/modals/multi_step_enrollment_modal.dart';
import '../../../../widgets/aicerts/aicerts_image_widget.dart';
import '../../../../../core/services/currency_service.dart';

/// Refactored AICERTS Courses Section with Dual-Row Marquee
/// Features all AICerts courses fetched from the backend catalog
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
    // Add to cart
    await cartService.addCourse(course);

    if (!mounted) return;

    // Open enrollment modal
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (BuildContext context) {
        return MultiStepEnrollmentModal(
          courses: cartService.courses,
          onEnrollmentComplete: () {
            cartService.clearCart();
            if (mounted) setState(() {});
          },
        );
      },
    );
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
      padding: const EdgeInsets.symmetric(vertical: 64),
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
                  'Featured AICERTS Courses',
                  style: GoogleFonts.plusJakartaSans(
                    fontWeight: FontWeight.w800,
                    color: colors.onSurface,
                    fontSize: screenWidth < 768 ? 28 : 40,
                    letterSpacing: -1,
                  ),
                ).animate().fadeIn().slideX(begin: -0.2),
                const SizedBox(height: 12),
                Text(
                  'Globally recognized self-paced professional certifications',
                  style: theme.textTheme.bodyLarge?.copyWith(
                    color: colors.onSurface.withValues(alpha: 0.6),
                    fontSize: screenWidth < 768 ? 16 : 18,
                  ),
                ).animate().fadeIn(delay: 200.ms).slideX(begin: -0.1),
              ],
            ),
          ),
          const SizedBox(height: 48),

          // First Row - Right to Left
          _CourseMarquee(
            courses: firstHalf,
            direction: MarqueeDirection.rightToLeft,
            onEnroll: _handleEnroll,
            onTextClicked: widget.onTextClicked,
          ),
          const SizedBox(height: 32),

          // Second Row - Left to Right
          _CourseMarquee(
            courses: secondHalf,
            direction: MarqueeDirection.leftToRight,
            onEnroll: _handleEnroll,
            onTextClicked: widget.onTextClicked,
          ),
        ],
      ),
    );
  }
}

enum MarqueeDirection { leftToRight, rightToLeft }

class _CourseMarquee extends StatefulWidget {
  final List<Course> courses;
  final MarqueeDirection direction;
  final Function(Course) onEnroll;
  final Function(String)? onTextClicked;

  const _CourseMarquee({
    required this.courses,
    required this.direction,
    required this.onEnroll,
    this.onTextClicked,
  });

  @override
  State<_CourseMarquee> createState() => _CourseMarqueeState();
}

class _CourseMarqueeState extends State<_CourseMarquee> {
  late ScrollController _scrollController;
  Timer? _timer;
  bool _isDisposed = false;

  @override
  void initState() {
    super.initState();
    _scrollController = ScrollController();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!_isDisposed && mounted) {
        _startAutoScroll();
      }
    });
  }

  @override
  void dispose() {
    _isDisposed = true;
    _timer?.cancel();
    _scrollController.dispose();
    super.dispose();
  }

  void _startAutoScroll() {
    if (_isDisposed || !mounted) return;

    // Adjust speed based on content length
    // Flowing from right to left or left to right
    _timer?.cancel();
    _timer = Timer(const Duration(milliseconds: 100), () {
      if (!_isDisposed && mounted && _scrollController.hasClients) {
        _animate();
      }
    });
  }

  void _animate() {
    if (_isDisposed || !mounted || !_scrollController.hasClients) return;

    final maxScroll = _scrollController.position.maxScrollExtent;
    final currentScroll = _scrollController.offset;

    if (widget.direction == MarqueeDirection.rightToLeft) {
      // Flow Right to Left (Scroll Offset increases)
      final remaining = maxScroll - currentScroll;
      if (remaining <= 0) {
        _scrollController.jumpTo(0);
        _animate();
        return;
      }
      final duration = Duration(milliseconds: (remaining * 50).toInt());
      _scrollController
          .animateTo(maxScroll, duration: duration, curve: Curves.linear)
          .then((_) {
        if (!_isDisposed && mounted && _scrollController.hasClients) {
          _scrollController.jumpTo(0);
          _animate();
        }
      });
    } else {
      // Flow Left to Right (Scroll Offset decreases)
      // To simulate this, we start at maxScroll and scroll towards 0
      if (_scrollController.offset <= 0) {
        _scrollController.jumpTo(maxScroll);
      }
      final duration =
          Duration(milliseconds: (_scrollController.offset * 50).toInt());
      _scrollController
          .animateTo(0, duration: duration, curve: Curves.linear)
          .then((_) {
        if (!_isDisposed && mounted && _scrollController.hasClients) {
          _scrollController.jumpTo(maxScroll);
          _animate();
        }
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    // Duplicate courses to ensure smooth infinite scroll
    final displayCourses = [
      ...widget.courses,
      ...widget.courses,
      ...widget.courses
    ];

    return SizedBox(
      height: 480,
      child: ListView.builder(
        controller: _scrollController,
        scrollDirection: Axis.horizontal,
        physics: const BouncingScrollPhysics(), // Allow manual scroll
        itemCount: displayCourses.length,
        itemBuilder: (context, index) {
          final course = displayCourses[index];
          return Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            child: _ModernCourseCard(
              course: course,
              onEnroll: () => widget.onEnroll(course),
              onTextClicked: widget.onTextClicked,
            ),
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
                      style: GoogleFonts.plusJakartaSans(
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
                            style: GoogleFonts.plusJakartaSans(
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
