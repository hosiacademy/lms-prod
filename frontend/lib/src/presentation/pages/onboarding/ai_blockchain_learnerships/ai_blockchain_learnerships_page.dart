// lib/src/presentation/pages/onboarding/ai_blockchain_learnerships/ai_blockchain_learnerships_page.dart
import 'package:flutter/material.dart';
import '../../learnerships/learnership_enrollment_page.dart';

/// AI & Blockchain Learnerships Page
/// Shows ONLY learnerships with category = 'Technical AI'
class AIBlockchainLearnershipsPage extends StatelessWidget {
  const AIBlockchainLearnershipsPage({super.key});

  @override
  Widget build(BuildContext context) {
    return LearnershipEnrollmentPage(
      embedMode: true,
      initialSpecialization: null,
      categoryFilter: 'Technical AI',  // Changed to match backend category
    );
  }
}
