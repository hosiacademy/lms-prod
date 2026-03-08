import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';

/// Training menu button that opens overlay showing 4 pathway cards
class AnimatedTrainingMenu extends StatefulWidget {
  final String title;
  final bool isHovered;
  final Function(String, bool) onHover;
  final Function(String) onOptionClick;
  final Function(bool)? onMenuVisibilityChanged;
  final bool isCybersecurity;
  final VoidCallback? onPathwaysTap;

  const AnimatedTrainingMenu({
    super.key,
    required this.title,
    required this.isHovered,
    required this.onHover,
    required this.onOptionClick,
    this.onMenuVisibilityChanged,
    this.isCybersecurity = false,
    this.onPathwaysTap,
  });

  @override
  State<AnimatedTrainingMenu> createState() => _AnimatedTrainingMenuState();
}

class _AnimatedTrainingMenuState extends State<AnimatedTrainingMenu> {
  bool _showMenu = false;
  OverlayEntry? _overlayEntry;
  late final GlobalKey _buttonKey = GlobalKey(debugLabel: 'TrainingMenu_${widget.title}');

  @override
  void dispose() {
    _overlayEntry?.remove();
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
    final RenderBox? renderBox = _buttonKey.currentContext?.findRenderObject() as RenderBox?;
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
              child: Container(color: Colors.transparent),
            ),
          ),
          // Pathway cards overlay
          Positioned(
            top: position.dy + size.height + 12,
            left: 16,
            child: Material(
              color: Colors.transparent,
              elevation: 8,
              child: _buildPathwayCards(),
            ),
          ),
        ],
      ),
    );

    Overlay.of(context).insert(_overlayEntry!);
    setState(() => _showMenu = true);
    widget.onMenuVisibilityChanged?.call(true);
  }

  void _removeOverlay() {
    _overlayEntry?.remove();
    _overlayEntry = null;
    setState(() => _showMenu = false);
    widget.onMenuVisibilityChanged?.call(false);
  }

  Widget _buildPathwayCards() {
    final theme = Theme.of(context);
    final colorScheme = theme.colorScheme;
    
    final pathways = [
      _PathwayOption(
        title: 'Corporate Training',
        icon: Icons.business_rounded,
        color: const Color(0xFF8C4928),
        route: '/enroll/corporate',
      ),
      _PathwayOption(
        title: 'Learnerships',
        icon: Icons.school_rounded,
        color: const Color(0xFF28BC8C),
        route: '/enroll/learnerships',
      ),
      _PathwayOption(
        title: 'Industry & Role Based Training',
        icon: Icons.engineering_rounded,
        color: const Color(0xFF8C4928),
        route: '/enroll/industry',
      ),
      _PathwayOption(
        title: 'Custom Selection',
        icon: Icons.dashboard_customize_rounded,
        color: const Color(0xFFF79150),
        route: '/enroll/custom',
      ),
    ];

    return Container(
      width: 280,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: colorScheme.surface,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: colorScheme.primary.withValues(alpha: 0.3),
          width: 1.5,
        ),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.2),
            blurRadius: 20,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: pathways
            .asMap()
            .entries
            .map((entry) => _buildPathwayCard(entry.value, entry.key))
            .toList(),
      ),
    ).animate().fadeIn(duration: const Duration(milliseconds: 200)).slideY(
      begin: -0.1,
      end: 0,
    );
  }

  Widget _buildPathwayCard(_PathwayOption pathway, int index) {
    final theme = Theme.of(context);
    final colorScheme = theme.colorScheme;
    
    return GestureDetector(
      onTap: () {
        _removeOverlay();
        widget.onOptionClick(pathway.route);
      },
      child: MouseRegion(
        cursor: SystemMouseCursors.click,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 200),
          margin: const EdgeInsets.only(bottom: 12),
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(
            color: pathway.color.withValues(alpha: 0.08),
            borderRadius: BorderRadius.circular(12),
            border: Border.all(
              color: pathway.color.withValues(alpha: 0.25),
              width: 1.5,
            ),
          ),
          child: Row(
            children: [
              Container(
                padding: const EdgeInsets.all(10),
                decoration: BoxDecoration(
                  color: pathway.color.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Icon(
                  pathway.icon,
                  color: pathway.color,
                  size: 24,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  pathway.title,
                  style: theme.textTheme.titleSmall?.copyWith(
                    fontWeight: FontWeight.w700,
                    color: colorScheme.onSurface,
                  ),
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                ),
              ),
              Icon(
                Icons.arrow_forward_ios_rounded,
                color: pathway.color,
                size: 16,
              ),
            ],
          ),
        ),
      ),
    ).animate(
      delay: Duration(milliseconds: index * 50),
    ).fadeIn().slideX(begin: -0.1, end: 0);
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
              Icon(
                widget.title == 'AI & Blockchain Training'
                    ? Icons.psychology_rounded
                    : Icons.security_rounded,
                size: 18,
                color: const Color(0xFFF79150),
              ),
              const SizedBox(width: 8),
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
                child: const Icon(
                  Icons.arrow_drop_down_rounded,
                  size: 20,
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

class _PathwayOption {
  final String title;
  final IconData icon;
  final Color color;
  final String route;

  _PathwayOption({
    required this.title,
    required this.icon,
    required this.color,
    required this.route,
  });
}
