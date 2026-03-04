// lib/src/presentation/pages/admin/payment_admin_page.dart

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../../core/api/api_client.dart';
import '../../../core/services/auth_service.dart';
import '../../widgets/headers/dashboard_header.dart';

/// **Operations & Payments Portal**
/// Focus: Manage Enrollments, Learners, Verification, and Cash Payments.
class PaymentAdminPage extends StatefulWidget {
  const PaymentAdminPage({super.key});

  @override
  State<PaymentAdminPage> createState() => _PaymentAdminPageState();
}

class _PaymentAdminPageState extends State<PaymentAdminPage> {
  bool _isLoading = true;
  String _userName = 'Admin';

  // Operational Data
  List<Map<String, dynamic>> _enrollments = [];
  List<Map<String, dynamic>> _learners = [];
  List<Map<String, dynamic>> _provisional = [];
  Map<String, dynamic> _stats = {};

  // Marketing analytics
  Map<String, dynamic> _marketing = {};
  bool _marketingLoading = false;

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  Future<void> _loadData() async {
    setState(() => _isLoading = true);
    try {
      final name = await AuthService.getUserName();
      final operationalData = await ApiClient.getOperationalAdminData();

      if (mounted) {
        setState(() {
          _userName = name ?? 'Admin';
          _enrollments = List<Map<String, dynamic>>.from(
              operationalData['enrollments'] ?? []);
          _learners = List<Map<String, dynamic>>.from(
              operationalData['learners'] ?? []);
          _provisional = List<Map<String, dynamic>>.from(
              operationalData['provisional_enrollments'] ?? []);
          _stats = operationalData['summary'] ?? {};
          _isLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() => _isLoading = false);
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text('Error: $e')));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final screenWidth = MediaQuery.of(context).size.width;
    final isMobile = screenWidth < 768;

    return DefaultTabController(
      length: 5,
      child: Scaffold(
        drawer: isMobile
            ? Drawer(
                child: Container(
                  color: colors.surface,
                  child: _buildDrawerContent(theme, colors),
                ),
              )
            : null,
        appBar: isMobile
            ? AppBar(
                title: Text('Operations',
                    style: TextStyle(color: colors.onPrimary)),
                backgroundColor: colors.primary,
                foregroundColor: colors.onPrimary,
                bottom: PreferredSize(
                  preferredSize: const Size.fromHeight(48),
                  child: _buildTabBar(colors, screenWidth),
                ),
              )
            : null,
        body: Column(
          children: [
            if (!isMobile)
              DashboardHeader(
                userName: _userName,
                userDesignation: 'Operations Admin',
                isAdmin: true,
                showMenuButton: false,
                showCart: false,
                showWishlist: false,
                onLogout: () async {
                  await AuthService.logout();
                  if (context.mounted) context.go('/onboarding');
                },
              ),
            if (!isMobile)
              Container(
                color: colors.surface,
                child: _buildTabBar(colors, screenWidth),
              ),
            Expanded(
              child: TabBarView(
                children: [
                  _buildDashboard(theme),
                  _buildEnrollments(theme),
                  _buildLearners(theme),
                  _buildVerification(theme),
                  _buildPayments(theme),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTabBar(ColorScheme colors, double screenWidth) {
    final pendingCount = _provisional.length;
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
        tabs: [
          const Tab(icon: Icon(Icons.dashboard_rounded, size: 20), text: 'Dashboard'),
          const Tab(icon: Icon(Icons.assignment_ind_rounded, size: 20), text: 'Enrollments'),
          const Tab(icon: Icon(Icons.school_rounded, size: 20), text: 'Learners'),
          Tab(
            icon: Badge(
              label: pendingCount > 0 ? Text('$pendingCount') : null,
              isLabelVisible: pendingCount > 0,
              child: const Icon(Icons.verified_user_rounded, size: 20),
            ),
            text: 'Verification',
          ),
          const Tab(icon: Icon(Icons.payments_rounded, size: 20), text: 'Payments'),
        ],
      ),
    );
  }

  Widget _buildDrawerContent(ThemeData theme, ColorScheme colors) {
    return Builder(builder: (context) {
      return ListView(
        padding: const EdgeInsets.symmetric(vertical: 16),
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            child: Text(
              'OPERATIONS',
              style: theme.textTheme.labelSmall?.copyWith(
                color: colors.onSurface,
                fontWeight: FontWeight.bold,
                letterSpacing: 2,
              ),
            ),
          ),
          _buildDrawerItem(context, Icons.dashboard_rounded, 'Dashboard', 0),
          _buildDrawerItem(context, Icons.assignment_ind_rounded, 'Enrollments', 1),
          _buildDrawerItem(context, Icons.school_rounded, 'Learners', 2),
          _buildDrawerItem(context, Icons.verified_user_rounded, 'Verification', 3),
          _buildDrawerItem(context, Icons.payments_rounded, 'Payments', 4),
        ],
      );
    });
  }

  Widget _buildDrawerItem(
      BuildContext context, IconData icon, String label, int tabIndex) {
    return ListTile(
      leading: Icon(icon),
      title: Text(label),
      onTap: () {
        DefaultTabController.of(context).animateTo(tabIndex);
        Navigator.pop(context);
      },
    );
  }

  // ── Content Builders ─────────────────────────────────────────────────────

  Widget _buildDashboard(ThemeData theme) {
    if (_isLoading) return const Center(child: CircularProgressIndicator());
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Operational Metrics',
              style: theme.textTheme.headlineSmall
                  ?.copyWith(fontWeight: FontWeight.bold)),
          const SizedBox(height: 24),
          GridView.count(
            crossAxisCount: 3,
            shrinkWrap: true,
            crossAxisSpacing: 16,
            mainAxisSpacing: 16,
            childAspectRatio: 2,
            children: [
              _buildStatCard('Active Enrollments',
                  '${_stats['active_enrollments'] ?? 0}', Colors.blue),
              _buildStatCard('Provisional (Pending)', '${_provisional.length}',
                  Colors.orange),
              _buildStatCard('Total Revenue',
                  '\$${_stats['total_revenue'] ?? 0}', Colors.green),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildStatCard(String label, String value, Color color) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text(value,
                style: TextStyle(
                    fontSize: 24, fontWeight: FontWeight.bold, color: color)),
            Text(label),
          ],
        ),
      ),
    );
  }

  Widget _buildEnrollments(ThemeData theme) {
    if (_isLoading) return const Center(child: CircularProgressIndicator());
    return ListView.separated(
      padding: const EdgeInsets.all(24),
      itemCount: _enrollments.length,
      separatorBuilder: (_, __) => const SizedBox(height: 12),
      itemBuilder: (context, index) {
        final e = _enrollments[index];
        return Card(
          child: ListTile(
            title: Text(e['learner_name'] ?? 'Unknown'),
            subtitle: Text(e['training_title'] ?? 'No Title'),
            trailing: Chip(label: Text(e['status'] ?? 'N/A')),
          ),
        );
      },
    );
  }

  Widget _buildLearners(ThemeData theme) {
    if (_isLoading) return const Center(child: CircularProgressIndicator());
    return ListView.separated(
      padding: const EdgeInsets.all(24),
      itemCount: _learners.length,
      separatorBuilder: (_, __) => const SizedBox(height: 12),
      itemBuilder: (context, index) {
        final l = _learners[index];
        return Card(
          child: ListTile(
            leading: const CircleAvatar(child: Icon(Icons.person)),
            title: Text(l['name'] ?? 'Unknown'),
            subtitle: Text(l['email'] ?? 'N/A'),
            trailing: Text('Enrollments: ${l['enrollment_count'] ?? 0}'),
          ),
        );
      },
    );
  }

  Widget _buildVerification(ThemeData theme) {
    if (_isLoading) return const Center(child: CircularProgressIndicator());
    if (_provisional.isEmpty) {
      return const Center(child: Text('No pending verifications'));
    }
    return ListView.builder(
      padding: const EdgeInsets.all(24),
      itemCount: _provisional.length,
      itemBuilder: (context, index) {
        final p = _provisional[index];
        return Card(
          margin: const EdgeInsets.only(bottom: 12),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              children: [
                ListTile(
                  title: Text(p['learner_name'] ?? 'Unknown Student'),
                  subtitle: Text('Training: ${p['training_title']}'),
                  trailing: Text('\$${p['amount']}',
                      style: const TextStyle(
                          fontWeight: FontWeight.bold, fontSize: 18)),
                ),
                Row(
                  mainAxisAlignment: MainAxisAlignment.end,
                  children: [
                    TextButton(
                        onPressed: () => _verify(p['id'], 'rejected'),
                        child: const Text('Reject',
                            style: TextStyle(color: Colors.red))),
                    const SizedBox(width: 8),
                    FilledButton(
                        onPressed: () => _verify(p['id'], 'verified'),
                        child: const Text('Verify Payment')),
                  ],
                )
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildPayments(ThemeData theme) {
    return const Center(child: Text('Payments — Under Construction'));
  }

  Future<void> _verify(int id, String status) async {
    try {
      await ApiClient.verifyProvisionalEnrollment(
          enrollmentId: id, status: status);
      _loadData();
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text('Enrollment $status')));
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text('Error: $e')));
      }
    }
  }
}
