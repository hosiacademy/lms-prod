import 'dart:async';
import 'dart:ui';
import 'package:flutter/material.dart';
import '../../../../../core/services/aicerts_service.dart';
import '../../../../../data/models/course.dart';
import '../../../../../core/services/cart_service.dart';
import '../../../../widgets/aicerts/aicerts_image_widget.dart';
import '../../../../../core/services/currency_service.dart';
import '../../../../../core/providers/cart_provider.dart';
import 'package:provider/provider.dart';
import '../../../../pages/custom_selection/custom_selection_page.dart';
import '../../../../../core/services/concierge_manager.dart';

/// Strips HTML tags and decodes common HTML entities from a string.
String _stripHtml(String html) {
  // Replace block-level tags with a space so words don't run together
  String text = html
      .replaceAll(RegExp(r'<br\s*/?>',    caseSensitive: false), ' ')
      .replaceAll(RegExp(r'<li[^>]*>',    caseSensitive: false), ' ')
      .replaceAll(RegExp(r'<p[^>]*>',     caseSensitive: false), ' ')
      .replaceAll(RegExp(r'</?(ul|ol|tr|td|th|div|h\d)[^>]*>', caseSensitive: false), ' ')
      .replaceAll(RegExp(r'<[^>]+>'), '') // remove remaining tags
      .replaceAll('&amp;',  '&')
      .replaceAll('&lt;',   '<')
      .replaceAll('&gt;',   '>')
      .replaceAll('&nbsp;', ' ')
      .replaceAll('&quot;', '"')
      .replaceAll('&#39;',  "'")
      .replaceAll(RegExp(r'\s+'), ' ')
      .trim();
  return text;
}

/// AICERTS Courses Section with Symmetrical Scrollable Rows
/// - Top row scrolls LEFT, Bottom row scrolls RIGHT
/// - Cards are perfectly aligned vertically (one on top of the other)
/// - No card is ever cut off - fully visible or out of view
/// - Infinite scrolling in both directions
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
  List<Course> _filteredCourses = [];
  bool _isLoading = true;
  String? _error;
  final TextEditingController _filterController = TextEditingController();

  // Card dimensions - MUST be consistent across both rows
  static const double cardWidth = 340.0;
  static const double cardSpacing = 16.0;
  static const double cardTotalWidth = cardWidth + cardSpacing;

  @override
  void initState() {
    super.initState();
    _loadCourses();
  }

  void _applyFilter(String query) {
    if (query.isEmpty) {
      setState(() => _filteredCourses = _allCourses);
    } else {
      final lowerQuery = query.toLowerCase();
      setState(() {
        _filteredCourses = _allCourses.where((course) {
          final title = course.displayTitle.toLowerCase();
          final description = (course.description ?? '').toLowerCase();
          return title.contains(lowerQuery) || description.contains(lowerQuery);
        }).toList();
      });
    }
  }

  Future<void> _loadCourses() async {
    try {
      final courses = await AICertsService.fetchCourses();
      if (mounted) {
        setState(() {
          _allCourses = courses;
          _filteredCourses = courses;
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

  @override
  void dispose() {
    _filterController.dispose();
    super.dispose();
  }

  void _handleEnroll(Course course) async {
    if (!mounted) return;

    // Redirect to Custom Selection pathway with the specific course pre-selected
    // This is the same flow as the Custom Selection page
    if (mounted) {
      // Navigate to Custom Selection page with the course context
      Navigator.of(context).push(
        MaterialPageRoute(
          builder: (context) => CustomSelectionPage(
            initialCourseId: course.id.toString(),
          ),
        ),
      );
    }
  }

  void _handleAskAI(Course course) {
    if (!mounted) return;
    ConciergeManager.openAtBottomRightWithPrompt(
      "I am interested in the '${course.displayTitle}' certification course. "
      "Could you please provide detailed information about: "
      "\n1. The full curriculum and learning modules?"
      "\n2. What are the key benefits and career outcomes?"
      "\n3. Is there a certification upon completion, and who is the awarding body?"
      "\n4. What are the prerequisites for this course?"
      "\n5. How long does it take to complete?",
    );
  }

  void _showAddedToCartSnackbar(BuildContext context, Course course) {
    final colors = Theme.of(context).colorScheme;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Row(
          children: [
            const Icon(Icons.check_circle_rounded, color: Colors.white),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Added to Cart',
                    style: TextStyle(fontWeight: FontWeight.bold),
                  ),
                  Text(
                    course.displayTitle,
                    style: const TextStyle(fontSize: 12),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                ],
              ),
            ),
          ],
        ),
        backgroundColor: colors.primary,
        behavior: SnackBarBehavior.floating,
        duration: const Duration(seconds: 3),
        action: SnackBarAction(
          label: 'View Cart',
          textColor: Colors.white,
          onPressed: () {
            // Navigate to cart or show cart panel
          },
        ),
      ),
    );
  }

  void _showAlreadyInCartSnackbar(BuildContext context, Course course) {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Row(
          children: [
            Icon(Icons.info_outline_rounded, color: Colors.white),
            const SizedBox(width: 12),
            Expanded(
              child: Text(
                'This course is already in your cart',
                style: TextStyle(fontWeight: FontWeight.bold),
              ),
            ),
          ],
        ),
        backgroundColor: Colors.orange,
        behavior: SnackBarBehavior.floating,
        duration: Duration(seconds: 3),
      ),
    );
  }

  void _showErrorSnackbar(BuildContext context, String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: Colors.red,
        behavior: SnackBarBehavior.floating,
        duration: const Duration(seconds: 3),
      ),
    );
  }

  /// Calculate how many FULL cards fit on screen without being cut
  int _calculateVisibleCount(double screenWidth) {
    const minEdgePadding = 24.0;
    int visibleCount = ((screenWidth - 2 * minEdgePadding + cardSpacing) / cardTotalWidth).floor();
    if (visibleCount < 1) visibleCount = 1;
    return visibleCount;
  }

  /// Calculate edge padding for perfect centering
  double _calculateEdgePadding(double screenWidth, int visibleCount) {
    final totalContentWidth = visibleCount * cardWidth + (visibleCount - 1) * cardSpacing;
    return (screenWidth - totalContentWidth) / 2;
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final screenWidth = MediaQuery.of(context).size.width;
    final hPad = screenWidth < 768 ? 20.0 : 64.0;

    if (_isLoading) {
      return const SizedBox(
        height: 600,
        child: Center(child: CircularProgressIndicator()),
      );
    }

    if (_error != null || _allCourses.isEmpty) {
      return const SizedBox.shrink();
    }

    final visibleCount = _calculateVisibleCount(screenWidth);
    final edgePadding = _calculateEdgePadding(screenWidth, visibleCount);

    final coursesToDisplay = _filteredCourses.isEmpty && _filterController.text.isEmpty
        ? _allCourses
        : _filteredCourses;
    final midIndex = (coursesToDisplay.length / 2).ceil();
    final firstHalf = coursesToDisplay.isEmpty ? <Course>[] : coursesToDisplay.sublist(0, midIndex);
    final secondHalf = coursesToDisplay.isEmpty ? <Course>[] : coursesToDisplay.sublist(midIndex);

    return Container(
      padding: const EdgeInsets.only(top: 40, bottom: 64),
      decoration: BoxDecoration(
        color: theme.brightness == Brightness.dark
            ? colors.surface
            : colors.surfaceContainerHighest.withValues(alpha: 0.3),
        border: Border(
          top: BorderSide(color: colors.outline.withValues(alpha: 0.1), width: 1),
          bottom: BorderSide(color: colors.outline.withValues(alpha: 0.1), width: 1),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // ── Header: Title + Search bar ──────────────────────────────
          // MOVED 20px UP as per March 23 instruction
          Padding(
            padding: EdgeInsets.symmetric(horizontal: hPad),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  crossAxisAlignment: CrossAxisAlignment.end,
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'AICERTS COURSES OFFERED',
                            style: TextStyle(
                              fontWeight: FontWeight.w800,
                              color: colors.onSurface,
                              fontSize: screenWidth < 768 ? 26 : 38,
                              letterSpacing: -1,
                            ),
                          ),
                          SizedBox(height: 6), // Reduced from SizedBox(height: 26) - moved 20px up
                          Text(
                            'Globally recognized self-paced professional certifications',
                            style: theme.textTheme.bodyLarge?.copyWith(
                              color: colors.onSurface.withValues(alpha: 0.6),
                              fontSize: screenWidth < 768 ? 14 : 16,
                            ),
                          ),
                        ],
                      ),
                    ),
                    // Course count badge
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                      decoration: BoxDecoration(
                        color: colors.primary.withValues(alpha: 0.1),
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: Text(
                        '${coursesToDisplay.length} courses',
                        style: TextStyle(
                          fontSize: 12,
                          fontWeight: FontWeight.w700,
                          color: colors.primary,
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 16),
                // ── Visible search bar ──────────────────────────────
                TextField(
                  controller: _filterController,
                  decoration: InputDecoration(
                    hintText: 'Search AICERTS courses by name or topic...',
                    hintStyle: TextStyle(color: colors.onSurface.withValues(alpha: 0.45), fontSize: 14),
                    prefixIcon: Icon(Icons.search_rounded, color: colors.primary, size: 20),
                    suffixIcon: _filterController.text.isNotEmpty
                        ? IconButton(
                            icon: const Icon(Icons.clear_rounded, size: 18),
                            onPressed: () {
                              _filterController.clear();
                              _applyFilter('');
                            },
                          )
                        : null,
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(28),
                      borderSide: BorderSide(color: colors.outline.withValues(alpha: 0.3)),
                    ),
                    enabledBorder: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(28),
                      borderSide: BorderSide(color: colors.outline.withValues(alpha: 0.3)),
                    ),
                    focusedBorder: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(28),
                      borderSide: BorderSide(color: colors.primary, width: 1.5),
                    ),
                    filled: true,
                    fillColor: colors.surface,
                    contentPadding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
                    isDense: true,
                  ),
                  onChanged: _applyFilter,
                ),
              ],
            ),
          ),
          const SizedBox(height: 20),

          // ── 4 Partnership advantages — sleek horizontal chips ──────
          Padding(
            padding: EdgeInsets.symmetric(horizontal: hPad),
            child: Wrap(
              spacing: 10,
              runSpacing: 8,
              children: [
                _AdvantageChip(
                  icon: Icons.verified_rounded,
                  label: 'Globally Recognised Certs',
                  color: colors.primary,
                ),
                _AdvantageChip(
                  icon: Icons.bolt_rounded,
                  label: 'Self-Paced Learning',
                  color: const Color(0xFF8C4928),
                ),
                _AdvantageChip(
                  icon: Icons.public_rounded,
                  label: 'Africa-Focused Content',
                  color: const Color(0xFF2E7D32),
                ),
                _AdvantageChip(
                  icon: Icons.workspace_premium_rounded,
                  label: 'Industry-Validated Skills',
                  color: const Color(0xFFF79150),
                ),
              ],
            ),
          ),
          const SizedBox(height: 32),

          // ── TOP ROW — scrolls left ──────────────────────────────────
          _ScrollableCourseRow(
            courses: firstHalf,
            scrollLeft: true,
            onEnroll: _handleEnroll,
            onAskAI: _handleAskAI,
            onTextClicked: widget.onTextClicked,
            visibleCount: visibleCount,
            edgePadding: edgePadding,
            cardWidth: cardWidth,
            cardSpacing: cardSpacing,
          ),
          const SizedBox(height: 28),

          // ── BOTTOM ROW — scrolls right ─────────────────────────────
          _ScrollableCourseRow(
            courses: secondHalf,
            scrollLeft: false,
            onEnroll: _handleEnroll,
            onAskAI: _handleAskAI,
            onTextClicked: widget.onTextClicked,
            visibleCount: visibleCount,
            edgePadding: edgePadding,
            cardWidth: cardWidth,
            cardSpacing: cardSpacing,
          ),
        ],
      ),
    );
  }
}

/// Sleek partnership advantage chip
class _AdvantageChip extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color color;

  const _AdvantageChip({required this.icon, required this.label, required this.color});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: color.withValues(alpha: 0.25)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14, color: color),
          const SizedBox(width: 6),
          Text(
            label,
            style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: color),
          ),
        ],
      ),
    );
  }
}

/// Scrollable course row with synchronized positioning
/// Both rows use the same visibleCount and edgePadding for perfect vertical alignment
class _ScrollableCourseRow extends StatefulWidget {
  final List<Course> courses;
  final bool scrollLeft;
  final Function(Course) onEnroll;
  final Function(Course) onAskAI;
  final Function(String)? onTextClicked;
  final int visibleCount;
  final double edgePadding;
  final double cardWidth;
  final double cardSpacing;

  const _ScrollableCourseRow({
    required this.courses,
    required this.scrollLeft,
    required this.onEnroll,
    required this.onAskAI,
    this.onTextClicked,
    required this.visibleCount,
    required this.edgePadding,
    required this.cardWidth,
    required this.cardSpacing,
  });

  @override
  State<_ScrollableCourseRow> createState() => _ScrollableCourseRowState();
}

class _ScrollableCourseRowState extends State<_ScrollableCourseRow> {
  final ScrollController _scrollController = ScrollController();

  void _scroll(double delta) {
    if (!_scrollController.hasClients) return;
    final pos = _scrollController.position;
    final target = (_scrollController.offset + delta)
        .clamp(pos.minScrollExtent, pos.maxScrollExtent);
    _scrollController.animateTo(
      target,
      duration: const Duration(milliseconds: 380),
      curve: Curves.easeInOut,
    );
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final displayCourses = widget.courses;
    final scrollStep = widget.cardWidth + widget.cardSpacing;

    return Stack(
      children: [
        SizedBox(
          height: 480,
          child: ListView.separated(
            controller: _scrollController,
            scrollDirection: Axis.horizontal,
            physics: const BouncingScrollPhysics(),
            reverse: widget.scrollLeft,
            padding: EdgeInsets.symmetric(
                horizontal: widget.edgePadding.clamp(0, double.infinity)),
            itemCount: displayCourses.length,
            separatorBuilder: (context, index) =>
                SizedBox(width: widget.cardSpacing),
            itemBuilder: (context, index) {
              return _ModernCourseCard(
                key: ValueKey('${displayCourses[index].id}_$index'),
                course: displayCourses[index],
                onEnroll: () => widget.onEnroll(displayCourses[index]),
                onAskAI: () => widget.onAskAI(displayCourses[index]),
                onTextClicked: widget.onTextClicked,
                cardWidth: widget.cardWidth,
              );
            },
          ),
        ),

        // ── Left navigation arrow ───────────────────────────────────
        Positioned(
          left: 4,
          top: 0,
          bottom: 0,
          child: Center(
            child: MouseRegion(
              cursor: SystemMouseCursors.click,
              child: GestureDetector(
                onTap: () => _scroll(-scrollStep),
                child: const Icon(
                  Icons.chevron_left_rounded,
                  size: 52,
                  color: Colors.white,
                  shadows: [Shadow(color: Colors.black54, blurRadius: 10)],
                ),
              ),
            ),
          ),
        ),

        // ── Right navigation arrow ──────────────────────────────────
        Positioned(
          right: 4,
          top: 0,
          bottom: 0,
          child: Center(
            child: MouseRegion(
              cursor: SystemMouseCursors.click,
              child: GestureDetector(
                onTap: () => _scroll(scrollStep),
                child: const Icon(
                  Icons.chevron_right_rounded,
                  size: 52,
                  color: Colors.white,
                  shadows: [Shadow(color: Colors.black54, blurRadius: 10)],
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }
}

/// Modern course card with fixed width for perfect alignment
class _ModernCourseCard extends StatefulWidget {
  final Course course;
  final VoidCallback onEnroll;
  final VoidCallback? onAskAI;
  final Function(String)? onTextClicked;
  final double cardWidth;

  const _ModernCourseCard({
    super.key,
    required this.course,
    required this.onEnroll,
    this.onAskAI,
    this.onTextClicked,
    required this.cardWidth,
  });

  @override
  State<_ModernCourseCard> createState() => _ModernCourseCardState();
}

class _ModernCourseCardState extends State<_ModernCourseCard> {
  bool _isAddingToCart = false;

  Future<void> _handleAddToCart() async {
    if (_isAddingToCart) return;
    
    setState(() => _isAddingToCart = true);
    
    try {
      final success = await cartService.addCourse(widget.course);
      if (mounted && success) {
        _showAddedToCartSnackbar(context, widget.course);
      } else if (mounted && !success) {
        _showErrorSnackbar(context, 'Failed to add to cart');
      }
    } catch (e) {
      if (mounted) {
        _showErrorSnackbar(context, 'Error: $e');
      }
    } finally {
      if (mounted) {
        setState(() => _isAddingToCart = false);
      }
    }
  }

  void _showAddedToCartSnackbar(BuildContext context, Course course) {
    final colors = Theme.of(context).colorScheme;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Row(
          children: [
            const Icon(Icons.check_circle_rounded, color: Colors.white),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Added to Cart',
                    style: TextStyle(fontWeight: FontWeight.bold),
                  ),
                  Text(
                    course.displayTitle,
                    style: const TextStyle(fontSize: 12),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                ],
              ),
            ),
          ],
        ),
        backgroundColor: colors.primary,
        behavior: SnackBarBehavior.floating,
        duration: const Duration(seconds: 3),
        action: SnackBarAction(
          label: 'View Cart',
          textColor: Colors.white,
          onPressed: () {
            // Navigate to cart or show cart panel
          },
        ),
      ),
    );
  }

  void _showErrorSnackbar(BuildContext context, String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: Colors.red,
        behavior: SnackBarBehavior.floating,
        duration: const Duration(seconds: 3),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    const cardHeight = 480.0;
    const imageHeight = 288.0; // 60% of card height

    // Strip HTML tags and decode common entities, then remove repeated title
    String description = _stripHtml(
        widget.course.description ?? 'Self-paced industry certification.');
    final titleLower = widget.course.displayTitle.toLowerCase().trim();
    if (description.toLowerCase().trimLeft().startsWith(titleLower)) {
      description = description.substring(widget.course.displayTitle.length).trimLeft();
    }
    if (description.isEmpty) description = 'Self-paced industry certification.';

    // Price — use localPrice if available, otherwise convert USD
    final priceText = widget.course.localPrice ??
        (widget.course.price != null
            ? CurrencyService.instance.formatUSDAmount(widget.course.price!)
            : null);

    return SizedBox(
      width: widget.cardWidth,
      height: cardHeight,
      child: Container(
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
            // ── Image — 60% of card, price badge floating on it ────
            SizedBox(
              width: widget.cardWidth,
              height: imageHeight,
              child: Stack(
                fit: StackFit.expand,
                children: [
                  GestureDetector(
                    onTap: widget.onAskAI,
                    child: MouseRegion(
                      cursor: SystemMouseCursors.click,
                      child: AICERTSCourseCardImage(
                        featureImageUrl: widget.course.featureImageUrl,
                        certificateBadgeUrl: widget.course.certificateBadgeUrl,
                        width: widget.cardWidth,
                        height: imageHeight,
                        showBadge: true,
                      ),
                    ),
                  ),
                  // Price floating bottom-left on image
                  if (priceText != null)
                    Positioned(
                      bottom: 10,
                      left: 12,
                      child: Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 10, vertical: 5),
                        decoration: BoxDecoration(
                          color: Colors.black.withValues(alpha: 0.65),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: Text(
                          priceText,
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 13,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                      ),
                    ),
                ],
              ),
            ),

            // ── Content — remaining 40% ─────────────────────────────
            Expanded(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(14, 10, 14, 10),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    // Description — no repeated title
                    Expanded(
                      child: Text(
                        description,
                        style: theme.textTheme.bodySmall?.copyWith(
                          color: colors.onSurface.withValues(alpha: 0.6),
                          height: 1.4,
                          fontSize: 11,
                        ),
                        maxLines: 3,
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                    const SizedBox(height: 6),

                    // Meta chips
                    Row(
                      children: [
                        _MetaChip(
                          icon: Icons.signal_cellular_alt_rounded,
                          label: 'Professional',
                          colors: colors,
                        ),
                        const SizedBox(width: 8),
                        _MetaChip(
                          icon: Icons.timer_outlined,
                          label: 'Self-Paced',
                          colors: colors,
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),

                    // ── CTA — horizontal: Add to Cart | Enroll Now ──
                    Row(
                      children: [
                        Expanded(
                          child: ElevatedButton(
                            onPressed:
                                _isAddingToCart ? null : _handleAddToCart,
                            style: ElevatedButton.styleFrom(
                              backgroundColor: colors.primary,
                              foregroundColor: colors.onPrimary,
                              padding:
                                  const EdgeInsets.symmetric(vertical: 9),
                              shape: RoundedRectangleBorder(
                                  borderRadius: BorderRadius.circular(10)),
                              elevation: 0,
                            ),
                            child: _isAddingToCart
                                ? const SizedBox(
                                    width: 14,
                                    height: 14,
                                    child: CircularProgressIndicator(
                                      strokeWidth: 2,
                                      valueColor:
                                          AlwaysStoppedAnimation<Color>(
                                              Colors.white),
                                    ),
                                  )
                                : const Row(
                                    mainAxisAlignment:
                                        MainAxisAlignment.center,
                                    mainAxisSize: MainAxisSize.min,
                                    children: [
                                      Icon(Icons.shopping_cart_rounded,
                                          size: 13),
                                      SizedBox(width: 4),
                                      Text('Add to Cart',
                                          style: TextStyle(
                                              fontSize: 11,
                                              fontWeight: FontWeight.bold)),
                                    ],
                                  ),
                          ),
                        ),
                        const SizedBox(width: 7),
                        Expanded(
                          child: OutlinedButton(
                            onPressed: widget.onEnroll,
                            style: OutlinedButton.styleFrom(
                              foregroundColor: colors.primary,
                              side: BorderSide(color: colors.primary),
                              padding:
                                  const EdgeInsets.symmetric(vertical: 9),
                              shape: RoundedRectangleBorder(
                                  borderRadius: BorderRadius.circular(10)),
                            ),
                            child: const Text('Enroll Now',
                                style: TextStyle(
                                    fontSize: 11,
                                    fontWeight: FontWeight.bold)),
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
}

class _MetaChip extends StatelessWidget {
  final IconData icon;
  final String label;
  final ColorScheme colors;

  const _MetaChip({
    required this.icon,
    required this.label,
    required this.colors,
  });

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
