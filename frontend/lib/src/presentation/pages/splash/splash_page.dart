// lib/src/presentation/pages/splash/splash_page.dart

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../onboarding/onboarding_page.dart';
import 'splash_modal.dart';
import 'signin_prompt_modal.dart';

class SplashPage extends StatefulWidget {
  const SplashPage({super.key});

  @override
  State<SplashPage> createState() => _SplashPageState();
}

class _SplashPageState extends State<SplashPage> {
  final ValueNotifier<bool> _heroReady = ValueNotifier(false);
  bool _showFirstSplash = true;
  bool _showSecondSplash = false;

  void _onFirstSplashComplete() {
    if (!mounted) return;
    setState(() {
      _showFirstSplash = false;
      _showSecondSplash = true;
    });
  }

  void _onSecondSplashComplete() {
    if (!mounted) return;
    setState(() {
      _showSecondSplash = false;
    });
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
          absorbing: _showFirstSplash || _showSecondSplash,
          child: OnboardingPage(
            onHeroReady: () => _heroReady.value = true,
          ),
        ),

        // First splash: Afrocentric loading screen, dismisses when hero ready
        if (_showFirstSplash)
          SplashModal(
            heroReady: _heroReady,
            onComplete: _onFirstSplashComplete,
          ),

        // Second splash: Localized African greetings splash screen
        if (_showSecondSplash)
          SignInPromptModal(
            onSignIn: () {
              _onSecondSplashComplete();
              // Trigger login side sheet from onboarding page
            },
            onExplore: _onSecondSplashComplete,
            onClose: _onSecondSplashComplete,
          ),
      ],
    );
  }
}
