// lib/src/presentation/pages/dashboard/instructor_dashboard.dart
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../../core/services/auth_service.dart';
import '../../../core/api/api_client.dart';
import '../../../data/models/learnership.dart';
import '../../widgets/headers/dashboard_header.dart';
import '../../widgets/chat/instructor_chat_panel.dart';
import '../instructor/sessions_page.dart';
import '../instructor/recordings_page.dart';
import '../instructor/start_session_modal.dart';

/// Instructor Portal — 10-tab dashboard for teaching, BBB sessions, AICERTs, HR & earnings.
class InstructorDashboard extends StatefulWidget {
  const InstructorDashboard({super.key});

  @override
  State<InstructorDashboard> createState() => _InstructorDashboardState();
}

class _InstructorDashboardState extends State<InstructorDashboard> {
  String _userName = 'Instructor';
  String _userId = '';
  List<Map<String, dynamic>> _instructorStudents = [];
  int _unreadMessages = 0;
  List<Learnership> _teachingLearnerships = [];
  bool _isLoadingLearnerships = true;
  String? _learnershipsError;
  bool _isDisposed = false;

  static const Map<String, int> _tabIndex = {
    'dashboard': 0,
    'courses': 1,
    'students': 2,
    'assignments': 3,
    'grading': 4,
    'schedule': 5,
    'bbb': 6,
    'sessions': 7,
    'aicerts': 8,
    'earnings': 9,
  };

  @override
  void initState() {
    super.initState();
    _loadUserData();
    _loadInstructorLearnerships();
  }

  Future<void> _loadInstructorLearnerships() async {
    try {
      final response = await ApiClient.get('/api/v1/auth/dashboard/');
      if (response.statusCode == 200) {
        final data = response.data['dashboard'] ?? {};
        if (!_isDisposed && mounted) {
          setState(() {
            // Extract courses from aicerts designations
            final aicertsCourses = data['aicerts']?['designated_courses'] as List<dynamic>? ?? [];
            for (var item in aicertsCourses) {
              final id = int.tryParse(item['course__id']?.toString() ?? '0') ?? 0;
              _teachingLearnerships.add(Learnership(
                id: id,
                title: item['course__title'] ?? 'AICerts Course',
                slug: 'aicerts-course-$id',
                specialization: 'AICerts Designation',
                active: true,
              ));
            }
            // Extract students
            _instructorStudents = List<Map<String, dynamic>>.from(data['students'] ?? []);
            _isLoadingLearnerships = false;
          });
        }
      }
    } catch (e) {
      if (!_isDisposed && mounted) {
        setState(() {
          _learnershipsError = e.toString();
          _isLoadingLearnerships = false;
        });
      }
    }
  }

  @override
  void dispose() {
    _isDisposed = true;
    super.dispose();
  }

  Future<void> _loadUserData() async {
    final name = await AuthService.getUserName();
    final id = await AuthService.getUserId();
    if (!_isDisposed && mounted) {
      setState(() {
        _userName = name ?? 'Instructor';
        _userId = id ?? '';
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final screenWidth = MediaQuery.of(context).size.width;
    final isMobile = screenWidth < 768;
    final isTablet = screenWidth >= 768 && screenWidth < 1024;

    return DefaultTabController(
      length: 10,
      child: Scaffold(
        drawer: isMobile
            ? Drawer(
                child: Container(
                  color: colors.surface,
                  child: _buildLeftSidebar(theme, colors),
                ),
              )
            : null,
        appBar: isMobile
            ? AppBar(
                title: Text('Instructor',
                    style: TextStyle(color: colors.onPrimary)),
                backgroundColor: colors.primary,
                foregroundColor: colors.onPrimary,
                bottom: PreferredSize(
                  preferredSize: const Size.fromHeight(48),
                  child: _buildTabBar(theme, colors),
                ),
              )
            : null,
        body: Column(
          children: [
            // Header with welcome message (shown on tablet/desktop)
            if (!isMobile)
              DashboardHeader(
                userName: _userName,
                userDesignation: 'Instructor Portal',
                userImageUrl: null,
                isAdmin: false,
                notificationCount: _unreadMessages,
                showMenuButton: false,
                showCart: false,
                showWishlist: false,
                onNotificationsTap: () {
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(
                        content: Text(
                            '$_unreadMessages unread messages from students')),
                  );
                },
                onProfileTap: () {
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('Profile page coming soon')),
                  );
                },
                onLogout: () async {
                  await AuthService.logout();
                  if (context.mounted) {
                    context.go('/onboarding');
                  }
                },
              ),

            // TabBar on tablet/desktop (below header)
            if (!isMobile)
              Container(
                color: colors.surface,
                child: _buildTabBar(theme, colors),
              ),

            Expanded(
              child: isMobile
                  ? TabBarView(
                      children: [
                        _buildMainContent(theme, colors),
                        _buildMyCourses(theme, colors),
                        _buildPlaceholder(theme, colors, 'Students'),
                        _buildPlaceholder(theme, colors, 'Assignments'),
                        _buildPlaceholder(theme, colors, 'Grading'),
                        _buildScheduleLecture(theme, colors),
                        _buildBigBlueButton(theme, colors),
                        _buildPlaceholder(theme, colors, 'Recordings'),
                        _buildAICERTsAccess(theme, colors),
                        _buildEarningsAndHR(theme, colors),
                      ],
                    )
                  : Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Expanded(
                          flex: 3,
                          child: TabBarView(
                            children: [
                              _buildMainContent(theme, colors),
                              _buildMyCourses(theme, colors),
                              _buildPlaceholder(theme, colors, 'Students'),
                              _buildPlaceholder(theme, colors, 'Assignments'),
                              _buildPlaceholder(theme, colors, 'Grading'),
                              _buildScheduleLecture(theme, colors),
                              _buildBigBlueButton(theme, colors),
                              _buildPlaceholder(theme, colors, 'Recordings'),
                              _buildAICERTsAccess(theme, colors),
                              _buildEarningsAndHR(theme, colors),
                            ],
                          ),
                        ),

                        // Right chat panel
                        Container(
                          width: isTablet ? 300 : 380,
                          decoration: BoxDecoration(
                            color: colors.surface,
                            border: Border(
                              left: BorderSide(
                                color: colors.outline.withValues(alpha: 0.2),
                                width: 1,
                              ),
                            ),
                          ),
                          child: InstructorChatPanel(
                            userId: _userId,
                            userName: _userName,
                            teachingCourses: _teachingLearnerships.map((l) => {'id': l.id, 'title': l.title}).toList(),
                            students: _instructorStudents,
                            onUnreadCountChange: (count) {
                              setState(() {
                                _unreadMessages = count;
                              });
                            },
                          ),
                        ),
                      ],
                    ),
            ),
          ],
        ),
        floatingActionButton: (isMobile || isTablet)
            ? FloatingActionButton.extended(
                onPressed: () {
                  _showChatPanel(context, theme, colors);
                },
                icon: const Icon(Icons.chat),
                label: const Text('Chat'),
                backgroundColor: colors.primary,
              )
            : null,
      ),
    );
  }

  Widget _buildTabBar(ThemeData theme, ColorScheme colors) {
    final screenWidth = MediaQuery.of(context).size.width;

    return Container(
      width: double.infinity,
      padding: EdgeInsets.symmetric(horizontal: screenWidth * 0.02),
      child: TabBar(
        isScrollable: screenWidth < 1200,
        indicatorColor: colors.primary,
        labelColor: colors.primary,
        unselectedLabelColor: colors.onSurface,
        labelPadding:
            EdgeInsets.symmetric(horizontal: screenWidth < 1200 ? 12 : 16),
        indicatorWeight: 3,
        tabs: const [
          Tab(icon: Icon(Icons.dashboard, size: 20), text: "Dashboard"),
          Tab(icon: Icon(Icons.school, size: 20), text: "Courses"),
          Tab(icon: Icon(Icons.people, size: 20), text: "Students"),
          Tab(icon: Icon(Icons.assignment, size: 20), text: "Assignments"),
          Tab(icon: Icon(Icons.grade, size: 20), text: "Grading"),
          Tab(icon: Icon(Icons.video_call, size: 20), text: "Schedule"),
          Tab(icon: Icon(Icons.ondemand_video, size: 20), text: "BBB"),
          Tab(icon: Icon(Icons.video_library, size: 20), text: "Recordings"),
          Tab(icon: Icon(Icons.school_outlined, size: 20), text: "AICERTs"),
          Tab(icon: Icon(Icons.payments_outlined, size: 20), text: "Earnings & HR"),
        ],
      ),
    );
  }

  void _showChatPanel(
      BuildContext context, ThemeData theme, ColorScheme colors) {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (context) => DraggableScrollableSheet(
        initialChildSize: 0.9,
        minChildSize: 0.5,
        maxChildSize: 0.95,
        builder: (context, scrollController) => Container(
          decoration: BoxDecoration(
            color: colors.surface,
            borderRadius:
                const BorderRadius.vertical(top: Radius.circular(20)),
          ),
          child: InstructorChatPanel(
            userId: _userId,
            userName: _userName,
            teachingCourses: _teachingLearnerships.map((l) => {
              'id': l.id,
              'title': l.title,
            }).toList(),
            students: _instructorStudents,
            onUnreadCountChange: (count) {
              setState(() {
                _unreadMessages = count;
              });
            },
          ),
        ),
      ),
    );
  }

  // ── Left sidebar (mobile drawer) ──────────────────────────────────────────

  Widget _buildLeftSidebar(ThemeData theme, ColorScheme colors) {
    return Builder(
      builder: (ctx) => ListView(
        padding: const EdgeInsets.symmetric(vertical: 16),
        children: [
          _buildDrawerItem(ctx, icon: Icons.dashboard, label: 'Dashboard', tabKey: 'dashboard', theme: theme, colors: colors),
          _sectionLabel(theme, colors, 'TEACHING'),
          _buildDrawerItem(ctx, icon: Icons.school, label: 'My Courses', tabKey: 'courses', theme: theme, colors: colors),
          _buildDrawerItem(ctx, icon: Icons.people, label: 'Students', tabKey: 'students', theme: theme, colors: colors),
          _buildDrawerItem(ctx, icon: Icons.assignment, label: 'Assignments', tabKey: 'assignments', theme: theme, colors: colors),
          _buildDrawerItem(ctx, icon: Icons.grade, label: 'Grading', tabKey: 'grading', theme: theme, colors: colors),
          _sectionLabel(theme, colors, 'LIVE SESSIONS'),
          _buildDrawerItem(ctx, icon: Icons.video_call, label: 'Schedule', tabKey: 'schedule', theme: theme, colors: colors),
          _buildDrawerItem(ctx, icon: Icons.ondemand_video, label: 'BBB', tabKey: 'bbb', theme: theme, colors: colors),
          _buildDrawerItem(ctx, icon: Icons.video_library, label: 'Recordings', tabKey: 'sessions', theme: theme, colors: colors),
          _sectionLabel(theme, colors, 'OTHER'),
          _buildDrawerItem(ctx, icon: Icons.school_outlined, label: 'AICERTs', tabKey: 'aicerts', theme: theme, colors: colors),
          _buildDrawerItem(ctx, icon: Icons.payments_outlined, label: 'Earnings & HR', tabKey: 'earnings', theme: theme, colors: colors),
        ],
      ),
    );
  }

  Widget _sectionLabel(ThemeData theme, ColorScheme colors, String label) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
      child: Text(
        label,
        style: theme.textTheme.labelSmall?.copyWith(
          color: colors.onSurface.withValues(alpha: 0.5),
          fontWeight: FontWeight.bold,
        ),
      ),
    );
  }

  Widget _buildDrawerItem(
    BuildContext drawerCtx, {
    required IconData icon,
    required String label,
    required String tabKey,
    required ThemeData theme,
    required ColorScheme colors,
  }) {
    final idx = _tabIndex[tabKey] ?? 0;
    return ListTile(
      leading: Icon(icon, size: 22, color: colors.onSurface),
      title: Text(label, style: theme.textTheme.bodyMedium),
      onTap: () {
        Navigator.of(drawerCtx).pop(); // close drawer
        DefaultTabController.of(drawerCtx).animateTo(idx);
      },
    );
  }

  // ── Tab content builders ──────────────────────────────────────────────────

  Widget _buildMainContent(ThemeData theme, ColorScheme colors) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Welcome, $_userName',
              style: theme.textTheme.headlineSmall
                  ?.copyWith(fontWeight: FontWeight.w700)),
          const SizedBox(height: 8),
          Text('Instructor Dashboard',
              style: theme.textTheme.bodyMedium
                  ?.copyWith(color: colors.onSurface.withValues(alpha: 0.6))),
          const SizedBox(height: 24),
          _buildStatCards(theme, colors),
          const SizedBox(height: 24),
          Text('Quick Actions',
              style: theme.textTheme.titleMedium
                  ?.copyWith(fontWeight: FontWeight.w700)),
          const SizedBox(height: 12),
          Wrap(
            spacing: 12,
            runSpacing: 12,
            children: [
              _buildQuickAction(theme, colors, Icons.video_call, 'New Session',
                  () => _openNewSessionModal()),
              _buildQuickAction(theme, colors, Icons.school, 'My Courses',
                  () => DefaultTabController.of(context).animateTo(1)),
              _buildQuickAction(theme, colors, Icons.school_outlined, 'AICERTs',
                  () => DefaultTabController.of(context).animateTo(8)),
              _buildQuickAction(theme, colors, Icons.payments_outlined,
                  'Earnings', () => DefaultTabController.of(context).animateTo(9)),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildStatCards(ThemeData theme, ColorScheme colors) {
    final stats = [
      _StatCard(Icons.school, 'Courses', '—', colors.primary),
      _StatCard(Icons.people, 'Students', '—', Colors.green),
      _StatCard(Icons.ondemand_video, 'Sessions', '—', Colors.orange),
      _StatCard(Icons.payments, 'Earnings', '—', Colors.purple),
    ];
    return GridView.count(
      crossAxisCount: 2,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      childAspectRatio: 2.5,
      mainAxisSpacing: 12,
      crossAxisSpacing: 12,
      children: stats.map((s) => _buildStatCard(theme, colors, s)).toList(),
    );
  }

  Widget _buildStatCard(
      ThemeData theme, ColorScheme colors, _StatCard s) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: s.color.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: s.color.withValues(alpha: 0.2)),
      ),
      child: Row(
        children: [
          Icon(s.icon, color: s.color, size: 28),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text(s.value,
                    style: theme.textTheme.titleLarge
                        ?.copyWith(fontWeight: FontWeight.w700, color: s.color)),
                Text(s.label,
                    style: theme.textTheme.bodySmall
                        ?.copyWith(color: colors.onSurface.withValues(alpha: 0.6))),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildQuickAction(ThemeData theme, ColorScheme colors, IconData icon,
      String label, VoidCallback onTap) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(10),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
        decoration: BoxDecoration(
          border: Border.all(color: colors.outline.withValues(alpha: 0.4)),
          borderRadius: BorderRadius.circular(10),
          color: colors.surfaceContainerHighest.withValues(alpha: 0.3),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 18, color: colors.primary),
            const SizedBox(width: 8),
            Text(label,
                style: theme.textTheme.bodyMedium
                    ?.copyWith(fontWeight: FontWeight.w600)),
          ],
        ),
      ),
    );
  }

  Widget _buildMyCourses(ThemeData theme, ColorScheme colors) {
    if (_isLoadingLearnerships) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_learnershipsError != null) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.error_outline, size: 64, color: colors.error),
            const SizedBox(height: 16),
            Text('Failed to load courses', style: theme.textTheme.titleLarge),
            const SizedBox(height: 8),
            Text(_learnershipsError!,
                style: theme.textTheme.bodyMedium
                    ?.copyWith(color: colors.onSurface.withValues(alpha: 0.6))),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _loadInstructorLearnerships,
              child: const Text('Retry'),
            ),
          ],
        ),
      );
    }

    if (_teachingLearnerships.isEmpty) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.school, size: 64, color: colors.primary.withValues(alpha: 0.5)),
            const SizedBox(height: 16),
            Text('No Courses Assigned', style: theme.textTheme.titleLarge),
            const SizedBox(height: 8),
            Text('You are not currently assigned to any learnerships.',
                style: theme.textTheme.bodyMedium
                    ?.copyWith(color: colors.onSurface.withValues(alpha: 0.6))),
          ],
        ),
      );
    }

    return ListView.builder(
      padding: const EdgeInsets.all(16),
      itemCount: _teachingLearnerships.length,
      itemBuilder: (context, index) {
        final learnership = _teachingLearnerships[index];
        return Card(
          margin: const EdgeInsets.only(bottom: 16),
          child: ListTile(
            contentPadding: const EdgeInsets.all(16),
            leading: CircleAvatar(
              backgroundColor: colors.primary,
              child: Icon(Icons.school, color: colors.onPrimary),
            ),
            title: Text(
              learnership.title,
              style: theme.textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            subtitle: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const SizedBox(height: 8),
                if (learnership.specialization.isNotEmpty)
                  Text(learnership.specialization),
                if (learnership.deliveryMode?.isNotEmpty ?? false)
                  Text('Delivery: ${learnership.deliveryMode}'),
                if ((learnership.durationMonths ?? 0) > 0)
                  Text('Duration: ${learnership.durationMonths} months'),
              ],
            ),
            trailing: Icon(
              learnership.active ? Icons.check_circle : Icons.cancel,
              color: learnership.active ? colors.primary : colors.error,
            ),
            isThreeLine: true,
          ),
        );
      },
    );
  }

  Widget _buildPlaceholder(
      ThemeData theme, ColorScheme colors, String sectionName) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.construction,
              size: 64, color: colors.onSurface.withValues(alpha: 0.3)),
          const SizedBox(height: 16),
          Text(sectionName, style: theme.textTheme.titleLarge),
          const SizedBox(height: 8),
          Text('Coming soon.',
              style: theme.textTheme.bodyMedium
                  ?.copyWith(color: colors.onSurface.withValues(alpha: 0.5))),
        ],
      ),
    );
  }

  Widget _buildScheduleLecture(ThemeData theme, ColorScheme colors) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.video_call, size: 64, color: colors.primary.withValues(alpha: 0.5)),
          const SizedBox(height: 16),
          Text('Schedule a Lecture', style: theme.textTheme.titleLarge),
          const SizedBox(height: 24),
          ElevatedButton.icon(
            onPressed: _openNewSessionModal,
            icon: const Icon(Icons.add),
            label: const Text('Create Live Session'),
            style: ElevatedButton.styleFrom(
              backgroundColor: colors.primary,
              foregroundColor: colors.onPrimary,
              padding:
                  const EdgeInsets.symmetric(horizontal: 24, vertical: 14),
              shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(10)),
            ),
          ),
        ],
      ),
    );
  }

  /// Full session management — embedded SessionsPage (Upcoming / Live / Past)
  Widget _buildBigBlueButton(ThemeData theme, ColorScheme colors) {
    return const SessionsPage();
  }

  Widget _buildAICERTsAccess(ThemeData theme, ColorScheme colors) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.school_outlined,
              size: 64, color: colors.primary.withValues(alpha: 0.5)),
          const SizedBox(height: 16),
          Text('AICERTS Access', style: theme.textTheme.titleLarge),
          const SizedBox(height: 8),
          Text('AICERTS course management coming soon.',
              style: theme.textTheme.bodyMedium
                  ?.copyWith(color: colors.onSurface.withValues(alpha: 0.6))),
        ],
      ),
    );
  }

  Widget _buildEarningsAndHR(ThemeData theme, ColorScheme colors) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.payments_outlined,
              size: 64, color: colors.primary.withValues(alpha: 0.5)),
          const SizedBox(height: 16),
          Text('Earnings & HR', style: theme.textTheme.titleLarge),
          const SizedBox(height: 8),
          Text('Earnings and HR management coming soon.',
              style: theme.textTheme.bodyMedium
                  ?.copyWith(color: colors.onSurface.withValues(alpha: 0.6))),
        ],
      ),
    );
  }

  Future<void> _openNewSessionModal() async {
    final result = await showDialog<bool>(
      context: context,
      barrierDismissible: false,
      builder: (_) => const StartSessionModal(),
    );
    if (result == true && mounted) {
      setState(() {}); // trigger refresh
    }
  }
}

// ── Helper data classes ────────────────────────────────────────────────────

class _StatCard {
  final IconData icon;
  final String label;
  final String value;
  final Color color;
  const _StatCard(this.icon, this.label, this.value, this.color);
}
