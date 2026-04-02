// lib/src/presentation/pages/learnerships/learnership_enrollment_page.dart

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../../core/services/auth_service.dart';

import 'components/learnership_filters.dart';
import 'components/learnership_marquee.dart';
import 'providers/learnership_data_provider.dart';
import '../../../data/models/learnership.dart';
import '../../../core/utils/course_icons.dart';
import '../../widgets/headers/enrollment_page_header.dart';
import '../../widgets/ai/native_ai_assistant.dart';
import '../../widgets/panels/bulk_enrollment_panel.dart';
import '../../widgets/common/slide_in_panel.dart';
import '../../widgets/modals/multi_step_learnership_enrollment_modal.dart';
import '../../../core/services/currency_service.dart';

// ──────────────────────────────────────────────
//  Pathway Detail Modal (purely descriptive - no enrollment/start button)
// ──────────────────────────────────────────────

class PathwayDetailModal extends StatelessWidget {
  final String pathwayTitle;
  final Color pathwayColor;
  final String description;
  final String? focusArea;
  final List<String> prerequisites;
  final List<String> certifications;
  final List<String> projects;
  final String? priceFormatted;
  final String? depositFormatted;

  const PathwayDetailModal({
    super.key,
    required this.pathwayTitle,
    required this.pathwayColor,
    required this.description,
    this.focusArea,
    required this.prerequisites,
    required this.certifications,
    required this.projects,
    this.priceFormatted,
    this.depositFormatted,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Dialog(
      backgroundColor: Colors.transparent,
      insetPadding: const EdgeInsets.all(20),
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 620, maxHeight: 720),
        child: Container(
          decoration: BoxDecoration(
            color: colors.surface,
            borderRadius: BorderRadius.circular(20),
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              // Header
              Container(
                padding: const EdgeInsets.all(24),
                decoration: BoxDecoration(
                  color: pathwayColor.withValues(alpha: 0.08),
                  borderRadius:
                      const BorderRadius.vertical(top: Radius.circular(20)),
                ),
                child: Row(
                  children: [
                    Container(
                      width: 64,
                      height: 64,
                      decoration: BoxDecoration(
                        color: pathwayColor.withValues(alpha: 0.15),
                        borderRadius: BorderRadius.circular(16),
                        border: Border.all(color: pathwayColor, width: 2),
                      ),
                      child: Icon(Icons.school, color: pathwayColor, size: 36),
                    ),
                    const SizedBox(width: 20),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            pathwayTitle,
                            style: theme.textTheme.titleLarge?.copyWith(
                              fontWeight: FontWeight.w800,
                              color: colors.onSurface,
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            'Technical AI Career Pathway',
                            style: theme.textTheme.bodyMedium?.copyWith(
                              color: colors.onSurface,
                            ),
                          ),
                        ],
                      ),
                    ),
                    IconButton(
                      icon: const Icon(Icons.close),
                      onPressed: () => Navigator.of(context).pop(),
                    ),
                  ],
                ),
              ),

              // Scrollable content - descriptive only
              Flexible(
                child: SingleChildScrollView(
                  padding: const EdgeInsets.all(24),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Focus Area',
                        style: theme.textTheme.titleMedium?.copyWith(
                          fontWeight: FontWeight.w700,
                          color: colors.primary,
                        ),
                      ),
                      const SizedBox(height: 12),
                      Text(
                        focusArea ?? description,
                        style: theme.textTheme.bodyMedium?.copyWith(
                          color: colors.onSurface,
                          height: 1.5,
                        ),
                      ),
                      if (priceFormatted != null) ...[
                        const SizedBox(height: 24),
                        Container(
                          padding: const EdgeInsets.all(16),
                          decoration: BoxDecoration(
                            color: pathwayColor.withValues(alpha: 0.08),
                            borderRadius: BorderRadius.circular(12),
                            border: Border.all(color: pathwayColor.withValues(alpha: 0.3)),
                          ),
                          child: Row(
                            children: [
                              Icon(Icons.payments_outlined, color: pathwayColor, size: 22),
                              const SizedBox(width: 12),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      'Total Programme Cost',
                                      style: TextStyle(
                                        fontSize: 12,
                                        color: colors.onSurface.withValues(alpha: 0.6),
                                      ),
                                    ),
                                    Text(
                                      priceFormatted!,
                                      style: TextStyle(
                                        fontSize: 20,
                                        fontWeight: FontWeight.w800,
                                        color: pathwayColor,
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                              if (depositFormatted != null)
                                Column(
                                  crossAxisAlignment: CrossAxisAlignment.end,
                                  children: [
                                    Text(
                                      'Deposit from',
                                      style: TextStyle(
                                        fontSize: 11,
                                        color: colors.onSurface.withValues(alpha: 0.5),
                                      ),
                                    ),
                                    Text(
                                      depositFormatted!,
                                      style: TextStyle(
                                        fontSize: 15,
                                        fontWeight: FontWeight.w700,
                                        color: colors.onSurface,
                                      ),
                                    ),
                                  ],
                                ),
                            ],
                          ),
                        ),
                      ],
                      if (prerequisites.isNotEmpty) ...[
                        const SizedBox(height: 32),
                        Text(
                          'Prerequisites',
                          style: theme.textTheme.titleMedium?.copyWith(
                            fontWeight: FontWeight.w700,
                            color: colors.primary,
                          ),
                        ),
                        const SizedBox(height: 12),
                        ...prerequisites.map((req) => Padding(
                              padding: const EdgeInsets.only(bottom: 10),
                              child: Row(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Icon(Icons.check_circle_outline,
                                      size: 18, color: pathwayColor),
                                  const SizedBox(width: 12),
                                  Expanded(
                                      child: Text(req,
                                          style: const TextStyle(
                                              height: 1.4, fontSize: 13))),
                                ],
                              ),
                            )),
                      ],
                      if (certifications.isNotEmpty) ...[
                        const SizedBox(height: 32),
                        Text(
                          'Certifications You\'ll Earn',
                          style: theme.textTheme.titleMedium?.copyWith(
                            fontWeight: FontWeight.w700,
                            color: colors.primary,
                          ),
                        ),
                        const SizedBox(height: 12),
                        ...certifications.map((cert) => Padding(
                              padding: const EdgeInsets.only(bottom: 10),
                              child: Row(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Icon(Icons.verified,
                                      size: 18, color: pathwayColor),
                                  const SizedBox(width: 12),
                                  Expanded(
                                      child: Text(cert,
                                          style: const TextStyle(
                                              height: 1.4, fontSize: 13))),
                                ],
                              ),
                            )),
                      ],
                      const SizedBox(height: 32),
                      Text(
                        'Key Projects',
                        style: theme.textTheme.titleMedium?.copyWith(
                          fontWeight: FontWeight.w700,
                          color: colors.primary,
                        ),
                      ),
                      const SizedBox(height: 12),
                      ...projects.map((project) => Padding(
                            padding: const EdgeInsets.only(bottom: 10),
                            child: Row(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Icon(Icons.assignment_turned_in,
                                    size: 18, color: pathwayColor),
                                const SizedBox(width: 12),
                                Expanded(
                                    child: Text(project,
                                        style: const TextStyle(height: 1.4))),
                              ],
                            ),
                          )),
                      const SizedBox(height: 40),
                    ],
                  ),
                ),
              ),

              // Footer - just close (descriptive only)
              Container(
                padding: const EdgeInsets.all(20),
                decoration: BoxDecoration(
                  color: colors.surfaceContainerHighest.withValues(alpha: 0.25),
                  border: Border(top: BorderSide(color: colors.outlineVariant)),
                ),
                child: Row(
                  children: [
                    Expanded(
                      child: ElevatedButton(
                        onPressed: () => Navigator.of(context).pop(),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: colors.outlineVariant,
                          foregroundColor: colors.onSurface,
                          padding: const EdgeInsets.symmetric(vertical: 16),
                          shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(12)),
                        ),
                        child: const Text('CLOSE',
                            style: TextStyle(fontWeight: FontWeight.w700)),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

// ──────────────────────────────────────────────
//  Main Page
// ──────────────────────────────────────────────

class LearnershipEnrollmentPage extends StatefulWidget {
  final String? initialSpecialization;
  final bool embedMode;
  final String? categoryFilter;  // NEW: Filter by category (e.g., 'Cybersecurity', 'AI & Blockchain')
  
  const LearnershipEnrollmentPage({
    super.key,
    this.initialSpecialization,
    this.embedMode = false,
    this.categoryFilter,  // Default to null (no filter)
  });

  @override
  State<LearnershipEnrollmentPage> createState() =>
      _LearnershipEnrollmentPageState();
}

class _LearnershipEnrollmentPageState extends State<LearnershipEnrollmentPage> {
  late LearnershipDataProvider _dataProvider;
  final TextEditingController _searchController = TextEditingController();
  final FocusNode _searchFocusNode = FocusNode();
  final GlobalKey<NativeAIAssistantState> _aiAssistantKey =
      GlobalKey<NativeAIAssistantState>();
  bool _showPathwaysDiagram = false;

  @override
  void initState() {
    super.initState();
    // Filter by category if provided, otherwise default to AI & Blockchain for backward compatibility
    final category = widget.categoryFilter ?? 'AI & Blockchain';
    _dataProvider = LearnershipDataProvider(
        initialSpecialization: widget.initialSpecialization,
        categoryFilter: category);
    _dataProvider.loadLearnerships();

    _searchController.addListener(() {
      _dataProvider.setSearchQuery(_searchController.text);
    });
  }

  @override
  void dispose() {
    _dataProvider.dispose();
    _searchController.dispose();
    _searchFocusNode.dispose();
    super.dispose();
  }

  void _setLearnershipAsPrompt(String learnershipName) {
    _aiAssistantKey.currentState?.setPromptAndRespond(learnershipName);
  }

  @override
  Widget build(BuildContext context) {
    if (widget.embedMode) {
      return _buildMainContent();
    }

    return Scaffold(
      backgroundColor: Theme.of(context).colorScheme.surface,
      resizeToAvoidBottomInset: true,
      body: _buildMainContent(),
    );
  }

  Widget _buildMainContent() {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Column(
      children: [
        if (!widget.embedMode)
          EnrollmentPageHeader(
            title: 'Learnerships',
            subtitle: 'Work-Integrated Learning Programs',
            searchController: _searchController,
            onBack: () {
              if (Navigator.of(context).canPop()) {
                Navigator.of(context).pop();
              } else {
                context.go('/onboarding');
              }
            },
          ),
        if (widget.embedMode)
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 20, 20, 0),
            child: TextField(
              controller: _searchController,
              focusNode: _searchFocusNode,
              decoration: InputDecoration(
                hintText: 'Search learnerships...',
                prefixIcon: const Icon(Icons.search),
                suffixIcon: IconButton(
                  icon: const Icon(Icons.mic),
                  onPressed: () => _aiAssistantKey.currentState?.expandAI(),
                ),
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(12),
                  borderSide: BorderSide(
                    color: colors.outline.withValues(alpha: 0.1),
                  ),
                ),
                filled: true,
                fillColor:
                    colors.surfaceContainerHighest.withValues(alpha: 0.3),
              ),
            ),
          ),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
          decoration: BoxDecoration(
            color: colors.surface,
            border: Border(
                bottom: BorderSide(
                    color: colors.outline.withValues(alpha: 0.1), width: 1)),
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              ValueListenableBuilder<LearnershipState>(
                valueListenable: _dataProvider.stateNotifier,
                builder: (context, state, _) => Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      state.categoryName ?? 'Career Pathways',
                      style: theme.textTheme.titleMedium?.copyWith(
                          fontWeight: FontWeight.w700, color: colors.onSurface),
                    ),
                    Text(
                      '${state.learnerships.length} programme${state.learnerships.length == 1 ? '' : 's'}',
                      style: theme.textTheme.bodySmall
                          ?.copyWith(color: colors.onSurface),
                    ),
                  ],
                ),
              ),
              ElevatedButton.icon(
                onPressed: () => setState(
                    () => _showPathwaysDiagram = !_showPathwaysDiagram),
                icon: Icon(
                    _showPathwaysDiagram ? Icons.close : Icons.account_tree,
                    size: 18),
                label: Text(_showPathwaysDiagram ? 'Close' : 'View Pathways'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: colors.primary,
                  foregroundColor: colors.onPrimary,
                  padding:
                      const EdgeInsets.symmetric(horizontal: 20, vertical: 10),
                  shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(25)),
                ),
              ),
            ],
          ),
        ),
        if (_showPathwaysDiagram) _buildPathwaysDiagram(theme, colors),
        Container(
          decoration: BoxDecoration(
            color: colors.surface,
            border: Border(
                bottom: BorderSide(
                    color: colors.outline.withValues(alpha: 0.1), width: 1)),
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Padding(
                padding:
                    const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
                child: ValueListenableBuilder<LearnershipState>(
                  valueListenable: _dataProvider.stateNotifier,
                  builder: (context, state, _) {
                    return LearnershipFilters(
                      selectedSpecialization: state.selectedSpecialization,
                      selectedCountry: state.selectedCountry,
                      selectedCity: state.selectedCity,
                      countries: state.countries,
                      cities: state.cities,
                      specializations: state.specializations,
                      onSpecializationChanged: (val) {
                        _dataProvider.setSpecialization(val);
                        _setLearnershipAsPrompt(
                            'Tell me about the $val career pathway');
                      },
                      onCountryChanged: _dataProvider.setCountry,
                      onCityChanged: _dataProvider.setCity,
                    );
                  },
                ),
              ),
              ValueListenableBuilder<LearnershipState>(
                valueListenable: _dataProvider.stateNotifier,
                builder: (context, state, _) {
                  return Container(
                    height: 48,
                    decoration: BoxDecoration(
                      border: Border(
                          top: BorderSide(
                              color: colors.outlineVariant
                                  .withValues(alpha: 0.1))),
                      color: colors.surfaceContainerHighest,
                    ),
                    child: LearnershipMarquee(
                      enrollmentOpen: state.enrollmentOpen,
                      upcoming: state.upcoming,
                      onMarqueeItemTap: (learnership) =>
                          _setLearnershipAsPrompt(learnership.title),
                    ),
                  );
                },
              ),
            ],
          ),
        ),
        Expanded(
          child: ValueListenableBuilder<LearnershipState>(
            valueListenable: _dataProvider.stateNotifier,
            builder: (context, state, _) {
              if (state.isLoading)
                return Center(
                    child: CircularProgressIndicator(color: colors.primary));
              if (state.error != null) {
                return Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(Icons.cloud_off,
                            size: 64,
                            color: colors.onSurface.withValues(alpha: 0.3)),
                        const SizedBox(height: 16),
                        Text(
                          state.error!,
                          textAlign: TextAlign.center,
                          style: theme.textTheme.bodyLarge?.copyWith(
                            color: colors.onSurface.withValues(alpha: 0.7),
                          ),
                        ),
                        const SizedBox(height: 24),
                        ElevatedButton.icon(
                          onPressed: () => _dataProvider.refresh(),
                          icon: const Icon(Icons.refresh),
                          label: const Text('Try Again'),
                          style: ElevatedButton.styleFrom(
                            backgroundColor: colors.primary,
                            foregroundColor: colors.onPrimary,
                            padding: const EdgeInsets.symmetric(
                                horizontal: 24, vertical: 12),
                            shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(25)),
                          ),
                        ),
                      ],
                    ),
                  ),
                );
              }
              if (state.learnerships.isEmpty) {
                return Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Icon(Icons.search_off, size: 64, color: colors.onSurface),
                      const SizedBox(height: 16),
                      Text('No learnerships found',
                          style: theme.textTheme.titleMedium
                              ?.copyWith(color: colors.onSurface)),
                    ],
                  ),
                );
              }

              return LayoutBuilder(
                builder: (context, constraints) {
                  final isMobile = constraints.maxWidth < 600;
                  return GridView.builder(
                padding: EdgeInsets.all(isMobile ? 12 : 16),
                physics: const AlwaysScrollableScrollPhysics(),
                gridDelegate: SliverGridDelegateWithMaxCrossAxisExtent(
                  maxCrossAxisExtent: isMobile ? constraints.maxWidth : 380,
                  childAspectRatio: isMobile ? 1.1 : 0.92,
                  crossAxisSpacing: isMobile ? 12 : 16,
                  mainAxisSpacing: isMobile ? 12 : 16,
                ),
                itemCount: state.learnerships.length,
                itemBuilder: (context, index) {
                  final learnership = state.learnerships[index];
                  return _LearnershipCard(
                    learnership: learnership,
                    onTitleTap: () => _setLearnershipAsPrompt(
                        learnership.title), // Title click → AI prompt
                    onCardTap: () {
                      // Trigger AI Architect when showing interest (card tap)
                      _setLearnershipAsPrompt(learnership.displayName);
                      _showPathwayDetails(context,
                          learnership); // Card body click → descriptive modal
                    },
                    onEnroll: () => _showEnrollmentModal(learnership),
                  );
                },
                  );
                },
              );
            },
          ),
        ),
      ],
    );
  }

  void _showPathwayDetails(BuildContext context, Learnership learnership) {
    final pathwayData = _getPathwayData(learnership.specialization);

    showDialog(
      context: context,
      builder: (context) => PathwayDetailModal(
        pathwayTitle: learnership.displayName,
        pathwayColor: CourseIcons.getColorForSpecialization(
            learnership.specialization, Theme.of(context).colorScheme),
        description: learnership.description ??
            pathwayData['description'] ??
            'No description available.',
        focusArea: learnership.focus,
        prerequisites: learnership.prerequisites ?? [],
        certifications: pathwayData['certifications'] ?? [],
        projects: pathwayData['projects'] ?? [],
        priceFormatted: learnership.formattedPrice,
        depositFormatted: CurrencyService.instance.formatUSDAmount(
          learnership.calculatedPriceUsd * 0.30,
        ),
      ),
    );
  }

  Map<String, dynamic> _getPathwayData(String pathway) {
    return {
      'description':
          'A comprehensive 6-9 month programme designed to build expertise in $pathway through hands-on projects and industry certifications.',
      'certifications': [
        'AICerts Foundation Certification',
        'AWS/Azure/GCP Cloud Certification',
        'Industry Partner Certification',
      ],
      'projects': [
        'Capstone Project solving real-world problems',
        '3-5 practical application projects',
        'Professional portfolio development',
      ],
    };
  }

  Widget _buildPathwaysDiagram(ThemeData theme, ColorScheme colors) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: colors.surfaceContainerHighest.withValues(alpha: 0.3),
        border: Border(
            bottom: BorderSide(
                color: colors.outline.withValues(alpha: 0.1), width: 1)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.account_tree, color: colors.primary, size: 24),
              const SizedBox(width: 10),
              Text('4-Phase Learning Journey',
                  style: theme.textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w700, color: colors.primary)),
            ],
          ),
          const SizedBox(height: 16),
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              color: colors.surface,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: colors.outline.withValues(alpha: 0.2)),
            ),
            child: Column(
              children: [
                Row(
                  children: [
                    _buildPhaseCard(
                        'Foundation',
                        'Months 1-2',
                        'Build core AI fundamentals',
                        Icons.library_books,
                        colors.primary),
                    const SizedBox(width: 12),
                    _buildPhaseCard(
                        'Specialization',
                        'Months 3-4',
                        'Earn vendor certifications',
                        Icons.build,
                        colors.secondary),
                    const SizedBox(width: 12),
                    _buildPhaseCard(
                        'Application',
                        'Months 5-6',
                        'Deliver capstone project',
                        Icons.rocket_launch,
                        colors.tertiary),
                    const SizedBox(width: 12),
                    _buildPhaseCard(
                        'Readiness',
                        'Months 7-9',
                        'Prepare for job placement',
                        Icons.work,
                        colors.primary),
                  ],
                ),
                const SizedBox(height: 20),
                Container(
                  height: 2,
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      colors: [
                        colors.primary.withValues(alpha: 0.3),
                        colors.secondary.withValues(alpha: 0.3),
                        colors.tertiary.withValues(alpha: 0.3),
                        colors.primary.withValues(alpha: 0.3),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildPhaseCard(String title, String duration, String description,
      IconData icon, Color color) {
    final theme = Theme.of(context);
    final colorScheme = theme.colorScheme;
    final isDark = theme.brightness == Brightness.dark;

    return Expanded(
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: isDark
              ? color.withValues(alpha: 0.2)
              : color.withValues(alpha: 0.1), // Higher opacity for dark mode
          borderRadius: BorderRadius.circular(12),
          border: Border.all(
            color: isDark
                ? color.withValues(alpha: 0.5)
                : color.withValues(alpha: 0.3), // Stronger border in dark mode
            width: isDark ? 1.5 : 1,
          ),
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Container(
              width: 40,
              height: 40,
              decoration: BoxDecoration(
                color: isDark
                    ? color.withValues(alpha: 0.3)
                    : color.withValues(alpha: 0.2),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Icon(icon,
                  color: isDark ? color.withValues(alpha: 0.9) : color,
                  size: 24),
            ),
            const SizedBox(height: 12),
            Text(
              title,
              textAlign: TextAlign.center,
              style: TextStyle(
                fontWeight: FontWeight.w800,
                color: isDark ? color.withValues(alpha: 0.95) : color,
                fontSize: 14,
              ),
            ),
            const SizedBox(height: 4),
            Text(
              duration,
              textAlign: TextAlign.center,
              style: TextStyle(
                fontSize: 12,
                color: isDark
                    ? color.withValues(alpha: 0.9)
                    : color.withValues(alpha: 0.8),
              ),
            ),
            const SizedBox(height: 8),
            Text(
              description,
              textAlign: TextAlign.center,
              style: TextStyle(
                fontSize: 11,
                color: isDark
                    ? colorScheme.onSurface.withValues(
                        alpha: 0.95) // Even higher contrast for dark mode
                    : colorScheme.onSurface.withValues(alpha: 0.7),
                fontWeight: isDark
                    ? FontWeight.w500
                    : FontWeight.normal, // Slightly bolder in dark mode
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _showEnrollmentModal(Learnership learnership) async {
    // Check if user is authenticated
    final isAuthenticated = await AuthService.isAuthenticated();
    
    // Show the correct multi-step learnership enrollment modal
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (BuildContext context) {
        return MultiStepLearnershipEnrollmentModal(
          learnership: learnership,
          onEnrollmentComplete: () {
            Navigator.of(context).pop();
            _dataProvider.refresh();
            ScaffoldMessenger.of(context).showSnackBar(
              const SnackBar(
                content: Text('Enrollment submitted successfully!'),
                backgroundColor: Colors.green,
              ),
            );
          },
          allowPrefill: isAuthenticated, // Only pre-fill if logged in
        );
      },
    );
  }
}

// ──────────────────────────────────────────────
//  Learnership Card - Identical structure for all backend-loaded items
// ──────────────────────────────────────────────

class _LearnershipCard extends StatefulWidget {
  final Learnership learnership;
  final VoidCallback onTitleTap; // Title click → AI prompt
  final VoidCallback onCardTap; // Card body click → descriptive modal
  final VoidCallback onEnroll; // Button click → enrollment

  const _LearnershipCard({
    required this.learnership,
    required this.onTitleTap,
    required this.onCardTap,
    required this.onEnroll,
  });

  @override
  State<_LearnershipCard> createState() => _LearnershipCardState();
}

class _LearnershipCardState extends State<_LearnershipCard> {
  bool _isHovered = false;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final learnership = widget.learnership;

    final courseIcon = CourseIcons.getIconForCourse(learnership.specialization);
    final cardColor = CourseIcons.getColorForSpecialization(
        learnership.specialization, colors);

    return AnimatedScale(
      scale: _isHovered ? 1.02 : 1.0,
      duration: const Duration(milliseconds: 200),
      child: Draggable<Learnership>(
        data: learnership,
        feedback: Material(
          color: Colors.transparent,
          child: Container(
            width: 380,
            child: Opacity(
              opacity: 0.8,
              child: widget,
            ),
          ),
        ),
        childWhenDragging: Opacity(
          opacity: 0.3,
          child: MouseRegion(
            onEnter: (_) {
              if (mounted) {
                WidgetsBinding.instance.addPostFrameCallback(
                    (_) => setState(() => _isHovered = true));
              }
            },
            onExit: (_) {
              if (mounted) {
                WidgetsBinding.instance.addPostFrameCallback(
                    (_) => setState(() => _isHovered = false));
              }
            },
            child:
                _buildCard(theme, colors, learnership, courseIcon, cardColor),
          ),
        ),
        child: MouseRegion(
          onEnter: (_) {
            if (mounted) {
              WidgetsBinding.instance.addPostFrameCallback(
                  (_) => setState(() => _isHovered = true));
            }
          },
          onExit: (_) {
            if (mounted) {
              WidgetsBinding.instance.addPostFrameCallback(
                  (_) => setState(() => _isHovered = false));
            }
          },
          child: _buildCard(theme, colors, learnership, courseIcon, cardColor),
        ),
      ),
    );
  }

  Widget _buildCard(ThemeData theme, ColorScheme colors,
      Learnership learnership, IconData courseIcon, Color cardColor) {
    return Card(
      elevation: _isHovered ? 6 : 1,
      shadowColor: cardColor.withValues(alpha: 0.2),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
        side: BorderSide(
            color:
                _isHovered ? cardColor : colors.outline.withValues(alpha: 0.2),
            width: _isHovered ? 2 : 1.5),
      ),
      child: InkWell(
        onTap: widget.onCardTap, // Card body → descriptive modal
        borderRadius: BorderRadius.circular(12),
        child: Container(
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(12),
            gradient: LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: [colors.surface, cardColor.withValues(alpha: 0.02)],
            ),
          ),
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.all(8),
                      decoration: BoxDecoration(
                          color: cardColor.withValues(alpha: 0.12),
                          borderRadius: BorderRadius.circular(8)),
                      child: Icon(courseIcon, color: cardColor, size: 20),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: GestureDetector(
                        onTap: widget.onTitleTap, // Title click → AI prompt
                        child: Text(
                          learnership.displayName,
                          style: theme.textTheme.titleSmall?.copyWith(
                            fontWeight: FontWeight.w700,
                            color: colors.onSurface,
                            fontSize: 13,
                            height: 1.2,
                          ),
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 10),
                Wrap(
                  spacing: 4,
                  runSpacing: 4,
                  children: [
                    _buildBadge(Icons.verified, learnership.nqfLevel ?? 'NQF 6',
                        colors.primary, colors),
                    _buildBadge(
                        CourseIcons.getDeliveryModeIcon(
                            learnership.deliveryMode),
                        learnership.deliveryModeDisplay,
                        colors.tertiary,
                        colors),
                    _buildBadge(Icons.timer, learnership.formattedDuration,
                        colors.secondary, colors),
                    if (learnership.isFeatured)
                      _buildBadge(
                          Icons.star, 'Featured', colors.secondary, colors,
                          gradient: true),
                  ],
                ),
                const SizedBox(height: 10),
                if (learnership.accreditationBody != null &&
                    learnership.accreditationBody!.isNotEmpty)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: Row(
                      children: [
                        Icon(Icons.gavel_rounded,
                            size: 12,
                            color: colors.onSurface.withValues(alpha: 0.5)),
                        const SizedBox(width: 4),
                        Text(
                          'Accredited by: ${learnership.accreditationBody}',
                          style: theme.textTheme.labelSmall?.copyWith(
                            color: colors.onSurface.withValues(alpha: 0.6),
                            fontSize: 10,
                          ),
                        ),
                      ],
                    ),
                  ),
                const SizedBox(height: 10),
                Flexible(
                  child: Text(
                    learnership.description ??
                        learnership.focus ??
                        'Work-integrated learning program',
                    style: theme.textTheme.bodySmall?.copyWith(
                        color: colors.onSurface, height: 1.4, fontSize: 11),
                    maxLines: 3,
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
                const SizedBox(height: 10),
                if (learnership.modules != null &&
                    learnership.modules!.isNotEmpty)
                  Flexible(
                    child: Wrap(
                      spacing: 4,
                      runSpacing: 4,
                      children: learnership.modules!
                          .take(3)
                          .map((module) => Container(
                                padding: const EdgeInsets.symmetric(
                                    horizontal: 6, vertical: 3),
                                decoration: BoxDecoration(
                                    color: cardColor.withValues(alpha: 0.08),
                                    borderRadius: BorderRadius.circular(4)),
                                child: Text(module,
                                    style: TextStyle(
                                        fontSize: 9,
                                        color: colors.onSurface,
                                        fontWeight: FontWeight.w500)),
                              ))
                          .toList(),
                    ),
                  )
                else if (learnership.skills != null &&
                    learnership.skills!.isNotEmpty)
                  Flexible(
                    child: Wrap(
                      spacing: 4,
                      runSpacing: 4,
                      children: learnership.skills!
                          .take(3)
                          .map((skill) => Container(
                                padding: const EdgeInsets.symmetric(
                                    horizontal: 6, vertical: 3),
                                decoration: BoxDecoration(
                                    color: cardColor.withValues(alpha: 0.08),
                                    borderRadius: BorderRadius.circular(4)),
                                child: Text(skill,
                                    style: TextStyle(
                                        fontSize: 9,
                                        color: colors.onSurface,
                                        fontWeight: FontWeight.w500)),
                              ))
                          .toList(),
                    ),
                  ),
                const Spacer(),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.symmetric(
                          horizontal: 8, vertical: 4),
                      decoration: BoxDecoration(
                        color: learnership.isEnrollmentOpen
                            ? colors.primary.withValues(alpha: 0.12)
                            : colors.error.withValues(alpha: 0.12),
                        borderRadius: BorderRadius.circular(4),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(
                            learnership.isEnrollmentOpen
                                ? Icons.check_circle
                                : Icons.cancel,
                            size: 10,
                            color: learnership.isEnrollmentOpen
                                ? colors.primary
                                : colors.error,
                          ),
                          const SizedBox(width: 3),
                          Text(
                            learnership.statusDisplay,
                            style: TextStyle(
                              color: learnership.isEnrollmentOpen
                                  ? colors.primary
                                  : colors.error,
                              fontWeight: FontWeight.w600,
                              fontSize: 9,
                            ),
                          ),
                        ],
                      ),
                    ),
                    const Spacer(),
                    ElevatedButton(
                      onPressed:
                          learnership.isEnrollmentOpen ? widget.onEnroll : null,
                      style: ElevatedButton.styleFrom(
                        backgroundColor: cardColor,
                        foregroundColor: Colors.white,
                        disabledBackgroundColor:
                            colors.onSurface.withValues(alpha: 0.08),
                        padding: const EdgeInsets.symmetric(
                            horizontal: 14, vertical: 8),
                        elevation: 0,
                        shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(6)),
                        minimumSize: Size.zero,
                        tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                      ),
                      child: const Text('ENROLL NOW',
                          style: TextStyle(
                              fontSize: 11, fontWeight: FontWeight.w600)),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildBadge(
      IconData icon, String label, Color color, ColorScheme colors,
      {bool gradient = false}) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: gradient ? null : color.withValues(alpha: 0.15),
        gradient: gradient
            ? LinearGradient(colors: [colors.secondary, colors.tertiary])
            : null,
        borderRadius: BorderRadius.circular(6),
        border: Border.all(
            color:
                gradient ? Colors.transparent : color.withValues(alpha: 0.3)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 12, color: gradient ? colors.onSecondary : color),
          const SizedBox(width: 4),
          Text(label,
              style: TextStyle(
                  color: gradient ? colors.onSecondary : color,
                  fontSize: 10,
                  fontWeight: FontWeight.w600)),
        ],
      ),
    );
  }
}
