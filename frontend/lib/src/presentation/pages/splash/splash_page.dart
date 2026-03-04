// lib/src/presentation/pages/splash/splash_page.dart

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../onboarding/onboarding_page.dart';
import 'splash_modal.dart';

/// Splash page: renders the OnboardingPage as the background
/// and overlays the SplashModal on top so the landing page is
/// visible through the dark backdrop while the app is loading.
class SplashPage extends StatelessWidget {
  const SplashPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Stack(
      children: [
        // Onboarding page visible behind the splash modal
        const AbsorbPointer(
          absorbing: true,
          child: OnboardingPage(),
        ),

        // Splash modal overlay on top
        SplashModal(
          onComplete: () => context.go('/onboarding'),
        ),
      ],
    );
  }
}
