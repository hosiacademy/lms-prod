// lib/src/presentation/pages/splash/splash_page.dart

import 'package:flutter/material.dart';
import '../onboarding/onboarding_page.dart';
import 'signin_prompt_modal.dart';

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

        // African greetings splash screen with Logo
        if (_showSplash)
          SignInPromptModal(
            onSignIn: () {
              _onSplashComplete();
            },
            onExplore: _onSplashComplete,
            onClose: _onSplashComplete,
          ),
      ],
    );
  }
}
