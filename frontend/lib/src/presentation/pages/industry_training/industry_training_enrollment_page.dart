// lib/src/presentation/pages/industry_training/industry_training_enrollment_page.dart

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../../data/models/course.dart';
import '../../../core/api/api_client.dart';
import '../../widgets/headers/enrollment_page_header.dart';
import '../../../core/services/concierge_service.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/services/currency_service.dart';
import '../../../core/services/auth_service.dart';
import '../../widgets/aicerts/aicerts_image_widget.dart';
import '../../widgets/modals/aicerts/multi_step_aicerts_industry_training_modal.dart';

class IndustryTrainingEnrollmentPage extends StatefulWidget {
  final bool embedMode;
  const IndustryTrainingEnrollmentPage({super.key, this.embedMode = false});

  @override
  State<IndustryTrainingEnrollmentPage> createState() =>
      _IndustryTrainingEnrollmentPageState();
}

class _IndustryTrainingEnrollmentPageState
    extends State<IndustryTrainingEnrollmentPage> {
  List<Course> _courses = [];
  bool _isLoading = true;
  String? _error;

  String _selectedIndustry = 'all';
  String _selectedRole = 'all';

  final TextEditingController _searchController = TextEditingController();
  final FocusNode _searchFocusNode = FocusNode();

  List<Map<String, String>> _industries = [];
  List<Map<String, String>> _roles = [];
  bool _metadataLoaded = false;
  String? _metadataError;

  @override
  void initState() {
    super.initState();
    _loadMetadata();
    _loadCourses();
  }

  @override
  void dispose() {
    _searchController.dispose();
    _searchFocusNode.dispose();
    super.dispose();
  }

  Future<void> _loadMetadata() async {
    setState(() {
      _metadataLoaded = false;
      _metadataError = null;
    });

    try {
      // Fetch industries
      final industriesRes = await ApiClient.get(
        '/api/v1/industry-training/industries/',
      );

      final industriesData = industriesRes.data is Map<String, dynamic>
          ? (industriesRes.data['results'] as List<dynamic>? ?? [])
          : (industriesRes.data as List<dynamic>? ?? []);

      // Fetch roles
      final rolesRes = await ApiClient.get(
        '/api/v1/industry-training/roles/',
      );

      final rolesData = rolesRes.data is Map<String, dynamic>
          ? (rolesRes.data['results'] as List<dynamic>? ?? [])
          : (rolesRes.data as List<dynamic>? ?? []);

      setState(() {
        _industries = [
          {'value': 'all', 'label': 'All Industries'},
          ...industriesData.map((item) {
            final m = item as Map<String, dynamic>;
            return {
              'value': m['slug']?.toString() ?? m['id']?.toString() ?? '',
              'label': m['name']?.toString() ?? '',
            };
          }),
        ];
        _roles = [
          {'value': 'all', 'label': 'All Roles'},
          ...rolesData.map((item) {
            final m = item as Map<String, dynamic>;
            return {
              'value': m['slug']?.toString() ?? m['id']?.toString() ?? '',
              'label': m['name']?.toString() ?? '',
            };
          }),
        ];
        _metadataLoaded = true;
      });
    } catch (e) {
      setState(() {
        _metadataError = e.toString();
        _metadataLoaded = true;
        _industries = [
          {'value': 'all', 'label': 'All Industries'}
        ];
        _roles = [
          {'value': 'all', 'label': 'All Roles'}
        ];
      });
    }
  }

  Future<void> _loadCourses() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final params = <String, dynamic>{};
      if (_selectedIndustry != 'all') params['industry'] = _selectedIndustry;
      if (_selectedRole != 'all') params['role'] = _selectedRole;
      if (_searchController.text.isNotEmpty) {
        params['search'] = _searchController.text;
      }

      final response = await ApiClient.get(
        '/api/v1/industry-training/courses/',
        queryParameters: params,
      );

      final data = response.data is Map<String, dynamic>
          ? (response.data['results'] as List<dynamic>? ?? [])
          : (response.data as List<dynamic>? ?? []);

      setState(() {
        _courses = data
            .map((item) =>
                Course.fromJson(item as Map<String, dynamic>))
            .toList();
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  List<Course> get _filteredCourses {
    var courses = List<Course>.from(_courses);
    final query = _searchController.text.toLowerCase();
    if (query.isNotEmpty) {
      courses = courses
          .where((c) =>
              (c.title.toLowerCase().contains(query)) ||
              (c.description?.toLowerCase().contains(query) ?? false))
          .toList();
    }
    return courses;
  }

  void _showEnrollmentModal(Course course) async {
    // Check if user is authenticated
    final isAuthenticated = await AuthService.isAuthenticated();
    
    // Show the industry-specific AICERTS enrollment modal
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (BuildContext context) {
        return MultiStepAICERTSIndustryTrainingModal(
          courses: [course],
          industry: _selectedIndustry,
          role: _selectedRole,
          onEnrollmentComplete: () {
            Navigator.of(context).pop();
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
              title: 'Industry Training',
              subtitle: 'Role-based & industry-specific courses',
              onBack: () => context.pop(),
            ),
          // Filters
          Padding(
            padding:
                const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            child: Column(
              children: [
                Row(
                  children: [
                    Expanded(
                      child: TextField(
                        controller: _searchController,
                        focusNode: _searchFocusNode,
                        decoration: InputDecoration(
                          hintText: 'Search courses...',
                          prefixIcon: const Icon(Icons.search),
                          border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(8),
                          ),
                          contentPadding: const EdgeInsets.symmetric(
                              horizontal: 12, vertical: 8),
                          isDense: true,
                        ),
                        onChanged: (_) => _loadCourses(),
                      ),
                    ),
                    if (_metadataLoaded) ...[
                      const SizedBox(width: 8),
                      DropdownButton<String>(
                        value: _selectedIndustry,
                        items: _industries
                            .map((i) => DropdownMenuItem<String>(
                                  value: i['value'],
                                  child: Text(i['label']!),
                                ))
                            .toList(),
                        onChanged: (v) {
                          if (v != null) {
                            setState(() => _selectedIndustry = v);
                            _loadCourses();
                          }
                        },
                      ),
                      const SizedBox(width: 8),
                      DropdownButton<String>(
                        value: _selectedRole,
                        items: _roles
                            .map((r) => DropdownMenuItem<String>(
                                  value: r['value'],
                                  child: Text(r['label']!),
                                ))
                            .toList(),
                        onChanged: (v) {
                          if (v != null) {
                            setState(() => _selectedRole = v);
                            _loadCourses();
                          }
                        },
                      ),
                    ],
                  ],
                ),
              ],
            ),
          ),
          // Content
          Expanded(
            child: _isLoading
                ? const Center(child: CircularProgressIndicator())
                : _error != null
                    ? Center(
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            Text('Error: $_error'),
                            const SizedBox(height: 16),
                            ElevatedButton(
                              onPressed: _loadCourses,
                              child: const Text('Retry'),
                            ),
                          ],
                        ),
                      )
                    : _filteredCourses.isEmpty
                        ? Center(
                            child: Text(
                              'No courses found.',
                              style: theme.textTheme.bodyLarge,
                            ),
                          )
                        : GridView.builder(
                            padding: const EdgeInsets.all(16),
                            gridDelegate:
                                const SliverGridDelegateWithMaxCrossAxisExtent(
                              maxCrossAxisExtent: 360,
                              mainAxisExtent: 380,
                              crossAxisSpacing: 12,
                              mainAxisSpacing: 12,
                            ),
                            itemCount: _filteredCourses.length,
                            itemBuilder: (ctx, i) {
                              final course = _filteredCourses[i];
                              return _CourseCard(
                                course: course,
                                onEnroll: () => _showEnrollmentModal(course),
                                onAskAI: () => ConciergeService.setPrompt(
                                    'Tell me about ${course.title} industry training course.'),
                              );
                            },
                          ),
          ),
        ],
      ),
    );
  }
}

// ──────────────────────────────────────────────
//  Course Card for Industry Training
// ──────────────────────────────────────────────

class _CourseCard extends StatelessWidget {
  final Course course;
  final VoidCallback onEnroll;
  final VoidCallback onAskAI;

  const _CourseCard({
    required this.course,
    required this.onEnroll,
    required this.onAskAI,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Card(
      elevation: 2,
      clipBehavior: Clip.antiAlias,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: InkWell(
        onTap: onAskAI,
        borderRadius: BorderRadius.circular(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Course image
            AICERTSImageWidget(
              imageUrl: course.featureImageUrl,
              imageType: AICERTSImageType.course,
              height: 150,
              width: double.infinity,
              fit: BoxFit.contain,
            ),
            Padding(
          padding: const EdgeInsets.all(14),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                course.title,
                style: theme.textTheme.titleSmall?.copyWith(
                    fontWeight: FontWeight.w700),
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),
              const SizedBox(height: 8),
              if (course.description != null)
                Flexible(
                  child: Text(
                    course.description!,
                    style: theme.textTheme.bodySmall,
                    maxLines: 3,
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
              const Spacer(),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  if (course.price != null)
                    Text(
                      CurrencyService.instance.formatUSDAmount(course.price!),
                      style: theme.textTheme.titleSmall?.copyWith(
                        fontWeight: FontWeight.bold,
                        color: AppTheme.successGreen,
                      ),
                    ),
                  ElevatedButton(
                    onPressed: onEnroll,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: colors.primary,
                      foregroundColor: colors.onPrimary,
                      padding: const EdgeInsets.symmetric(
                          horizontal: 14, vertical: 8),
                      minimumSize: Size.zero,
                      tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                      shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(6)),
                    ),
                    child: const Text('Enroll',
                        style: TextStyle(
                            fontSize: 12, fontWeight: FontWeight.w600)),
                  ),
                ],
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