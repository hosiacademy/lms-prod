import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../../../core/theme/app_theme.dart';

class LearningPathwaysCompact extends StatelessWidget {
  final Function(String route) onPathSelected;

  const LearningPathwaysCompact({
    super.key,
    required this.onPathSelected,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colorScheme = theme.colorScheme;

    final pathways = [
      _Pathway(
        title: 'Corporate Training',
        icon: Icons.business_rounded,
        color: AppTheme.hosiBrown,
        route: '/enroll/corporate',
        svgAsset: 'assets/images/pathways/corporate_training.svg',
        showImage: true,
      ),
      _Pathway(
        title: 'Learnerships',
        icon: Icons.school_rounded,
        color: AppTheme.successGreen,
        route: '/enroll/learnerships',
        showImage: false,
      ),
      _Pathway(
        title: 'Industry Specific & Role-based',
        icon: Icons.engineering_rounded,
        color: const Color(0xFF1E88E5),
        route: '/enroll/industry',
        svgAsset: 'assets/images/pathways/industry_training.svg',
        showImage: true,
      ),
      _Pathway(
        title: 'Custom Selection',
        icon: Icons.dashboard_customize_rounded,
        color: AppTheme.hosiPeach,
        route: '/enroll/custom',
        svgAsset: 'assets/images/pathways/custom_selection.svg',
        showImage: true,
      ),
      _Pathway(
        title: 'Expert Trainers',
        icon: Icons.person_rounded,
        color: const Color(0xFFF79150),
        route: 'trainers',
        svgAsset: 'assets/images/pathways/masterclasses.svg',
        showImage: true,
      ),
    ];

    return Wrap(
      spacing: 16,
      runSpacing: 16,
      alignment: WrapAlignment.center,
      children: pathways
          .asMap()
          .entries
          .map((entry) {
            final index = entry.key;
            final pathway = entry.value;
            return GestureDetector(
              onTap: () => onPathSelected(pathway.route),
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 200),
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: pathway.color.withValues(alpha: 0.08),
                  borderRadius: BorderRadius.circular(16),
                  border: Border.all(
                    color: pathway.color.withValues(alpha: 0.25),
                    width: 1.5,
                  ),
                  boxShadow: [
                    BoxShadow(
                      color: pathway.color.withValues(alpha: 0.1),
                      blurRadius: 8,
                      offset: const Offset(0, 2),
                    ),
                  ],
                ),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    // SVG Image or Icon
                    if (pathway.showImage && pathway.svgAsset != null) ...[
                      SizedBox(
                        width: 80,
                        height: 80,
                        child: SvgPicture.asset(
                          pathway.svgAsset!,
                          fit: BoxFit.contain,
                        ),
                      ),
                      const SizedBox(height: 8),
                    ] else ...[
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: pathway.color.withValues(alpha: 0.15),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: Icon(pathway.icon, color: pathway.color, size: 28),
                      ),
                      const SizedBox(height: 8),
                    ],
                    // Title
                    Text(
                      pathway.title,
                      style: GoogleFonts.plusJakartaSans(
                        fontSize: 13,
                        fontWeight: FontWeight.w700,
                        color: colorScheme.onSurface,
                      ),
                      textAlign: TextAlign.center,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ],
                ),
              ),
            ).animate(delay: Duration(milliseconds: index * 80)).fadeIn().slideY(begin: 0.15, end: 0);
          })
          .toList(),
    );
  }
}

class _Pathway {
  final String title;
  final IconData icon;
  final Color color;
  final String route;
  final String? svgAsset;
  final bool showImage;

  const _Pathway({
    required this.title,
    required this.icon,
    required this.color,
    required this.route,
    this.svgAsset,
    this.showImage = false,
  });
}
