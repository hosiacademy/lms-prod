// lib/src/presentation/pages/learnerships/learnership_enrollment_page.dart

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import 'components/learnership_filters.dart';
import 'components/learnership_marquee.dart';
import 'providers/learnership_data_provider.dart';
import '../../../data/models/learnership.dart';
import '../../../data/models/course.dart';
import '../../../core/utils/course_icons.dart';
import '../../widgets/headers/enrollment_page_header.dart';
import '../../../core/services/concierge_service.dart';
import '../../widgets/panels/bulk_enrollment_panel.dart';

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
                      child: Icon(Icons.school, color: pathwayColor, size: 36),
                    ),
                    const SizedBox(width: 20),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            pathwayTitle,
                            style: theme.textTheme.headlineSmall?.copyWith(
                              fontWeight: FontWeight.w700,
                              color: pathwayColor,
                            ),
                          ),
                          if (focusArea != null) ...[
                            const SizedBox(height: 4),
                            Text(
                              focusArea!,
                              style: theme.textTheme.bodySmall?.copyWith(
                                color: colors.onSurface.withValues(alpha: 0.6),
                              ),
                            ),
                          ],
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              // Body
              Flexible(
                child: SingleChildScrollView(
                  padding: const EdgeInsets.all(24),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(description, style: theme.textTheme.bodyMedium),
                      if (prerequisites.isNotEmpty) ...[
                        const SizedBox(height: 16),
                        Text('Prerequisites',
                            style: theme.textTheme.titleSmall?.copyWith(
                                fontWeight: FontWeight.bold)),
                        const SizedBox(height: 8),
                        ...prerequisites.map((p) => Padding(
                              padding: const EdgeInsets.only(bottom: 4),
                              child: Row(children: [
                                const Icon(Icons.check_circle_outline, size: 14),
                                const SizedBox(width: 8),
                                Expanded(child: Text(p, style: theme.textTheme.bodySmall)),
                              ]),
                            )),
                      ],
                      if (certifications.isNotEmpty) ...[
                        const SizedBox(height: 16),
                        Text('Certifications',
                            style: theme.textTheme.titleSmall?.copyWith(
                                fontWeight: FontWeight.bold)),
                        const SizedBox(height: 8),
                        ...certifications.map((c) => Padding(
                              padding: const EdgeInsets.only(bottom: 4),
                              child: Row(children: [
                                Icon(Icons.verified, size: 14, color: pathwayColor),
                                const SizedBox(width: 8),
                                Expanded(child: Text(c, style: theme.textTheme.bodySmall)),
                              ]),
                            )),
                      ],
                    ],
                  ),
                ),
              ),
              // Footer
              Padding(
                padding: const EdgeInsets.all(16),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.end,
                  children: [
                    TextButton(
                      onPressed: () => Navigator.pop(context),
                      child: const Text('Close'),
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
//  Learnership Enrollment Page
// ──────────────────────────────────────────────

class LearnershipEnrollmentPage extends StatefulWidget {
  final bool embedMode;
  const LearnershipEnrollmentPage({super.key, this.embedMode = false});

  @override
  State<LearnershipEnrollmentPage> createState() =>
      _LearnershipEnrollmentPageState();
}

class _LearnershipEnrollmentPageState
    extends State<LearnershipEnrollmentPage> {
  final LearnershipDataProvider _dataProvider = LearnershipDataProvider();
  LearnershipState _state = LearnershipState(
    learnerships: [],
    upcoming: [],
    enrollmentOpen: [],
    selectedSpecialization: 'all',
    countries: [],
    cities: [],
    searchQuery: '',
    isLoading: true,
    error: null,
  );


  @override
  void initState() {
    super.initState();
    _dataProvider.stateNotifier.addListener(_onStateChanged);
    _dataProvider.loadLearnerships();
  }

  @override
  void dispose() {
    _dataProvider.stateNotifier.removeListener(_onStateChanged);
    _dataProvider.dispose();
    super.dispose();
  }

  void _onStateChanged() {
    setState(() {
      _state = _dataProvider.state;
    });
  }

  void _showPathwayDetail(Learnership learnership) {
    showDialog(
      context: context,
      builder: (ctx) => PathwayDetailModal(
        pathwayTitle: learnership.specialization,
        pathwayColor: Theme.of(context).colorScheme.primary,
        description: learnership.description ?? 'No description available.',
        focusArea: learnership.focus,
        prerequisites: learnership.prerequisites ?? [],
        certifications: learnership.certificate != null
            ? [learnership.certificate!]
            : [],
        projects: [],
      ),
    );
  }

  void _showAiPromptForLearnership(Learnership learnership) {
    ConciergeService.setPrompt(
        'Tell me about the ${learnership.specialization} learnership program.');
  }

  void _showBulkEnrollPanel(Learnership learnership) {
    showDialog(
      context: context,
      builder: (ctx) => BulkEnrollmentPanel(
        courses: [
          Course(
            id: learnership.id.toString(),
            title: learnership.specialization,
            description: learnership.description,
            price: learnership.price,
            courseType: 'learnership',
            active: learnership.active,
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Scaffold(
        backgroundColor: colors.surface,
        body: Column(
          children: [
            if (!widget.embedMode)
              EnrollmentPageHeader(
                title: 'Learnerships',
                subtitle: 'Work-integrated learning programmes',
                onBack: () => context.pop(),
              ),
            if (_state.isLoading)
              const Expanded(
                  child: Center(child: CircularProgressIndicator()))
            else if (_state.error != null)
              Expanded(
                child: Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Text('Error: ${_state.error}'),
                      const SizedBox(height: 16),
                      ElevatedButton(
                        onPressed: () => _dataProvider.loadLearnerships(),
                        child: const Text('Retry'),
                      ),
                    ],
                  ),
                ),
              )
            else
              Expanded(
                child: Column(
                  children: [
                    if (_state.enrollmentOpen.isNotEmpty ||
                        _state.upcoming.isNotEmpty)
                      LearnershipMarquee(
                        enrollmentOpen: _state.enrollmentOpen,
                        upcoming: _state.upcoming,
                        onMarqueeItemTap: _showBulkEnrollPanel,
                      ),
                    Padding(
                      padding: const EdgeInsets.symmetric(
                          horizontal: 16, vertical: 8),
                      child: LearnershipFilters(
                        selectedSpecialization:
                            _state.selectedSpecialization,
                        selectedCountry: _state.selectedCountry,
                        selectedCity: _state.selectedCity,
                        countries: _state.countries,
                        cities: _state.cities,
                        onSpecializationChanged: (v) =>
                            _dataProvider.setSpecialization(v),
                        onCountryChanged: (v) =>
                            _dataProvider.setCountry(v),
                        onCityChanged: (v) =>
                            _dataProvider.setCity(v),
                      ),
                    ),
                    Expanded(
                      child: _state.learnerships.isEmpty
                          ? Center(
                              child: Text(
                                'No learnerships found.',
                                style: theme.textTheme.bodyLarge,
                              ),
                            )
                          : GridView.builder(
                              padding: const EdgeInsets.all(16),
                              gridDelegate:
                                  const SliverGridDelegateWithMaxCrossAxisExtent(
                                maxCrossAxisExtent: 400,
                                mainAxisExtent: 280,
                                crossAxisSpacing: 12,
                                mainAxisSpacing: 12,
                              ),
                              itemCount: _state.learnerships.length,
                              itemBuilder: (ctx, i) {
                                final l = _state.learnerships[i];
                                return _LearnershipCard(
                                  learnership: l,
                                  onCardTap: () =>
                                      _showPathwayDetail(l),
                                  onTitleTap: () =>
                                      _showAiPromptForLearnership(l),
                                  onEnroll: () =>
                                      _showBulkEnrollPanel(l),
                                );
                              },
                            ),
                    ),
                  ],
                ),
              ),
          ],
        ),
    );
  }
}

// ──────────────────────────────────────────────
//  Learnership Card Widget
// ──────────────────────────────────────────────

class _LearnershipCard extends StatefulWidget {
  final Learnership learnership;
  final VoidCallback onCardTap;
  final VoidCallback onTitleTap;
  final VoidCallback onEnroll;

  const _LearnershipCard({
    required this.learnership,
    required this.onCardTap,
    required this.onTitleTap,
    required this.onEnroll,
  });

  @override
  State<_LearnershipCard> createState() => _LearnershipCardState();
}class _LearnershipCardState extends State<_LearnershipCard> {
  bool _isHovered = false;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final learnership = widget.learnership;

    final courseIcon = CourseIcons.getIconForCourse(learnership.specialization);
    final cardColor = CourseIcons.getColorForSpecialization(
        learnership.specialization, colors);

    return Draggable<Learnership>(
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
          onEnter: (_) => setState(() => _isHovered = true),
          onExit: (_) => setState(() => _isHovered = false),
          child: _buildCard(theme, colors, learnership, courseIcon, cardColor),
        ),
      ),
      child: MouseRegion(
        onEnter: (_) => setState(() => _isHovered = true),
        onExit: (_) => setState(() => _isHovered = false),
        child: _buildCard(theme, colors, learnership, courseIcon, cardColor),
      ),
    );
  }

  Widget _buildCard(ThemeData theme, ColorScheme colors, Learnership learnership,
      IconData courseIcon, Color cardColor) {
    return Card(
      elevation: _isHovered ? 6 : 1,
      shadowColor: cardColor.withValues(alpha: 0.2),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
        side: BorderSide(
            color: _isHovered
                ? cardColor.withValues(alpha: 0.4)
                : colors.outline.withValues(alpha: 0.08),
            width: 1),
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
                          learnership.specialization,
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
                    _buildBadge(
                        Icons.verified,
                        learnership.nqfLevel ?? 'NQF 6',
                        colors.primary,
                        colors),
                    _buildBadge(
                        CourseIcons.getDeliveryModeIcon(
                            learnership.deliveryMode),
                        learnership.deliveryModeDisplay,
                        colors.tertiary,
                        colors),
                    if (learnership.isFeatured)
                      _buildBadge(
                          Icons.star, 'Featured', colors.secondary, colors,
                          gradient: true),
                  ],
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
