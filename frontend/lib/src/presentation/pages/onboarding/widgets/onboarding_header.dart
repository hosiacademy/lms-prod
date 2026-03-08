import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:provider/provider.dart';
import '../../../../core/services/theme_service.dart';
import '../../../../core/theme/app_theme.dart';
import '../../../../core/services/cart_service.dart';
import 'animated_training_menu.dart';
import 'dart:async';
import 'dart:html' as html;
import '../../../../core/services/concierge_manager.dart';

class OnboardingHeader extends StatefulWidget {
  final Map<String, bool> hoverStates;
  final Function(String, bool) onHover;
  final VoidCallback onLoginPressed;
  final TextEditingController searchController;
  final Function(String) onShowOverlay;
  final Function() onHideOverlay;
  final Function(String) onNavigate;
  final Function(bool)? onMenuVisibilityChanged;
  final VoidCallback? onCartPressed;

  const OnboardingHeader({
    super.key,
    required this.hoverStates,
    required this.onHover,
    required this.onLoginPressed,
    required this.searchController,
    required this.onShowOverlay,
    required this.onHideOverlay,
    required this.onNavigate,
    this.onMenuVisibilityChanged,
    this.onCartPressed,
  });

  @override
  State<OnboardingHeader> createState() => _OnboardingHeaderState();
}

class _OnboardingHeaderState extends State<OnboardingHeader> {
  static const String _conciergeUrl = '/concierge/';
  static const String _iframeId = 'hosi-widget-frame';
  static const double _panelWidth = 380.0;

  final GlobalKey _buttonKey = GlobalKey();
  StreamSubscription<html.MessageEvent>? _aiCloseSubscription;
  bool _conciergeOpen = false;
  int _cartCount = 0;
  StreamSubscription<int>? _cartCountSubscription;

  void _setupAICloseListener() {
    if (!kIsWeb) return;
    _aiCloseSubscription = html.window.onMessage.listen((event) {
      if (event.data is Map) {
        final data = event.data as Map;
        if (data['type'] == 'ai-closed' && mounted) {
          _removeIframe();
          setState(() => _conciergeOpen = false);
        }
      }
    });
  }

  void _setupCartListener() {
    _cartCountSubscription = cartService.cartCountStream.listen((count) {
      if (mounted) {
        setState(() => _cartCount = count);
      }
    });
    // Initial count
    setState(() => _cartCount = cartService.itemCount);
  }

  void _removeIframe() => ConciergeManager.closeAny();

  /// Returns the screen rect of the button, or null if not yet laid out.
  Rect? _buttonRect() {
    final box =
        _buttonKey.currentContext?.findRenderObject() as RenderBox?;
    if (box == null || !box.hasSize) return null;
    final pos = box.localToGlobal(Offset.zero);
    return pos & box.size;
  }

  void _toggleConcierge() {
    if (!kIsWeb) return;

    final existing =
        html.document.getElementById(_iframeId) as html.IFrameElement?;

    final rect = _buttonRect();
    if (rect == null) return;
    ConciergeManager.toggle(buttonRect: rect);
    if (mounted) setState(() => _conciergeOpen = ConciergeManager.isOpen.value);
  }

  @override
  void initState() {
    super.initState();
    _setupAICloseListener();
    _setupCartListener();
  }

  @override
  void dispose() {
    _aiCloseSubscription?.cancel();
    _cartCountSubscription?.cancel();
    // Remove the iframe when this page/header is torn down (route change).
    if (kIsWeb) _removeIframe();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final screenWidth = MediaQuery.of(context).size.width;
    final isNarrowScreen = screenWidth < 1200;
    final isMobile = screenWidth < 600;

    return Stack(
      children: [
        Container(
          decoration: BoxDecoration(
            color: Theme.of(context).colorScheme.surface,
            boxShadow: [
              BoxShadow(
                color:
                    Theme.of(context).colorScheme.shadow.withValues(alpha: 0.1),
                blurRadius: 10,
                offset: const Offset(0, 4),
              ),
            ],
          ),
          child: Column(
            children: [
              SafeArea(
                bottom: false,
                child: Padding(
                  padding: EdgeInsets.symmetric(
                    horizontal: isNarrowScreen ? 12 : 32,
                    vertical: 12,
                  ),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      // Left - Logo + Africa map + Concierge button
                      Row(
                        children: [
                          Image.asset(
                            'assets/images/logo.png',
                            height: isMobile ? 36 : 50,
                            fit: BoxFit.contain,
                            errorBuilder: (context, error, stackTrace) =>
                                const Icon(
                              Icons.school,
                              size: 40,
                              color: Color(0xFFF79150),
                            ),
                          ),
                          const SizedBox(width: 12),
                          Image.asset(
                            'assets/images/onboarding/africa_map.png',
                            height: isMobile ? 30 : 45,
                            fit: BoxFit.contain,
                          ),
                          const SizedBox(width: 16),

                          // Academy Concierge — direct toggle, 30px from logo
                          const SizedBox(width: 14),
                          SizedBox(
                            key: _buttonKey,
                            child: _ConciergeButton(
                              onTap: _toggleConcierge,
                              isMobile: isMobile,
                              isNarrow: isNarrowScreen,
                              isOpen: _conciergeOpen,
                            ),
                          ),
                        ],
                      ),

                      if (isNarrowScreen)
                        Expanded(
                          child: Row(
                            mainAxisAlignment: MainAxisAlignment.end,
                            children: [
                              const SizedBox(width: 8),
                              // Cart Icon with badge for mobile
                              if (_cartCount > 0)
                                Stack(
                                  children: [
                                    IconButton(
                                      icon: const Icon(
                                        Icons.shopping_cart_rounded,
                                        color: Color(0xFFF79150),
                                        size: 28,
                                      ),
                                      onPressed: widget.onCartPressed,
                                      tooltip: 'View Cart',
                                    ),
                                    Positioned(
                                      right: 6,
                                      top: 6,
                                      child: Container(
                                        padding: const EdgeInsets.all(3),
                                        decoration: BoxDecoration(
                                          color: AppTheme.successGreen,
                                          shape: BoxShape.circle,
                                        ),
                                        child: Text(
                                          '$_cartCount',
                                          style: const TextStyle(
                                            color: Colors.white,
                                            fontSize: 9,
                                            fontWeight: FontWeight.bold,
                                          ),
                                        ),
                                      ),
                                    ),
                                  ],
                                )
                              else
                                IconButton(
                                  icon: const Icon(
                                    Icons.shopping_cart_outlined,
                                    color: Color(0xFFF79150),
                                    size: 28,
                                  ),
                                  onPressed: widget.onCartPressed,
                                  tooltip: 'View Cart',
                                ),
                              const SizedBox(width: 4),
                              if (isMobile)
                                IconButton(
                                  icon: const Icon(Icons.login),
                                  onPressed: widget.onLoginPressed,
                                  style: IconButton.styleFrom(
                                    backgroundColor: const Color(0xFFF79150),
                                    foregroundColor: Colors.white,
                                  ),
                                )
                              else
                                ElevatedButton.icon(
                                  onPressed: widget.onLoginPressed,
                                  icon: const Icon(Icons.login, size: 18),
                                  label: const Text('Sign In'),
                                  style: ElevatedButton.styleFrom(
                                    backgroundColor: const Color(0xFFF79150),
                                    foregroundColor: Colors.white,
                                    shape: RoundedRectangleBorder(
                                        borderRadius:
                                            BorderRadius.circular(20)),
                                  ),
                                ),
                              const SizedBox(width: 12),
                              IconButton(
                                icon: const Icon(Icons.menu_rounded,
                                    color: Color(0xFFF79150), size: 32),
                                onPressed: () => _showMobileMenu(context),
                              ),
                            ],
                          ),
                        )
                      else
                        Expanded(
                          child: Row(
                            mainAxisAlignment: MainAxisAlignment.end,
                            children: [
                              _buildTrainingButton(
                                context,
                                title: 'AI & Blockchain Training',
                                hoverKey: 'ai_blockchain',
                                overlayKey: 'ai_blockchain',
                              ),
                              const SizedBox(width: 32),
                              _buildTrainingButton(
                                context,
                                title: 'Cybersecurity Training',
                                hoverKey: 'cybersecurity',
                                overlayKey: 'cybersecurity',
                                isCybersecurity: true,
                              ),
                              const SizedBox(width: 24),
                              Consumer<ThemeService>(
                                builder: (context, themeService, child) {
                                  return Tooltip(
                                    message: themeService.isDarkMode
                                        ? 'Switch to Light Mode'
                                        : 'Switch to Dark Mode',
                                    child: IconButton(
                                      icon: Icon(
                                        themeService.isDarkMode
                                            ? Icons.light_mode
                                            : Icons.dark_mode,
                                        color: const Color(0xFFF79150),
                                        size: 24,
                                      ),
                                      onPressed: () =>
                                          themeService.toggleTheme(),
                                      style: IconButton.styleFrom(
                                        backgroundColor:
                                            Colors.white.withValues(alpha: 0.1),
                                        padding: const EdgeInsets.all(12),
                                      ),
                                    ),
                                  );
                                },
                              ),
                              const SizedBox(width: 16),
                              // Cart Icon with badge
                              if (_cartCount > 0)
                                Stack(
                                  children: [
                                    IconButton(
                                      icon: const Icon(
                                        Icons.shopping_cart_rounded,
                                        color: Color(0xFFF79150),
                                        size: 28,
                                      ),
                                      onPressed: widget.onCartPressed,
                                      tooltip: 'View Cart',
                                    ),
                                    Positioned(
                                      right: 8,
                                      top: 8,
                                      child: Container(
                                        padding: const EdgeInsets.all(4),
                                        decoration: BoxDecoration(
                                          color: AppTheme.successGreen,
                                          shape: BoxShape.circle,
                                        ),
                                        child: Text(
                                          '$_cartCount',
                                          style: const TextStyle(
                                            color: Colors.white,
                                            fontSize: 10,
                                            fontWeight: FontWeight.bold,
                                          ),
                                        ),
                                      ),
                                    ),
                                  ],
                                )
                              else
                                IconButton(
                                  icon: const Icon(
                                    Icons.shopping_cart_outlined,
                                    color: Color(0xFFF79150),
                                    size: 28,
                                  ),
                                  onPressed: widget.onCartPressed,
                                  tooltip: 'View Cart',
                                ),
                              const SizedBox(width: 8),
                              ElevatedButton(
                                onPressed: widget.onLoginPressed,
                                style: ElevatedButton.styleFrom(
                                  backgroundColor: const Color(0xFF8C4928),
                                  foregroundColor: Colors.white,
                                  padding: const EdgeInsets.symmetric(
                                      horizontal: 32, vertical: 14),
                                  shape: RoundedRectangleBorder(
                                      borderRadius: BorderRadius.circular(30)),
                                  elevation: 3,
                                ),
                                child: const Text(
                                  'Sign In',
                                  style: TextStyle(
                                      fontWeight: FontWeight.w700,
                                      fontSize: 15,
                                      color: Colors.white),
                                ),
                              ),
                            ],
                          ),
                        ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildTrainingButton(
    BuildContext context, {
    required String title,
    required String hoverKey,
    required String overlayKey,
    bool isCybersecurity = false,
  }) {
    final isHovered = widget.hoverStates[hoverKey] ?? false;

    return AnimatedTrainingMenu(
      title: title,
      isHovered: isHovered,
      onHover: widget.onHover,
      onOptionClick: (optionKey) {
        // Always show overlay for all options including trainers
        widget.onShowOverlay(optionKey);
      },
      onMenuVisibilityChanged: widget.onMenuVisibilityChanged,
      isCybersecurity: isCybersecurity,
    );
  }

  void _showMobileMenu(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (context) => Container(
        height: MediaQuery.of(context).size.height * 0.85,
        decoration: BoxDecoration(
          color: colors.surface,
          borderRadius: const BorderRadius.vertical(top: Radius.circular(28)),
          boxShadow: [
            BoxShadow(
                color: colors.shadow.withValues(alpha: 0.3),
                blurRadius: 20,
                offset: const Offset(0, -5)),
          ],
        ),
        child: SafeArea(
          child: Column(
            children: [
              Container(
                margin: const EdgeInsets.only(top: 12),
                width: 40,
                height: 4,
                decoration: BoxDecoration(
                  color: colors.onSurface.withValues(alpha: 0.3),
                  borderRadius: BorderRadius.circular(2),
                ),
              ),
              Expanded(
                child: SingleChildScrollView(
                  padding: const EdgeInsets.fromLTRB(20, 20, 20, 40),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Text(
                            'Training Pathways',
                            style: theme.textTheme.headlineSmall?.copyWith(
                                fontWeight: FontWeight.w800,
                                color: colors.onSurface),
                          ).animate().fadeIn().slideX(begin: -0.2, end: 0),
                          IconButton(
                            icon: Icon(Icons.close_rounded,
                                color: colors.onSurface),
                            onPressed: () => Navigator.pop(context),
                          ),
                        ],
                      ),
                      const SizedBox(height: 20),

                      // Academy Concierge
                      GestureDetector(
                        onTap: () {
                          Navigator.pop(context);
                          _toggleConcierge();
                        },
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                              horizontal: 16, vertical: 12),
                          decoration: BoxDecoration(
                            gradient: const LinearGradient(
                              colors: [
                                AppTheme.hosiMidnight,
                                AppTheme.hosiBrown
                              ],
                            ),
                            borderRadius: BorderRadius.circular(16),
                          ),
                          child: Row(
                            children: [
                              const Icon(Icons.support_agent_rounded,
                                  color: Colors.white, size: 24),
                              const SizedBox(width: 12),
                              Text(
                                'Ask Academy Concierge',
                                style: Theme.of(context)
                                    .textTheme
                                    .titleMedium
                                    ?.copyWith(
                                        color: Colors.white,
                                        fontWeight: FontWeight.w700),
                              ),
                              const Spacer(),
                              const Icon(Icons.arrow_forward_ios_rounded,
                                  color: Colors.white70, size: 16),
                            ],
                          ),
                        ),
                      ).animate().fadeIn(delay: 100.ms).slideY(begin: -0.1),
                      const SizedBox(height: 16),

                      // Theme toggle
                      Consumer<ThemeService>(
                        builder: (context, themeService, child) {
                          return Container(
                            padding: const EdgeInsets.all(16),
                            decoration: BoxDecoration(
                              gradient: LinearGradient(colors: [
                                colors.primary.withValues(alpha: 0.1),
                                colors.secondary.withValues(alpha: 0.1)
                              ]),
                              borderRadius: BorderRadius.circular(16),
                              border: Border.all(
                                  color: colors.primary.withValues(alpha: 0.3)),
                            ),
                            child: Row(
                              children: [
                                Container(
                                  padding: const EdgeInsets.all(8),
                                  decoration: BoxDecoration(
                                    color:
                                        colors.primary.withValues(alpha: 0.2),
                                    borderRadius: BorderRadius.circular(10),
                                  ),
                                  child: Icon(
                                    themeService.isDarkMode
                                        ? Icons.dark_mode
                                        : Icons.light_mode,
                                    color: colors.primary,
                                    size: 24,
                                  ),
                                ),
                                const SizedBox(width: 16),
                                Expanded(
                                  child: Text(
                                    themeService.isDarkMode
                                        ? 'Dark Mode'
                                        : 'Light Mode',
                                    style: theme.textTheme.titleMedium
                                        ?.copyWith(
                                            fontWeight: FontWeight.w700,
                                            color: colors.onSurface),
                                  ),
                                ),
                                Switch(
                                  value: themeService.isDarkMode,
                                  onChanged: (_) => themeService.toggleTheme(),
                                  thumbColor: WidgetStateProperty.resolveWith((states) {
                                    if (states.contains(WidgetState.selected)) {
                                      return colors.primary;
                                    }
                                    return null;
                                  }),
                                ),
                              ],
                            ),
                          );
                        },
                      ),
                      const SizedBox(height: 28),

                      Text(
                        'EXPLORE TRAINING',
                        style: theme.textTheme.labelLarge?.copyWith(
                          color: colors.onSurface.withValues(alpha: 0.6),
                          fontWeight: FontWeight.w700,
                          letterSpacing: 1.2,
                        ),
                      ),
                      const SizedBox(height: 16),

                      // Corporate Training (AI & Blockchain) (expandable)
                      _buildExpandablePathway(
                        context,
                        title: 'Corporate Training',
                        icon: Icons.business_rounded,
                        color: colors.primary,
                        options: [
                          _MenuOption('AI Masterclasses', () {
                            Navigator.pop(context);
                            widget.onNavigate('/enroll/corporate');
                          }),
                          _MenuOption('Custom Cohorts', () {
                            Navigator.pop(context);
                            widget.onNavigate('/enroll/corporate');
                          }),
                          _MenuOption('Cybersecurity Training', () {
                            Navigator.pop(context);
                            widget.onNavigate('/enroll/corporate');
                          }),
                          _MenuOption('Expert Trainers', () {
                            Navigator.pop(context);
                            widget.onShowOverlay('trainers');
                          }),
                        ],
                        delay: 200.ms,
                      ),
                      const SizedBox(height: 16),

                      // Learnerships (expandable)
                      _buildExpandablePathway(
                        context,
                        title: 'Learnerships',
                        icon: Icons.school_rounded,
                        color: AppTheme.successGreen,
                        options: [
                          _MenuOption('12-Month Programme', () {
                            Navigator.pop(context);
                            widget.onNavigate('/enroll/learnerships');
                          }),
                          _MenuOption('Download Brochure', () {
                            Navigator.pop(context);
                            ScaffoldMessenger.of(context).showSnackBar(
                              const SnackBar(content: Text('Downloading brochure...')),
                            );
                          }),
                        ],
                        delay: 300.ms,
                      ),
                      const SizedBox(height: 16),

                      // Industry Training (expandable)
                      _buildExpandablePathway(
                        context,
                        title: 'Industry Training',
                        icon: Icons.engineering_rounded,
                        color: Colors.orange.shade700,
                        options: [
                          _MenuOption('Browse Catalog', () {
                            Navigator.pop(context);
                            widget.onNavigate('/enroll/industry');
                          }),
                          _MenuOption('Schedule Consultation', () {
                            Navigator.pop(context);
                            widget.onNavigate('/enroll/industry');
                          }),
                        ],
                        delay: 400.ms,
                      ),
                      const SizedBox(height: 16),

                      // Custom Selection (expandable)
                      _buildExpandablePathway(
                        context,
                        title: 'Custom Selection',
                        icon: Icons.dashboard_customize_rounded,
                        color: Colors.purple.shade700,
                        options: [
                          _MenuOption('Browse Courses', () {
                            Navigator.pop(context);
                            widget.onNavigate('/enroll/custom');
                          }),
                          _MenuOption('View Cart', () {
                            Navigator.pop(context);
                            widget.onNavigate('/enroll/custom');
                          }),
                        ],
                        delay: 500.ms,
                      ),
                      const SizedBox(height: 16),

                      // Expert Trainers
                      _buildMenuTile(
                        context,
                        title: 'Expert Trainers',
                        icon: Icons.people_rounded,
                        color: Colors.blue.shade700,
                        onTap: () {
                          Navigator.pop(context);
                          widget.onShowOverlay('trainers');
                        },
                        delay: 600.ms,
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildExpandablePathway(
    BuildContext context, {
    required String title,
    required IconData icon,
    required Color color,
    required List<_MenuOption> options,
    required Duration delay,
  }) {
    return Container(
      decoration: BoxDecoration(
        color: Theme.of(context)
            .colorScheme
            .surfaceContainerHighest
            .withValues(alpha: 0.5),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
            color: Theme.of(context).colorScheme.outline.withValues(alpha: 0.3),
            width: 1),
      ),
      child: Theme(
        data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
        child: ExpansionTile(
          leading: Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              gradient:
                  LinearGradient(colors: [color, color.withValues(alpha: 0.7)]),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Icon(icon, color: Colors.white, size: 28),
          ),
          title: Text(
            title,
            style: Theme.of(context)
                .textTheme
                .titleMedium
                ?.copyWith(fontWeight: FontWeight.w700),
          ),
          tilePadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
          childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
          children: options
              .map((opt) => ListTile(
                    leading:
                        const Icon(Icons.arrow_forward_ios_rounded, size: 16),
                    title: Text(opt.label),
                    onTap: opt.onTap,
                    dense: true,
                    visualDensity: VisualDensity.compact,
                  ))
              .toList(),
        ),
      ),
    ).animate(delay: delay).fadeIn().slideY(begin: 0.1, end: 0);
  }

  Widget _buildMenuTile(
    BuildContext context, {
    required String title,
    required IconData icon,
    required Color color,
    required VoidCallback onTap,
    required Duration delay,
  }) {
    return Container(
      decoration: BoxDecoration(
        color: Theme.of(context)
            .colorScheme
            .surfaceContainerHighest
            .withValues(alpha: 0.5),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
            color: Theme.of(context).colorScheme.outline.withValues(alpha: 0.3),
            width: 1),
      ),
      child: ListTile(
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
        leading: Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            gradient:
                LinearGradient(colors: [color, color.withValues(alpha: 0.7)]),
            borderRadius: BorderRadius.circular(12),
          ),
          child: Icon(icon, color: Colors.white, size: 28),
        ),
        title: Text(
          title,
          style: Theme.of(context)
              .textTheme
              .titleMedium
              ?.copyWith(fontWeight: FontWeight.w700),
        ),
        trailing: Icon(Icons.arrow_forward_ios_rounded,
            color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.5),
            size: 18),
        onTap: onTap,
      ),
    ).animate(delay: delay).fadeIn().slideY(begin: 0.1, end: 0);
  }
}

class _MenuOption {
  final String label;
  final VoidCallback onTap;

  _MenuOption(this.label, this.onTap);
}

/// Direct Concierge toggle button — no intermediate AI panel
class _ConciergeButton extends StatefulWidget {
  final VoidCallback onTap;
  final bool isMobile;
  final bool isNarrow;
  final bool isOpen;

  const _ConciergeButton({
    required this.onTap,
    required this.isMobile,
    required this.isNarrow,
    required this.isOpen,
  });

  @override
  State<_ConciergeButton> createState() => _ConciergeButtonState();
}

class _ConciergeButtonState extends State<_ConciergeButton> {
  bool _hovered = false;

  @override
  Widget build(BuildContext context) {
    final active = widget.isOpen || _hovered;
    return MouseRegion(
      cursor: SystemMouseCursors.click,
      onEnter: (_) => setState(() => _hovered = true),
      onExit: (_) => setState(() => _hovered = false),
      child: GestureDetector(
        onTap: widget.onTap,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 220),
          padding: EdgeInsets.symmetric(
            horizontal: widget.isMobile ? 10 : 14,
            vertical: widget.isMobile ? 7 : 9,
          ),
          decoration: BoxDecoration(
            gradient: LinearGradient(
              colors: active
                  ? [AppTheme.hosiBrown, AppTheme.hosiPeach]
                  : [
                      AppTheme.hosiMidnight,
                      AppTheme.hosiBrown.withValues(alpha: 0.85)
                    ],
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
            ),
            borderRadius: BorderRadius.circular(24),
            boxShadow: active
                ? [
                    BoxShadow(
                      color: AppTheme.hosiPeach.withValues(alpha: 0.35),
                      blurRadius: 12,
                      offset: const Offset(0, 4),
                    )
                  ]
                : [],
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(
                widget.isOpen
                    ? Icons.close_rounded
                    : Icons.support_agent_rounded,
                color: Colors.white,
                size: 18,
              ),
              if (!widget.isMobile) ...[
                const SizedBox(width: 8),
                Text(
                  widget.isOpen
                      ? 'Close Concierge'
                      : (widget.isNarrow ? 'Concierge' : 'Ask Academy Concierge'),
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 13,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 0.2,
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
