import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../../../../../core/theme/app_theme.dart';

/// Overlay showing training pathways under AI & Blockchain or Cybersecurity
class PathwaysOverlay extends StatelessWidget {
  final bool isCybersecurity;
  final VoidCallback onHide;
  final Function(String) onNavigate;
  final VoidCallback onShowTrainers;

  const PathwaysOverlay({
    super.key,
    required this.isCybersecurity,
    required this.onHide,
    required this.onNavigate,
    required this.onShowTrainers,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colorScheme = theme.colorScheme;
    final size = MediaQuery.of(context).size;
    final isMobile = size.width < 768;

    final primaryColor = isCybersecurity ? Colors.red.shade700 : AppTheme.hosiBrown;
    final title = isCybersecurity ? 'Cybersecurity Training' : 'AI & Blockchain Training';

    return Stack(
      children: [
        // Backdrop
        Positioned.fill(
          child: GestureDetector(
            onTap: onHide,
            behavior: HitTestBehavior.translucent,
            child: Container(
              color: Colors.black.withValues(alpha: 0.5),
            ),
          ),
        ),

        // Content
        Positioned(
          top: 80,
          left: 0,
          right: 0,
          child: Center(
            child: Container(
              constraints: BoxConstraints(
                maxWidth: isMobile ? size.width - 32 : 600,
                maxHeight: size.height * 0.7,
              ),
              margin: EdgeInsets.symmetric(horizontal: isMobile ? 16 : 0),
              padding: const EdgeInsets.all(24),
              decoration: BoxDecoration(
                color: colorScheme.surface,
                borderRadius: BorderRadius.circular(24),
                boxShadow: [
                  BoxShadow(
                    color: primaryColor.withValues(alpha: 0.3),
                    blurRadius: 30,
                    offset: const Offset(0, 10),
                  ),
                ],
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  // Header
                  Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          gradient: LinearGradient(
                            colors: [primaryColor, primaryColor.withValues(alpha: 0.7)],
                          ),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: Icon(
                          isCybersecurity ? Icons.security_rounded : Icons.psychology_rounded,
                          color: Colors.white,
                          size: 28,
                        ),
                      ),
                      const SizedBox(width: 16),
                      Expanded(
                        child: Text(
                          title,
                          style: theme.textTheme.headlineSmall?.copyWith(
                            fontWeight: FontWeight.w800,
                            color: colorScheme.onSurface,
                          ),
                        ),
                      ),
                      IconButton(
                        icon: Icon(Icons.close_rounded, color: colorScheme.onSurface.withValues(alpha: 0.6)),
                        onPressed: onHide,
                      ),
                    ],
                  ),
                  const SizedBox(height: 24),

                  // Pathways grid
                  Wrap(
                    spacing: 12,
                    runSpacing: 12,
                    alignment: WrapAlignment.center,
                    children: [
                      _PathwayCard(
                        icon: Icons.school_rounded,
                        title: 'Masterclasses',
                        subtitle: isCybersecurity ? 'Cybersecurity Masterclasses' : 'AI & Blockchain Masterclasses',
                        color: primaryColor,
                        onTap: () {
                          onHide();
                          onNavigate('/enroll/corporate');
                        },
                      ),
                      if (!isCybersecurity)
                        _PathwayCard(
                          icon: Icons.groups_rounded,
                          title: 'Custom Cohorts',
                          subtitle: 'Tailored training programs',
                          color: AppTheme.hosiPeach,
                          onTap: () {
                            onHide();
                            onNavigate('/enroll/corporate');
                          },
                        )
                      else
                        _PathwayCard(
                          icon: Icons.work_rounded,
                          title: 'Role-based Modules',
                          subtitle: 'Industry-specific training',
                          color: Colors.orange.shade700,
                          onTap: () {
                            onHide();
                            onNavigate('/enroll/corporate');
                          },
                        ),
                      _PathwayCard(
                        icon: Icons.school_rounded,
                        title: 'Learnerships',
                        subtitle: '12-month accredited programme',
                        color: AppTheme.successGreen,
                        onTap: () {
                          onHide();
                          onNavigate('/enroll/learnerships');
                        },
                      ),
                      _PathwayCard(
                        icon: Icons.business_rounded,
                        title: 'Industry Training',
                        subtitle: 'Enterprise solutions',
                        color: Colors.blue.shade700,
                        onTap: () {
                          onHide();
                          onNavigate('/enroll/industry');
                        },
                      ),
                      _PathwayCard(
                        icon: Icons.dashboard_customize_rounded,
                        title: 'Custom Selection',
                        subtitle: 'Build your own curriculum',
                        color: Colors.purple.shade700,
                        onTap: () {
                          onHide();
                          onNavigate('/enroll/custom');
                        },
                      ),
                      _PathwayCard(
                        icon: Icons.people_rounded,
                        title: 'Expert Trainers',
                        subtitle: 'Meet our instructors',
                        color: Colors.teal.shade700,
                        onTap: () {
                          onHide();
                          onShowTrainers();
                        },
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    ).animate().fadeIn(duration: const Duration(milliseconds: 300)).scale(
      begin: const Offset(0.9, 0.9),
      end: const Offset(1.0, 1.0),
      curve: Curves.easeOutCubic,
    );
  }
}

class _PathwayCard extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final Color color;
  final VoidCallback onTap;

  const _PathwayCard({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: MouseRegion(
        cursor: SystemMouseCursors.click,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 200),
          width: 180,
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: color.withValues(alpha: 0.08),
            borderRadius: BorderRadius.circular(16),
            border: Border.all(
              color: color.withValues(alpha: 0.25),
              width: 1.5,
            ),
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Container(
                padding: const EdgeInsets.all(10),
                decoration: BoxDecoration(
                  color: color.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Icon(icon, color: color, size: 28),
              ),
              const SizedBox(height: 12),
              Text(
                title,
                style: Theme.of(context).textTheme.titleSmall?.copyWith(
                  fontWeight: FontWeight.w700,
                  color: Theme.of(context).colorScheme.onSurface,
                ),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 4),
              Text(
                subtitle,
                style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.6),
                  fontSize: 11,
                ),
                textAlign: TextAlign.center,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),
            ],
          ),
        ),
      ),
    ).animate().fadeIn().scale(
      begin: const Offset(0.95, 0.95),
      end: const Offset(1.0, 1.0),
    );
  }
}
