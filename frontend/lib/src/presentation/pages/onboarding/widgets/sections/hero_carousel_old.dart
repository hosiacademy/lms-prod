import 'dart:async';
import 'package:flutter/material.dart';
import '../../../../../data/models/course.dart';
import '../../../../widgets/modals/multi_step_enrollment_modal.dart';
import '../../../../widgets/common/safe_network_image.dart';

/// Hero Carousel Section - Auto-scrolling infinite carousel
/// Shows featured courses in a "flowing" right-to-left layout
class HeroCarouselSection extends StatefulWidget {
  final bool isLoading;
  final String? courseError;
  final List<Course> courses;
  final Function(Course)? onEnrollPressed;
  final VoidCallback? onExploreCourses;
  final Function(Course)? onCardTapped;

  const HeroCarouselSection({
    super.key,
    required this.isLoading,
    required this.courseError,
    required this.courses,
    this.onEnrollPressed,
    this.onExploreCourses,
    this.onCardTapped,
  });

  @override
  State<HeroCarouselSection> createState() => _HeroCarouselSectionState();
}

class _HeroCarouselSectionState extends State<HeroCarouselSection> {
  late PageController _pageController;
  Timer? _timer;
  bool _isDisposed = false;

  // Local asset images for hero carousel
  static const _heroImages = [
    'assets/images/onboarding/course_1.jpg',
    'assets/images/onboarding/course_2.jpg',
    'assets/images/onboarding/course_3.jpg',
    'assets/images/onboarding/course_4.jpg',
    'assets/images/onboarding/course_5.jpg',
    'assets/images/onboarding/course_6.jpg',
    'assets/images/onboarding/course_7.jpg',
    'assets/images/onboarding/course_8.jpg',
  ];

  // Start at a high index to allow "infinite" scrolling in both directions
  // effectively hiding the start/end boundaries
  static const int _kInfiniteStartIndex = 1000;

  @override
  void initState() {
    super.initState();
    _pageController = PageController(
      initialPage: _kInfiniteStartIndex,
      viewportFraction: 1.0, // Full-width: each image fills entire viewport
    );

    // Start auto-scrolling after build
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!_isDisposed && mounted) {
        _startAutoPlay();
      }
    });
  }

  @override
  void dispose() {
    _isDisposed = true;
    _timer?.cancel();
    _timer = null;
    _pageController.dispose();
    super.dispose();
  }

  void _startAutoPlay() {
    if (_isDisposed || !mounted) return;

    _timer?.cancel();
    _timer = Timer.periodic(const Duration(seconds: 4), (timer) {
      if (_isDisposed || !mounted || !_pageController.hasClients) {
        timer.cancel();
        return;
      }

      try {
        _pageController.nextPage(
          duration: const Duration(milliseconds: 800),
          curve: Curves.fastOutSlowIn,
        );
      } catch (e) {
        // Silently catch any errors during navigation transition
        // This can happen if the widget is being disposed during animation
        timer.cancel();
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    if (widget.isLoading) {
      return Container(
        margin: const EdgeInsets.only(left: 20, right: 20, top: 38, bottom: 53),
        height: 400,
        child: const Center(child: CircularProgressIndicator()),
      );
    }

    // Use local asset images for hero carousel
    final screenWidth = MediaQuery.of(context).size.width;
    final carouselHeight = screenWidth < 600 ? 350.0 : 450.0;
    final isDark = theme.brightness == Brightness.dark;
    final primary = theme.colorScheme.primary;

    final pageView = PageView.builder(
      controller: _pageController,
      itemCount: _heroImages.length * 10, // Repeat for scrolling
      itemBuilder: (context, index) {
        final imageIndex = index % _heroImages.length;
        final imagePath = _heroImages[imageIndex];
        return _buildHeroCard(context, theme, imagePath, imageIndex,
            widget.onEnrollPressed, widget.onExploreCourses, isDark);
      },
      onPageChanged: (index) {
        // Optional: Reset timer on interaction logic could go here
      },
    );

    return Container(
      margin: EdgeInsets.only(
        top: screenWidth < 600 ? 24 : 48,
        bottom: screenWidth < 600 ? 32 : 63,
        left: isDark ? 0 : 8,
        right: isDark ? 0 : 8,
      ),
      height: carouselHeight,
      child: isDark
          ? pageView
          : Container(
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(28),
                border: Border.all(
                  color: primary.withValues(alpha: 0.6),
                  width: 2.5,
                ),
                boxShadow: [
                  BoxShadow(
                    color: primary.withOpacity(0.25),
                    blurRadius: 24,
                    spreadRadius: 2,
                  ),
                  BoxShadow(
                    color: Colors.black.withOpacity(0.12),
                    blurRadius: 12,
                    offset: const Offset(0, 6),
                  ),
                ],
              ),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(26),
                child: pageView,
              ),
            ),
    );
  }

  Widget _buildHeroCard(
    BuildContext context,
    ThemeData theme,
    String imagePath,
    int index,
    Function(Course)? onEnroll,
    VoidCallback? onExplore,
    bool isDark,
  ) {
    return GestureDetector(
      onTap: onExplore,
      child: Container(
      color: Colors.transparent,
      child: ClipRRect(
        borderRadius: BorderRadius.circular(24),
        child: Stack(
          fit: StackFit.expand,
          children: [
            // Background image from assets
            Image.asset(
              imagePath,
              fit: BoxFit.cover,
              width: double.infinity,
              errorBuilder: (_, __, ___) => _buildFallbackImage(index, theme),
            ),

            // Gradient overlay — lighter for better image visibility
            Container(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: isDark
                      ? [
                          Colors.black.withValues(alpha: 0.1),
                          Colors.black.withValues(alpha: 0.2),
                          Colors.black.withValues(alpha: 0.5),
                        ]
                      : [
                          Colors.black.withValues(alpha: 0.1),
                          Colors.black.withValues(alpha: 0.3),
                          Colors.black.withValues(alpha: 0.6),
                        ],
                  stops: isDark
                      ? const [0.3, 0.6, 1.0]
                      : const [0.2, 0.5, 1.0],
                ),
              ),
            ),

            // Content
            Padding(
              padding: const EdgeInsets.all(28),
              child: Column(
                mainAxisAlignment: MainAxisAlignment.end,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (course.certificateBadgeUrl != null &&
                      course.certificateBadgeUrl!.isNotEmpty)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 16),
                      child: Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 12, vertical: 6),
                        decoration: BoxDecoration(
                          color:
                              theme.colorScheme.primary.withValues(alpha: 0.9),
                          borderRadius: BorderRadius.circular(30),
                        ),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Icon(
                              Icons.verified,
                              size: 20,
                              color: theme.colorScheme.onPrimary,
                            ),
                            const SizedBox(width: 6),
                            Text(
                              'Certified',
                              style: theme.textTheme.labelSmall?.copyWith(
                                color: theme.colorScheme.onPrimary,
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                  Text(
                    course.displayTitle,
                    style: theme.textTheme.headlineSmall?.copyWith(
                      color: Colors.white,
                      fontWeight: FontWeight.bold,
                      height: 1.2,
                      shadows: [
                        Shadow(
                          color: Colors.black.withValues(alpha: 0.5),
                          blurRadius: 10,
                          offset: const Offset(0, 2),
                        ),
                      ],
                    ),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                  const SizedBox(height: 12),
                  Wrap(
                    spacing: 12,
                    runSpacing: 12,
                    crossAxisAlignment: WrapCrossAlignment.center,
                    children: [
                      GestureDetector(
                        onTap: onEnroll != null ? () => onEnroll(course) : null,
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                              horizontal: 14, vertical: 8),
                          decoration: BoxDecoration(
                            color: theme.colorScheme.primary,
                            borderRadius: BorderRadius.circular(100),
                            boxShadow: [
                              BoxShadow(
                                color: theme.colorScheme.primary
                                    .withValues(alpha: 0.4),
                                blurRadius: 8,
                                offset: const Offset(0, 3),
                              ),
                            ],
                          ),
                          child: Text(
                            "Enroll Now",
                            style: theme.textTheme.labelLarge?.copyWith(
                              color: theme.colorScheme.onPrimary,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                        ),
                      ),
                      GestureDetector(
                        onTap: onExplore,
                        child: Text(
                          "Explore Courses",
                          style: theme.textTheme.bodyMedium?.copyWith(
                            color: Colors.white.withValues(alpha: 0.9),
                            fontWeight: FontWeight.w500,
                            decoration: TextDecoration.underline,
                            decorationColor:
                                Colors.white.withValues(alpha: 0.5),
                          ),
                        ),
                      ),
                    ],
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

  Widget _buildFallbackImage(int index, ThemeData theme) {
    // All 8 course images from assets
    // course_1, 4, 5, 6, 7, 8 are .jpg (new images)
    // course_2, 3 are available as both .jpg and .png
    final imageMap = {
      0: 'assets/images/onboarding/course_1.jpg',
      1: 'assets/images/onboarding/course_2.jpg',
      2: 'assets/images/onboarding/course_3.jpg',
      3: 'assets/images/onboarding/course_4.jpg',
      4: 'assets/images/onboarding/course_5.jpg',
      5: 'assets/images/onboarding/course_6.jpg',
      6: 'assets/images/onboarding/course_7.jpg',
      7: 'assets/images/onboarding/course_8.jpg',
    };

    final assetPath =
        imageMap[index % 8] ?? 'assets/images/onboarding/course_1.jpg';

    return Image.asset(
      assetPath,
      fit: BoxFit.cover,
      errorBuilder: (_, __, ___) {
        // Final fallback: colored container
        final colors = [
          theme.colorScheme.primaryContainer,
          theme.colorScheme.secondaryContainer,
          theme.colorScheme.tertiaryContainer,
          Colors.blue.shade100,
          Colors.indigo.shade100,
          Colors.purple.shade100,
          Colors.teal.shade100,
          Colors.orange.shade100,
        ];
        return Container(
          color: colors[index % colors.length],
          child: Center(
            child: Icon(
              Icons.school_rounded,
              size: 80,
              color: theme.colorScheme.onSurface.withValues(alpha: 0.2),
            ),
          ),
        );
      },
    );
  }

  List<Course> _getPlaceholderCourses() {
    return List.generate(
      8, // Updated to match 8 available course images
      (index) => Course(
        id: 'placeholder_$index',
        title:
            'Mastering Flutter: Advanced Architectural Patterns', // More realistic placeholder title
        featureImageUrl: null,
        certificateBadgeUrl: null,
      ),
    );
  }
}
