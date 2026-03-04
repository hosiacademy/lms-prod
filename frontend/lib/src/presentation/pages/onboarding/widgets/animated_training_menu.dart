import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';

/// Animated horizontal training menu that flows stylishly from left margin
class AnimatedTrainingMenu extends StatefulWidget {
  final String title;
  final bool isHovered;
  final Function(String, bool) onHover;
  final Function(String) onOptionClick;
  final Function(bool)? onMenuVisibilityChanged;
  final bool isCybersecurity;

  const AnimatedTrainingMenu({
    super.key,
    required this.title,
    required this.isHovered,
    required this.onHover,
    required this.onOptionClick,
    this.onMenuVisibilityChanged,
    this.isCybersecurity = false,
  });

  @override
  State<AnimatedTrainingMenu> createState() => _AnimatedTrainingMenuState();
}

class _AnimatedTrainingMenuState extends State<AnimatedTrainingMenu> {
  bool _showMenu = false;
  OverlayEntry? _overlayEntry;
  late final GlobalKey _buttonKey =
      GlobalKey(debugLabel: 'TrainingMenu_${widget.title}');
  String? _hoveredOption;

  // Updated list — Custom Selection is now included
  final List<String> _menuOptions = [
    'Corporate Training',
    'Learnerships',
    'Industry Specific & Role-based',
    'Custom Selection', // ← ADDED HERE
    'Trainers',
  ];

  @override
  void dispose() {
    _overlayEntry?.remove();
    _overlayEntry = null;
    super.dispose();
  }

  void _toggleMenu() {
    if (_showMenu) {
      _removeOverlay();
    } else {
      _showOverlay();
    }
  }

  void _showOverlay() {
    final RenderBox? renderBox =
        _buttonKey.currentContext?.findRenderObject() as RenderBox?;
    if (renderBox == null) return;

    final position = renderBox.localToGlobal(Offset.zero);
    final size = renderBox.size;

    _overlayEntry = OverlayEntry(
      builder: (context) => Stack(
        children: [
          // Backdrop to detect clicks outside
          Positioned.fill(
            child: GestureDetector(
              onTap: _removeOverlay,
              behavior: HitTestBehavior.translucent,
              child: Container(
                color: Colors.black.withValues(alpha: 0.3),
              ).animate().fadeIn(duration: const Duration(milliseconds: 200)),
            ),
          ),

          // Menu items — positioned on top of marquee
          Positioned(
            top: position.dy + size.height + 21,
            left: 32,
            child: Material(
              color: Colors.transparent,
              elevation: 8,
              child: _buildAnimatedMenu(),
            ),
          ),
        ],
      ),
    );

    Overlay.of(context).insert(_overlayEntry!);
    if (mounted) {
      setState(() => _showMenu = true);
      widget.onMenuVisibilityChanged?.call(true);
    }
  }

  void _removeOverlay() {
    _overlayEntry?.remove();
    _overlayEntry = null;
    if (mounted) {
      setState(() => _showMenu = false);
      widget.onMenuVisibilityChanged?.call(false);
    }
  }

  Widget _buildAnimatedMenu() {
    final screenWidth = MediaQuery.of(context).size.width;
    final useRow =
        screenWidth >= 1400; // Use Row for perfect alignment on large screens

    return Container(
      constraints: BoxConstraints(
        maxWidth: screenWidth - 64,
      ),
      child: useRow
          ? Row(
              mainAxisSize: MainAxisSize.min,
              mainAxisAlignment: MainAxisAlignment.start,
              crossAxisAlignment: CrossAxisAlignment.center,
              children: List.generate(_menuOptions.length, (index) {
                return Padding(
                  padding: EdgeInsets.only(
                      right: index < _menuOptions.length - 1 ? 12 : 0),
                  child: _buildMenuItem(
                    _menuOptions[index],
                    index,
                    isVertical: false,
                  ),
                );
              }),
            )
          : Wrap(
              spacing: 12,
              runSpacing: 12,
              alignment: WrapAlignment.start,
              children: List.generate(_menuOptions.length, (index) {
                return _buildMenuItem(
                  _menuOptions[index],
                  index,
                  isVertical: false,
                );
              }),
            ),
    );
  }

  Widget _buildMenuItem(String option, int index, {required bool isVertical}) {
    final isHovered = _hoveredOption == option;

    return SizedBox(
      width: 280, // Fixed width for perfect alignment
      height: 56, // Fixed height for perfect alignment
      child: MouseRegion(
        onEnter: (_) {
          if (mounted) {
            Future.microtask(() => setState(() => _hoveredOption = option));
          }
        },
        onExit: (_) {
          if (mounted) {
            Future.microtask(() => setState(() => _hoveredOption = null));
          }
        },
        child: Material(
          color: Colors.transparent,
          child: InkWell(
            onTap: () {
              _removeOverlay();
              if (widget.isCybersecurity && option != 'Trainers') {
                _showCybersecurityInfo(option);
              } else {
                final overlayKey = _getOverlayKey(option);
                if (overlayKey != null) {
                  widget.onOptionClick(overlayKey);
                }
              }
            },
            borderRadius: BorderRadius.circular(12),
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 200),
              padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
              decoration: BoxDecoration(
                color: Theme.of(context).colorScheme.surfaceContainerHighest,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(
                  color: isHovered
                      ? Theme.of(context)
                          .colorScheme
                          .primary
                          .withValues(alpha: 0.7)
                      : Theme.of(context)
                          .colorScheme
                          .primary
                          .withValues(alpha: 0.3),
                  width: isHovered ? 2.0 : 1.5,
                ),
                boxShadow: [
                  BoxShadow(
                    color: Theme.of(context)
                        .colorScheme
                        .primary
                        .withValues(alpha: isHovered ? 0.4 : 0.2),
                    blurRadius: isHovered ? 16 : 12,
                    spreadRadius: isHovered ? 2 : 0,
                    offset: const Offset(0, 4),
                  ),
                ],
              ),
              child: Row(
                children: [
                  AnimatedScale(
                    scale: isHovered ? 1.1 : 1.0,
                    duration: const Duration(milliseconds: 200),
                    child: Icon(
                      _getIconForOption(option),
                      size: 18,
                      color: Theme.of(context).colorScheme.primary,
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      option,
                      style: TextStyle(
                        color: Theme.of(context).colorScheme.onSurface,
                        fontSize: 14,
                        fontWeight:
                            isHovered ? FontWeight.w700 : FontWeight.w600,
                      ),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                  if (isHovered) ...[
                    const SizedBox(width: 4),
                    Icon(
                      Icons.arrow_forward,
                      size: 14,
                      color: Theme.of(context).colorScheme.primary,
                    ),
                  ],
                ],
              ),
            ),
          ),
        ),
      ),
    )
        .animate()
        .fadeIn(
            duration: const Duration(milliseconds: 300),
            delay: Duration(milliseconds: index * 80))
        .slideX(
            begin: -0.3,
            end: 0,
            duration: const Duration(milliseconds: 400),
            delay: Duration(milliseconds: index * 80),
            curve: Curves.easeOutCubic)
        .scale(
            begin: const Offset(0.8, 0.8),
            end: const Offset(1.0, 1.0),
            duration: const Duration(milliseconds: 400),
            delay: Duration(milliseconds: index * 80),
            curve: Curves.easeOutBack)
        .shimmer(
            duration: const Duration(milliseconds: 800),
            delay: Duration(milliseconds: index * 80 + 200),
            color:
                Theme.of(context).colorScheme.primary.withValues(alpha: 0.3));
  }

  IconData _getIconForOption(String option) {
    switch (option) {
      case 'Corporate Training':
        return Icons.business;
      case 'Learnerships':
        return Icons.school;
      case 'Industry Specific & Role-based':
        return Icons.work;
      case 'Custom Selection': // ← Added for Custom Selection
        return Icons.dashboard_customize_rounded;
      case 'Trainers':
        return Icons.person;
      default:
        return Icons.arrow_forward;
    }
  }

  String? _getOverlayKey(String option) {
    switch (option) {
      case 'Corporate Training':
        return 'corporate';
      case 'Learnerships':
        return 'learnerships';
      case 'Industry Specific & Role-based':
        return 'industry';
      case 'Custom Selection': // ← Added here — triggers custom_selection overlay
        return 'custom_selection';
      case 'Trainers':
        return 'trainers';
      default:
        return null;
    }
  }

  void _showCybersecurityInfo(String option) {
    final context = _buttonKey.currentContext;
    if (context != null) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Cybersecurity $option – Coming Soon!'),
          backgroundColor: Theme.of(context).colorScheme.primary,
          behavior: SnackBarBehavior.floating,
          shape:
              RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
          duration: const Duration(seconds: 3),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return MouseRegion(
      key: _buttonKey,
      cursor: SystemMouseCursors.click,
      onEnter: (_) {
        if (mounted) {
          Future.microtask(() => widget.onHover(widget.title, true));
        }
      },
      onExit: (_) {
        if (mounted) {
          Future.microtask(() => widget.onHover(widget.title, false));
        }
      },
      child: GestureDetector(
        onTap: _toggleMenu,
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14),
          decoration: BoxDecoration(
            color: widget.isHovered || _showMenu
                ? Colors.white.withValues(alpha: 0.1)
                : Colors.transparent,
            borderRadius: BorderRadius.circular(12),
            border: _showMenu
                ? Border.all(
                    color: const Color(0xFFF79150).withValues(alpha: 0.5),
                    width: 1.5,
                  )
                : null,
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                widget.title,
                style: TextStyle(
                  fontWeight: FontWeight.w700,
                  fontSize: 15,
                  color: Theme.of(context).colorScheme.onSurface,
                ),
              ),
              const SizedBox(width: 6),
              AnimatedRotation(
                turns: _showMenu ? 0.5 : 0,
                duration: const Duration(milliseconds: 300),
                curve: Curves.easeInOut,
                child: const Icon(
                  Icons.arrow_drop_down_rounded,
                  size: 22,
                  color: Color(0xFFF79150),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
