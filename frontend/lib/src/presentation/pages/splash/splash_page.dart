// lib/src/presentation/pages/splash/splash_page.dart

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../onboarding/onboarding_page.dart';
import 'splash_modal.dart';

class SplashPage extends StatefulWidget {
  const SplashPage({super.key});

  @override
  State<SplashPage> createState() => _SplashPageState();
}

class _SplashPageState extends State<SplashPage> {
  final ValueNotifier<bool> _heroReady = ValueNotifier(false);
  bool _showSplash = true;

  void _onSplashComplete() {
    if (!mounted) return;
    setState(() {
      _showSplash = false;
    });
    // The splash modal has finished animating out.
    // The user is now looking directly at the OnboardingPage behind it.
  }

  @override
  void dispose() {
    _heroReady.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Stack(
      children: [
        // Onboarding page behind (non-interactive while splash is showing)
        AbsorbPointer(
          absorbing: _showSplash,
          child: OnboardingPage(
            onHeroReady: () => _heroReady.value = true,
          ),
        ),

        // First splash: Afrocentric loading screen, dismisses when hero ready
        if (_showSplash)
          SplashModal(
            heroReady: _heroReady,
            onComplete: _onSplashComplete,
          ),
      ],
    );
  }
}
