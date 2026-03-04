// lib/src/presentation/pages/splash/splash_modal.dart

import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../core/theme/app_theme.dart';

/// App-wide Splash Modal
/// Shown once per session on app start
class SplashModal extends StatefulWidget {
  final VoidCallback onComplete;

  const SplashModal({super.key, required this.onComplete});

  @override
  State<SplashModal> createState() => _SplashModalState();
}

class _SplashModalState extends State<SplashModal>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(vsync: this);

    // Auto-dismiss after 3 seconds
    _timer = Timer(const Duration(seconds: 3), () {
      if (mounted) widget.onComplete();
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final screenWidth = MediaQuery.of(context).size.width;
    final isSmallScreen = screenWidth < 768;
    final modalWidth = isSmallScreen ? screenWidth * 0.9 : 460.0;
    final modalHeight = isSmallScreen ? 480.0 : 530.0;

    return Material(
      color: Colors.transparent,
      child: Stack(
        children: [
          // Dark overlay with blur
          Positioned.fill(
            child: Container(
              color: const Color(0xFF050C14).withValues(alpha: 0.78),
            ).animate().fadeIn(duration: 350.ms),
          ),

          // Modal card
          Center(
            child: Container(
              width: modalWidth,
              constraints: BoxConstraints(maxHeight: modalHeight),
              decoration: BoxDecoration(
                gradient: const LinearGradient(
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                  colors: [Color(0xFF132030), AppTheme.hosiMidnight],
                ),
                borderRadius: BorderRadius.circular(28),
                border: Border.all(
                  color: AppTheme.hosiPeach.withValues(alpha: 0.2),
                  width: 1,
                ),
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withValues(alpha: 0.55),
                    blurRadius: 60,
                    spreadRadius: 0,
                  ),
                  BoxShadow(
                    color: AppTheme.hosiBrown.withValues(alpha: 0.12),
                    blurRadius: 60,
                    offset: const Offset(0, 20),
                  ),
                ],
              ),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(28),
                child: Stack(
                  children: [
                    // Subtle radial accent
                    Positioned(
                      top: -60,
                      right: -60,
                      child: Container(
                        width: 200,
                        height: 200,
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          gradient: RadialGradient(
                            colors: [
                              AppTheme.hosiPeach.withValues(alpha: 0.07),
                              Colors.transparent,
                            ],
                          ),
                        ),
                      ),
                    ),

                    // Content
                    Center(
                      child: SingleChildScrollView(
                        padding: const EdgeInsets.fromLTRB(44, 48, 44, 44),
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            // Logo circle
                            Container(
                              width: isSmallScreen ? 96 : 112,
                              height: isSmallScreen ? 96 : 112,
                              decoration: BoxDecoration(
                                shape: BoxShape.circle,
                                color: Colors.white.withValues(alpha: 0.05),
                                border: Border.all(
                                  color: AppTheme.hosiPeach.withValues(alpha: 0.25),
                                  width: 1.5,
                                ),
                                boxShadow: [
                                  BoxShadow(
                                    color: AppTheme.hosiPeach.withValues(alpha: 0.12),
                                    blurRadius: 30,
                                  ),
                                ],
                              ),
                              child: Padding(
                                padding: const EdgeInsets.all(20),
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

                            const SizedBox(height: 32),

                            // Label
                            Text(
                              'WELCOME TO',
                              style: GoogleFonts.poppins(
                                fontSize: 11,
                                letterSpacing: 3.5,
                                fontWeight: FontWeight.w700,
                                color: AppTheme.hosiPeach.withValues(alpha: 0.65),
                              ),
                            )
                                .animate()
                                .fadeIn(delay: 400.ms)
                                .slideY(begin: 0.2, end: 0, duration: 500.ms),

                            const SizedBox(height: 10),

                            // Title
                            Text(
                              'Hosi Academy',
                              textAlign: TextAlign.center,
                              style: GoogleFonts.poppins(
                                fontSize: isSmallScreen ? 30 : 38,
                                fontWeight: FontWeight.w800,
                                height: 1.1,
                                color: Colors.white,
                                shadows: [
                                  Shadow(
                                    color: AppTheme.hosiPeach.withValues(alpha: 0.2),
                                    blurRadius: 24,
                                  ),
                                ],
                              ),
                            ).animate().fadeIn(delay: 550.ms).scale(
                                duration: 600.ms, curve: Curves.easeOutBack),

                            const SizedBox(height: 10),

                            Text(
                              'The Future of Learning',
                              textAlign: TextAlign.center,
                              style: GoogleFonts.poppins(
                                fontSize: 14,
                                fontWeight: FontWeight.w400,
                                color: Colors.white.withValues(alpha: 0.45),
                              ),
                            ).animate().fadeIn(delay: 700.ms),

                            const SizedBox(height: 48),

                            // Progress bar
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
                          ],
                        ),
                      ),
                    ),

                    // Close button
                    Positioned(
                      top: 14,
                      right: 14,
                      child: IconButton(
                        onPressed: widget.onComplete,
                        icon: Icon(
                          Icons.close_rounded,
                          color: Colors.white.withValues(alpha: 0.35),
                        ),
                      ),
                    ).animate().fadeIn(delay: 1100.ms),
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
