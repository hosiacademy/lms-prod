// lib/src/presentation/pages/cybersecurity_learnerships/cybersecurity_learnerships_page.dart
// Cybersecurity Learnerships Page - Identical structure to AI & Blockchain Learnerships
// but filtered to show only Cybersecurity specializations

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../learnerships/components/learnership_filters.dart';
import '../learnerships/components/learnership_marquee.dart';
import '../learnerships/providers/learnership_data_provider.dart';
import '../../../data/models/learnership.dart';
import '../../../core/utils/course_icons.dart';
import '../../widgets/headers/enrollment_page_header.dart';
import '../../widgets/ai/native_ai_assistant.dart';
import '../../widgets/panels/bulk_enrollment_panel.dart';
import '../../widgets/common/slide_in_panel.dart';
import '../../widgets/modals/multi_step_learnership_enrollment_modal.dart';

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

  const PathwayDetailModal({
    super.key,
    required this.pathwayTitle,
    required this.pathwayColor,
    required this.description,
    this.focusArea,
    required this.prerequisites,
    required this.certifications,
    required this.projects,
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
                      child: Icon(Icons.security, color: pathwayColor, size: 36),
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
                            'Cybersecurity Career Pathway',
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

class CybersecurityLearnershipsPage extends StatefulWidget {
  final String? initialSpecialization;
  final bool embedMode;
  const CybersecurityLearnershipsPage(
      {super.key, this.initialSpecialization, this.embedMode = false});

  @override
  State<CybersecurityLearnershipsPage> createState() =>
      _CybersecurityLearnershipsPageState();
}

class _CybersecurityLearnershipsPageState
    extends State<CybersecurityLearnershipsPage> {
  late LearnershipDataProvider _dataProvider;
  final TextEditingController _searchController = TextEditingController();
  final FocusNode _searchFocusNode = FocusNode();
  final GlobalKey<NativeAIAssistantState> _aiAssistantKey =
      GlobalKey<NativeAIAssistantState>();
  bool _showPathwaysDiagram = false;

  @override
  void initState() {
    super.initState();
    // Filter by Cybersecurity category
    _dataProvider = LearnershipDataProvider(
        initialSpecialization: widget.initialSpecialization ?? 'security',
        categoryFilter: 'Cybersecurity');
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
            title: 'Cybersecurity Learnerships',
            subtitle: 'Information Security Career Pathways',
            showBackButton: false,
            searchController: _searchController,
            onBack: () => context.go('/onboarding'),
          ),
        if (widget.embedMode)
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 20, 20, 0),
            child: TextField(
              controller: _searchController,
              focusNode: _searchFocusNode,
              decoration: InputDecoration(
                hintText: 'Search cybersecurity learnerships...',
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
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Cybersecurity Career Pathways',
                    style: theme.textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w700, color: colors.onSurface),
                  ),
                  Text(
                    'Structured 6-9 month security programmes',
                    style: theme.textTheme.bodySmall
                        ?.copyWith(color: colors.onSurface),
                  ),
                ],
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
                      Text('No cybersecurity learnerships found',
                          style: theme.textTheme.titleMedium
                              ?.copyWith(color: colors.onSurface)),
                    ],
                  ),
                );
              }

              return GridView.builder(
                padding: const EdgeInsets.all(16),
                gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(
                  maxCrossAxisExtent: 380,
                  childAspectRatio: 0.92,
                  crossAxisSpacing: 16,
                  mainAxisSpacing: 16,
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
                    onEnroll: () => _handleEnroll(learnership),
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
      ),
    );
  }

  Map<String, dynamic> _getPathwayData(String pathway) {
    return {
      'description':
          'A comprehensive 6-9 month cybersecurity programme designed to build expertise in $pathway through hands-on security projects and industry certifications.',
      'certifications': [
        'AICerts Cybersecurity Foundation',
        'CompTIA Security+',
        'CEH (Certified Ethical Hacker)',
        'Industry Partner Certification',
      ],
      'projects': [
        'Penetration Testing Lab',
        'Security Operations Center Simulation',
        'Vulnerability Assessment Project',
        'Professional Security Portfolio',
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
              borderRadius: BorderRadius.circular(12),
            ),
            child: Column(
              children: [
                _PhaseNode(
                  phase: 'Phase 1',
                  title: 'Foundation',
                  description: 'Security Fundamentals & Networking',
                  icon: Icons.security,
                  colors: colors,
                  theme: theme,
                ),
                const SizedBox(height: 16),
                _ArrowDown(colors),
                const SizedBox(height: 16),
                _PhaseNode(
                  phase: 'Phase 2',
                  title: 'Vendor Certifications',
                  description: 'CompTIA Security+, CEH, Cloud Security',
                  icon: Icons.verified,
                  colors: colors,
                  theme: theme,
                ),
                const SizedBox(height: 16),
                _ArrowDown(colors),
                const SizedBox(height: 16),
                _PhaseNode(
                  phase: 'Phase 3',
                  title: 'Practical Application',
                  description: 'Penetration Testing, SOC Operations',
                  icon: Icons.computer,
                  colors: colors,
                  theme: theme,
                ),
                const SizedBox(height: 16),
                _ArrowDown(colors),
                const SizedBox(height: 16),
                _PhaseNode(
                  phase: 'Phase 4',
                  title: 'Professional Readiness',
                  description: 'Capstone Security Project & Portfolio',
                  icon: Icons.work,
                  colors: colors,
                  theme: theme,
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _PhaseNode({
    required String phase,
    required String title,
    required String description,
    required IconData icon,
    required ColorScheme colors,
    required ThemeData theme,
  }) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: colors.primaryContainer.withValues(alpha: 0.2),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: colors.primary.withValues(alpha: 0.3)),
      ),
      child: Row(
        children: [
          Container(
            width: 56,
            height: 56,
            decoration: BoxDecoration(
              color: colors.primary.withValues(alpha: 0.15),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Icon(icon, color: colors.primary, size: 32),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  phase,
                  style: theme.textTheme.labelSmall?.copyWith(
                    color: colors.primary,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                Text(
                  title,
                  style: theme.textTheme.titleSmall?.copyWith(
                    color: colors.onSurface,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                Text(
                  description,
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: colors.onSurface.withValues(alpha: 0.7),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _ArrowDown(ColorScheme colors) {
    return Icon(Icons.arrow_downward,
        color: colors.primary.withValues(alpha: 0.5), size: 20);
  }

  void _handleEnroll(Learnership learnership) {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (context) => SlideInPanel(
        title: 'Enroll - ${learnership.title}',
        child: MultiStepLearnershipEnrollmentModal(
          learnership: learnership,
          onEnrollmentComplete: () {
            Navigator.of(context).pop();
            ScaffoldMessenger.of(context).showSnackBar(
              SnackBar(
                content: Text(
                    'Enrollment submitted for ${learnership.title}! We\'ll review your application and contact you soon.'),
                backgroundColor: Theme.of(context).colorScheme.primary,
              ),
            );
          },
        ),
      ),
    );
  }
}

// ──────────────────────────────────────────────
//  Learnership Card Widget
// ──────────────────────────────────────────────

class _LearnershipCard extends StatelessWidget {
  final Learnership learnership;
  final VoidCallback onTitleTap;
  final VoidCallback onCardTap;
  final VoidCallback onEnroll;

  const _LearnershipCard({
    required this.learnership,
    required this.onTitleTap,
    required this.onCardTap,
    required this.onEnroll,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final specColor =
        CourseIcons.getColorForSpecialization(learnership.specialization, colors);

    return Card(
      elevation: 0,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
        side: BorderSide(color: specColor.withValues(alpha: 0.3), width: 1.5),
      ),
      child: InkWell(
        onTap: onCardTap,
        borderRadius: BorderRadius.circular(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header with badge
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: specColor.withValues(alpha: 0.08),
                borderRadius:
                    const BorderRadius.vertical(top: Radius.circular(16)),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 8, vertical: 4),
                        decoration: BoxDecoration(
                          color: specColor.withValues(alpha: 0.15),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: Icon(Icons.security,
                            color: specColor, size: 16),
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: GestureDetector(
                          onTap: onTitleTap,
                          child: Text(
                            learnership.displayName,
                            style: theme.textTheme.titleSmall?.copyWith(
                              fontWeight: FontWeight.w700,
                              color: colors.onSurface,
                            ),
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),

            // Body
            Expanded(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    // Location & Duration
                    Row(
                      children: [
                        Icon(Icons.location_on_outlined,
                            size: 16, color: colors.onSurface),
                        const SizedBox(width: 4),
                        Expanded(
                          child: Text(
                            learnership.displayLocation,
                            style: theme.textTheme.bodySmall?.copyWith(
                              color: colors.onSurface.withValues(alpha: 0.7),
                            ),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Row(
                      children: [
                        Icon(Icons.schedule,
                            size: 16, color: colors.onSurface),
                        const SizedBox(width: 4),
                        Text(
                          learnership.formattedDuration,
                          style: theme.textTheme.bodySmall?.copyWith(
                            color: colors.onSurface.withValues(alpha: 0.7),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),

                    // Stipend
                    Container(
                      padding: const EdgeInsets.symmetric(
                          horizontal: 12, vertical: 8),
                      decoration: BoxDecoration(
                        color: colors.primary.withValues(alpha: 0.1),
                        borderRadius: BorderRadius.circular(8),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(Icons.payments,
                              size: 16, color: colors.primary),
                          const SizedBox(width: 6),
                          Text(
                            learnership.formattedStipend,
                            style: theme.textTheme.bodySmall?.copyWith(
                              color: colors.primary,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 16),

                    // Description
                    Expanded(
                      child: Text(
                        learnership.description ?? '',
                        style: theme.textTheme.bodySmall?.copyWith(
                          color: colors.onSurface.withValues(alpha: 0.7),
                          height: 1.4,
                        ),
                        maxLines: 4,
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                  ],
                ),
              ),
            ),

            // Footer
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: colors.surfaceContainerHighest.withValues(alpha: 0.3),
                borderRadius:
                    const BorderRadius.vertical(bottom: Radius.circular(16)),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Stipend Included',
                        style: theme.textTheme.bodySmall?.copyWith(
                          color: colors.onSurface,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                      Text(
                        learnership.isFunded ?? false ? 'Fully Funded' : 'Self-funded',
                        style: theme.textTheme.bodySmall?.copyWith(
                          color: colors.onSurface.withValues(alpha: 0.6),
                        ),
                      ),
                    ],
                  ),
                  ElevatedButton(
                    onPressed: onEnroll,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: specColor,
                      foregroundColor: colors.onPrimary,
                      padding: const EdgeInsets.symmetric(
                          horizontal: 20, vertical: 12),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(12),
                      ),
                    ),
                    child: Text(
                      learnership.isEnrollmentOpen ? 'Apply Now' : 'Closed',
                      style: const TextStyle(
                        fontWeight: FontWeight.w700,
                        fontSize: 13,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
