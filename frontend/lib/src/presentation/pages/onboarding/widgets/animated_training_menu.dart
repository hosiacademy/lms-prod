import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';

/// Simple training menu button that scrolls to Learning Pathways section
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
  late final GlobalKey _buttonKey = GlobalKey(debugLabel: 'TrainingMenu_${widget.title}');

  @override
  void dispose() {
    super.dispose();
  }

  void _scrollToPathways() {
    // Call the callback to scroll to pathways section
    widget.onPathwaysTap?.call();
  }

  IconData _getIconForOption(String option) {
    switch (option) {
      case 'AI & Blockchain Training':
        return Icons.psychology_rounded;
      case 'Cybersecurity Training':
        return Icons.security_rounded;
      default:
        return Icons.arrow_forward;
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
        onTap: () {
          // Direct navigation to pathways section - no dropdown menu
          _scrollToPathways();
        },
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14),
          decoration: BoxDecoration(
            color: widget.isHovered
                ? Colors.white.withValues(alpha: 0.1)
                : Colors.transparent,
            borderRadius: BorderRadius.circular(12),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(
                _getIconForOption(widget.title),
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
              Icon(
                Icons.arrow_downward_rounded,
                size: 20,
                color: const Color(0xFFF79150),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
