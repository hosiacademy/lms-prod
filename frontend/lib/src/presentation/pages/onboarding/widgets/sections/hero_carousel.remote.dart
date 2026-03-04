import 'dart:async';
import 'package:flutter/material.dart';
import '../../../../../data/models/course.dart';

class HeroCarouselSection extends StatefulWidget {
  final bool isLoading;
  final String? courseError;
  final List<Course> courses;

  const HeroCarouselSection({
    super.key,
    required this.isLoading,
    required this.courseError,
    required this.courses,
  });

  @override
  State<HeroCarouselSection> createState() => _HeroCarouselSectionState();
}

class _HeroCarouselSectionState extends State<HeroCarouselSection> {
  late PageController _pageController;
  Timer? _timer;
  bool _isDisposed = false;

  static const List<String> _heroImages = [
    'assets/images/onboarding/course_1.jpg',
    'assets/images/onboarding/course_2.jpg',
    'assets/images/onboarding/course_3.jpg',
    'assets/images/onboarding/course_4.jpg',
    'assets/images/onboarding/course_5.jpg',
    'assets/images/onboarding/course_6.jpg',
    'assets/images/onboarding/course_7.jpg',
    'assets/images/onboarding/course_8.jpg',
  ];

  static const int _kInfiniteStartIndex = 1000;

  @override
  void initState() {
    super.initState();
    _pageController = PageController(
      initialPage: _kInfiniteStartIndex,
      viewportFraction: 1.0,
    );

    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!_isDisposed && mounted) {
        // Pre-cache all hero images for seamless transitions
        for (final assetPath in _heroImages) {
          precacheImage(AssetImage(assetPath), context);
        }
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
    _timer = Timer.periodic(const Duration(seconds: 3), (timer) {
      if (_isDisposed || !mounted || !_pageController.hasClients) {
        timer.cancel();
        return;
      }
      try {
        _pageController.nextPage(
          duration: const Duration(milliseconds: 600),
          curve: Curves.easeInOut,
        );
      } catch (_) {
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

    final displayCourses =
        widget.courses.isNotEmpty ? widget.courses : _getPlaceholderCourses();

    final screenWidth = MediaQuery.of(context).size.width;
    final carouselHeight = screenWidth < 600 ? 350.0 : 480.0;

    return Container(
      margin: EdgeInsets.only(
        top: screenWidth < 600 ? 24 : 48,
        bottom: screenWidth < 600 ? 32 : 63,
      ),
      height: carouselHeight,
      child: PageView.builder(
        controller: _pageController,
        itemBuilder: (context, index) {
          final courseIndex = index % displayCourses.length;
          final course = displayCourses[courseIndex];
          return _buildCourseCard(context, theme, course, courseIndex);
        },
      ),
    );
  }

  Widget _buildCourseCard(
      BuildContext context, ThemeData theme, Course course, int index) {
    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(20),
        boxShadow: [
          BoxShadow(
            color: theme.brightness == Brightness.dark
                ? Colors.black.withValues(alpha: 0.4)
                : theme.colorScheme.shadow.withValues(alpha: 0.12),
            blurRadius: 24,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(20),
        child: Stack(
          fit: StackFit.expand,
          children: [
            // Full-bleed image
            Image.asset(
              _heroImages[index % _heroImages.length],
              fit: BoxFit.cover,
              width: double.infinity,
              height: double.infinity,
              errorBuilder: (_, __, ___) => _buildFallbackImage(index, theme),
            ),

            // Bottom gradient — responsive to theme
            Positioned(
              bottom: 0,
              left: 0,
              right: 0,
              child: Container(
                height: 250,
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    colors: theme.brightness == Brightness.dark
                        ? [
                            Colors.transparent,
                            Colors.black.withValues(alpha: 0.9),
                            Colors.black,
                          ]
                        : [
                            Colors.transparent,
                            theme.colorScheme.surface.withValues(alpha: 0.4),
                            theme.colorScheme.surface.withValues(alpha: 0.95),
                            theme.colorScheme.surface,
                          ],
                  ),
                ),
              ),
            ),

            // Subtle border for light mode contrast
            if (theme.brightness == Brightness.light)
              Positioned.fill(
                child: Container(
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(20),
                    border: Border.all(
                      color: theme.colorScheme.outline.withValues(alpha: 0.1),
                      width: 1,
                    ),
                  ),
                ),
              ),

            // Content overlay
            Positioned(
              bottom: 0,
              left: 0,
              right: 0,
              child: Padding(
                padding: const EdgeInsets.fromLTRB(28, 0, 28, 28),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    // Certified badge
                    if (course.certificateBadgeUrl != null &&
                        course.certificateBadgeUrl!.isNotEmpty)
                      Padding(
                        padding: const EdgeInsets.only(bottom: 12),
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                              horizontal: 12, vertical: 5),
                          decoration: BoxDecoration(
                            color: theme.colorScheme.primary
                                .withValues(alpha: 0.92),
                            borderRadius: BorderRadius.circular(30),
                          ),
                          child: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              const Icon(Icons.verified,
                                  size: 16, color: Colors.white),
                              const SizedBox(width: 6),
                              Text(
                                'Certified Masterclass',
                                style: theme.textTheme.labelSmall?.copyWith(
                                  color: Colors.white,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),

                    // Course title
                    Text(
                      course.displayTitle,
                      style: theme.textTheme.headlineSmall?.copyWith(
                        color: theme.brightness == Brightness.dark
                            ? Colors.white
                            : theme.colorScheme.onSurface,
                        fontWeight: FontWeight.w900,
                        height: 1.2,
                        shadows: theme.brightness == Brightness.dark
                            ? const [
                                Shadow(
                                  color: Color(0x99000000),
                                  blurRadius: 8,
                                  offset: Offset(0, 2),
                                ),
                              ]
                            : null,
                      ),
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                    ),

                    const SizedBox(height: 14),

                    // Action row
                    Row(
                      children: [
                        Container(
                          padding: const EdgeInsets.symmetric(
                              horizontal: 20, vertical: 10),
                          decoration: BoxDecoration(
                            color: theme.colorScheme.primary,
                            borderRadius: BorderRadius.circular(100),
                          ),
                          child: Text(
                            'Start Learning',
                            style: theme.textTheme.labelLarge?.copyWith(
                              color: theme.colorScheme.onPrimary,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                        ),
                        const SizedBox(width: 16),
                        Text(
                          'Explore Course →',
                          style: theme.textTheme.bodyMedium?.copyWith(
                            color: theme.brightness == Brightness.dark
                                ? Colors.white.withValues(alpha: 0.9)
                                : theme.colorScheme.primary,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                        const Spacer(),
                        if (course.localPrice != null)
                          Text(
                            course.localPrice!,
                            style: theme.textTheme.titleMedium?.copyWith(
                              color: theme.brightness == Brightness.dark
                                  ? Colors.white
                                  : theme.colorScheme.onSurface,
                              fontWeight: FontWeight.w900,
                              letterSpacing: 0.5,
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
      ),
    );
  }

  Widget _buildFallbackImage(int index, ThemeData theme) {
    final colors = [
      theme.colorScheme.primaryContainer,
      theme.colorScheme.secondaryContainer,
      theme.colorScheme.tertiaryContainer,
      Colors.blue.shade100,
      Colors.indigo.shade100,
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
  }

  List<Course> _getPlaceholderCourses() {
    return List.generate(
      5,
      (index) => Course(
        id: 'placeholder_$index',
        title: 'AI+ Professional Masterclass',
        featureImageUrl: null,
        certificateBadgeUrl: null,
      ),
    );
  }
}
