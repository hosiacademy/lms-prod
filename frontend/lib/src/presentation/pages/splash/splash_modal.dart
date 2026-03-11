// lib/src/presentation/pages/splash/splash_modal.dart

import 'dart:async';
import 'dart:math' as math;
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../../../core/theme/app_theme.dart';

/// Afrocentric first splash modal.
/// Dismisses when [heroReady] becomes true OR after 8 s timeout.
class SplashModal extends StatefulWidget {
  final VoidCallback onComplete;
  final ValueListenable<bool>? heroReady;

  const SplashModal({
    super.key,
    required this.onComplete,
    this.heroReady,
  });

  @override
  State<SplashModal> createState() => _SplashModalState();
}

class _SplashModalState extends State<SplashModal> {
  Timer? _fallbackTimer;
  bool _dismissed = false;

  @override
  void initState() {
    super.initState();
    widget.heroReady?.addListener(_onHeroReady);
    // Fallback: dismiss after 8 seconds even if carousel hasn't loaded
    _fallbackTimer = Timer(const Duration(seconds: 8), _dismiss);
  }

  void _onHeroReady() {
    if (widget.heroReady?.value == true) _dismiss();
  }

  void _dismiss() {
    if (_dismissed) return;
    _dismissed = true;
    _fallbackTimer?.cancel();
    if (mounted) widget.onComplete();
  }

  @override
  void dispose() {
    _fallbackTimer?.cancel();
    widget.heroReady?.removeListener(_onHeroReady);
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final screenWidth = MediaQuery.of(context).size.width;
    final isSmall = screenWidth < 768;
    final modalWidth = isSmall ? screenWidth * 0.92 : 480.0;

    return Material(
      color: Colors.transparent,
      child: Stack(
        children: [
          // Dark semi-transparent overlay
          Positioned.fill(
            child: Container(
              color: const Color(0xFF050C14).withValues(alpha: 0.82),
            ).animate().fadeIn(duration: 300.ms),
          ),

          // Modal card
          Center(
            child: Container(
              width: modalWidth,
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(28),
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withValues(alpha: 0.6),
                    blurRadius: 60,
                  ),
                  BoxShadow(
                    color: AppTheme.hosiBrown.withValues(alpha: 0.15),
                    blurRadius: 60,
                    offset: const Offset(0, 20),
                  ),
                ],
              ),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(28),
                child: Stack(
                  children: [
                    // Afrocentric Kente-pattern background
                    Positioned.fill(
                      child: CustomPaint(
                        painter: _KentePainter(),
                      ),
                    ),
                    // Dark overlay on the pattern for readability
                    Positioned.fill(
                      child: Container(
                        decoration: BoxDecoration(
                          gradient: LinearGradient(
                            begin: Alignment.topCenter,
                            end: Alignment.bottomCenter,
                            colors: [
                              AppTheme.hosiMidnight.withValues(alpha: 0.88),
                              AppTheme.hosiMidnight.withValues(alpha: 0.96),
                            ],
                          ),
                        ),
                      ),
                    ),

                    // Content
                    Padding(
                      padding: EdgeInsets.fromLTRB(
                        isSmall ? 28 : 44,
                        isSmall ? 40 : 48,
                        isSmall ? 28 : 44,
                        isSmall ? 36 : 44,
                      ),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          // Logo circle with gold ring
                          Container(
                            width: isSmall ? 96 : 112,
                            height: isSmall ? 96 : 112,
                            decoration: BoxDecoration(
                              shape: BoxShape.circle,
                              color: Colors.white.withValues(alpha: 0.05),
                              border: Border.all(
                                color: AppTheme.hosiPeach.withValues(alpha: 0.35),
                                width: 2,
                              ),
                              boxShadow: [
                                BoxShadow(
                                  color: AppTheme.hosiPeach.withValues(alpha: 0.18),
                                  blurRadius: 32,
                                ),
                              ],
                            ),
                            child: Padding(
                              padding: const EdgeInsets.all(18),
                              child: Image.asset(
                                'assets/images/logo.png',
                                fit: BoxFit.contain,
                                errorBuilder: (_, __, ___) => const Icon(
                                  Icons.school_rounded,
                                  color: AppTheme.hosiPeach,
                                  size: 48,
                                ),
                              ),
                            ),
                          )
                              .animate()
                              .scale(duration: 800.ms, curve: Curves.easeOutBack)
                              .fadeIn(duration: 600.ms),

                          const SizedBox(height: 28),

                          // Afrocentric tagline
                          Text(
                            '— WELCOME TO —',
                            style: TextStyle(fontFamily: 'Poppins', 
                              fontSize: 10,
                              letterSpacing: 4,
                              fontWeight: FontWeight.w700,
                              color: AppTheme.hosiPeach.withValues(alpha: 0.65),
                            ),
                          ).animate().fadeIn(delay: 400.ms),

                          const SizedBox(height: 10),

                          Text(
                            'Hosi Academy',
                            textAlign: TextAlign.center,
                            style: TextStyle(fontFamily: 'Poppins', 
                              fontSize: isSmall ? 30 : 38,
                              fontWeight: FontWeight.w800,
                              color: Colors.white,
                              letterSpacing: -0.5,
                              shadows: [
                                Shadow(
                                  color: AppTheme.hosiPeach.withValues(alpha: 0.25),
                                  blurRadius: 24,
                                ),
                              ],
                            ),
                          ).animate().fadeIn(delay: 500.ms).scale(
                              duration: 600.ms, curve: Curves.easeOutBack),

                          const SizedBox(height: 8),

                          Text(
                            'The Future of Learning',
                            textAlign: TextAlign.center,
                            style: TextStyle(fontFamily: 'Poppins', 
                              fontSize: 14,
                              color: Colors.white.withValues(alpha: 0.45),
                            ),
                          ).animate().fadeIn(delay: 650.ms),

                          const SizedBox(height: 12),

                          // African decorative divider
                          Row(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              _KenteDivider(),
                              Padding(
                                padding: const EdgeInsets.symmetric(horizontal: 12),
                                child: Text(
                                  '✦',
                                  style: TextStyle(
                                    color: AppTheme.hosiPeach.withValues(alpha: 0.5),
                                    fontSize: 12,
                                  ),
                                ),
                              ),
                              _KenteDivider(),
                            ],
                          ).animate().fadeIn(delay: 800.ms),

                          const SizedBox(height: 36),

                          // Loading progress bar (hosiPeach → hosiBrown)
                          ClipRRect(
                            borderRadius: BorderRadius.circular(99),
                            child: SizedBox(
                              width: 160,
                              height: 3,
                              child: LinearProgressIndicator(
                                backgroundColor:
                                    AppTheme.hosiPeach.withValues(alpha: 0.12),
                                valueColor: const AlwaysStoppedAnimation<Color>(
                                    AppTheme.hosiPeach),
                              ),
                            ),
                          ).animate().fadeIn(delay: 900.ms),

                          const SizedBox(height: 12),

                          Text(
                            'Loading your learning experience...',
                            style: TextStyle(fontFamily: 'Poppins', 
                              fontSize: 11,
                              color: Colors.white.withValues(alpha: 0.3),
                            ),
                          ).animate().fadeIn(delay: 1000.ms),
                        ],
                      ),
                    ),

                    // Skip button (top right)
                    Positioned(
                      top: 12,
                      right: 12,
                      child: TextButton(
                        onPressed: _dismiss,
                        child: Text(
                          'Skip',
                          style: TextStyle(
                            color: Colors.white.withValues(alpha: 0.35),
                            fontSize: 12,
                          ),
                        ),
                      ),
                    ).animate().fadeIn(delay: 2000.ms),
                  ],
                ),
              ),
            ),
          ).animate().scale(duration: 480.ms, curve: Curves.easeOutBack),
        ],
      ),
    );
  }
}

// ─── Kente-inspired geometric background painter ──────────────────────────────
class _KentePainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    // Fill base with hosiMidnight
    canvas.drawRect(
      Rect.fromLTWH(0, 0, size.width, size.height),
      Paint()..color = AppTheme.hosiMidnight,
    );

    // Draw Kente-style diagonal stripe blocks
    _drawKenteStripes(canvas, size);
    _drawAdinkraCorners(canvas, size);
  }

  void _drawKenteStripes(Canvas canvas, Size size) {
    final colors = [
      AppTheme.hosiPeach.withValues(alpha: 0.12),
      AppTheme.hosiBrown.withValues(alpha: 0.10),
      AppTheme.hosiPeach.withValues(alpha: 0.06),
      Colors.white.withValues(alpha: 0.04),
    ];
    const stripeWidth = 32.0;
    const step = stripeWidth * 2.5;
    final paint = Paint()..style = PaintingStyle.fill;

    for (double x = -size.height; x < size.width + size.height; x += step) {
      for (int i = 0; i < colors.length; i++) {
        paint.color = colors[i % colors.length];
        final path = Path();
        final offset = x + i * stripeWidth * 0.8;
        path.moveTo(offset, 0);
        path.lineTo(offset + stripeWidth * 0.6, 0);
        path.lineTo(offset + stripeWidth * 0.6 + size.height, size.height);
        path.lineTo(offset + size.height, size.height);
        path.close();
        canvas.drawPath(path, paint);
      }
    }
  }

  void _drawAdinkraCorners(Canvas canvas, Size size) {
    // Draw subtle geometric squares in corners (Adinkra-inspired)
    final paint = Paint()
      ..color = AppTheme.hosiPeach.withValues(alpha: 0.08)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.5;

    final corners = [
      Offset(24, 24),
      Offset(size.width - 24, 24),
      Offset(24, size.height - 24),
      Offset(size.width - 24, size.height - 24),
    ];

    for (final c in corners) {
      canvas.drawRect(Rect.fromCenter(center: c, width: 20, height: 20), paint);
      canvas.drawRect(Rect.fromCenter(center: c, width: 12, height: 12), paint);
      // Rotated square (diamond)
      final path = Path();
      path.moveTo(c.dx, c.dy - 14);
      path.lineTo(c.dx + 14, c.dy);
      path.lineTo(c.dx, c.dy + 14);
      path.lineTo(c.dx - 14, c.dy);
      path.close();
      canvas.drawPath(path, paint..color = AppTheme.hosiBrown.withValues(alpha: 0.12));
    }
  }

  @override
  bool shouldRepaint(_KentePainter oldDelegate) => false;
}

// ─── Kente-style coloured divider bar ────────────────────────────────────────
class _KenteDivider extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        _block(AppTheme.hosiPeach, 18),
        _block(AppTheme.hosiBrown, 10),
        _block(AppTheme.hosiPeach.withValues(alpha: 0.4), 6),
      ],
    );
  }

  Widget _block(Color color, double width) => Container(
        width: width,
        height: 4,
        decoration: BoxDecoration(
          color: color,
          borderRadius: BorderRadius.circular(2),
        ),
        margin: const EdgeInsets.symmetric(horizontal: 1),
      );
}
