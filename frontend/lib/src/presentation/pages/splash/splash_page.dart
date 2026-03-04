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
  bool _showSplash = true;
  bool _showMemberPrompt = false;

  void _onSplashComplete() {
    if (!mounted) return;
    setState(() {
      _showSplash = false;
      _showMemberPrompt = true;
    });
  }

  void _onSignIn() {
    if (!mounted) return;
    setState(() => _showMemberPrompt = false);
    // Show login sheet on the onboarding page
    context.go('/onboarding?login=1');
  }

  void _onExploreOrClose() {
    if (!mounted) return;
    setState(() => _showMemberPrompt = false);
    context.go('/onboarding');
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
        // Onboarding page behind (non-interactive while modals are showing)
        AbsorbPointer(
          absorbing: _showSplash || _showMemberPrompt,
          child: OnboardingPage(
            onHeroReady: () => _heroReady.value = true,
          ),
        ),

        // First splash: Afrocentric, triggered by hero carousel load
        if (_showSplash)
          SplashModal(
            heroReady: _heroReady,
            onComplete: _onSplashComplete,
          ),

        // Second splash: member/new user prompt with localised greeting
        if (_showMemberPrompt)
          SignInPromptModal(
            onSignIn: _onSignIn,
            onExplore: _onExploreOrClose,
            onClose: _onExploreOrClose,
          ),
      ],
    );
  }
}
