// lib/src/presentation/pages/admin/executive_admin_page.dart

import 'package:flutter/material.dart';
import 'package:fl_chart/fl_chart.dart';
import 'package:go_router/go_router.dart';
import '../../../core/api/api_client.dart';
import '../../../core/services/currency_service.dart';
import '../../../core/services/auth_service.dart';
import '../../widgets/headers/dashboard_header.dart';

/// Executive Admin Page
/// C-Suite level access with comprehensive insights and analytics
/// Full system visibility for strategic decision-making
class ExecutiveAdminPage extends StatefulWidget {
  const ExecutiveAdminPage({super.key});

  @override
  State<ExecutiveAdminPage> createState() => _ExecutiveAdminPageState();
}

class _ExecutiveAdminPageState extends State<ExecutiveAdminPage> {
  bool _isLoading = false;
  Map<String, dynamic> _analytics = {};
  String _selectedPeriod = 'month'; // day, week, month, quarter, year

  String _userName = 'Admin';
  String _userEmail = '';

  @override
  void initState() {
    super.initState();
    _loadUserData();
    _loadAnalytics();
  }

  Future<void> _loadUserData() async {
    final name = await AuthService.getUserName();
    final email = await AuthService.getUserEmail();
    if (mounted) {
      setState(() {
        _userName = name ?? 'Executive';
        _userEmail = email ?? '';
      });
    }
  }

  Future<void> _loadAnalytics() async {
    setState(() => _isLoading = true);
    try {
      final response =
          await ApiClient.getExecutiveAnalytics(period: _selectedPeriod);

      if (mounted) {
        setState(() {
          _analytics = response;
          _isLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() => _isLoading = false);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Failed to load analytics: $e')),
        );
      }
    }
  }

  void _exportReport() {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Exporting report...')),
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final screenWidth = MediaQuery.of(context).size.width;
    final isMobile = screenWidth < 768;

    return DefaultTabController(
      length: 4,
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
                title: Text('Executive',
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
                userDesignation: 'Executive Portal',
                userImageUrl: null,
                isAdmin: true,
                notificationCount: 2,
                showMenuButton: false,
                showBackButton: false,
                showCart: false,
                showWishlist: false,
                onNotificationsTap: () {},
                onProfileTap: () {},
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
            // Period selector + export — persistent across all tabs
            _buildActionsHeader(colors),
            Expanded(
              child: _isLoading
                  ? const Center(child: CircularProgressIndicator())
                  : TabBarView(
                      children: [
                        _buildDashboardTab(colors),
                        _buildFinancialsTab(colors),
                        _buildPerformanceTab(colors),
                        _buildAnalyticsTab(colors),
                      ],
                    ),
            ),
          ],
        ),
        floatingActionButton: FloatingActionButton.extended(
          onPressed: _exportReport,
          backgroundColor: colors.secondary,
          foregroundColor: colors.onSecondary,
          icon: const Icon(Icons.download),
          label: const Text('Export Report'),
        ),
      ),
    );
  }

  Widget _buildTabBar(ColorScheme colors, double screenWidth) {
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
          Tab(
              icon: Icon(Icons.dashboard_rounded, size: 20),
              text: 'Dashboard'),
          Tab(
              icon: Icon(Icons.attach_money_rounded, size: 20),
              text: 'Financials'),
          Tab(
              icon: Icon(Icons.show_chart_rounded, size: 20),
              text: 'Performance'),
          Tab(
              icon: Icon(Icons.pie_chart_rounded, size: 20),
              text: 'Analytics'),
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
              'EXECUTIVE OPS',
              style: theme.textTheme.labelSmall?.copyWith(
                color: colors.onSurface,
                fontWeight: FontWeight.bold,
                letterSpacing: 2,
              ),
            ),
          ),
          _buildDrawerItem(context, Icons.dashboard_rounded, 'Dashboard', 0),
          _buildDrawerItem(
              context, Icons.attach_money_rounded, 'Financials', 1),
          _buildDrawerItem(
              context, Icons.show_chart_rounded, 'Performance', 2),
          _buildDrawerItem(context, Icons.pie_chart_rounded, 'Analytics', 3),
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

  Widget _buildActionsHeader(ColorScheme colors) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
      decoration: BoxDecoration(
        color: colors.surface.withValues(alpha: 0.5),
        border: Border(
            bottom: BorderSide(color: colors.outline.withValues(alpha: 0.1))),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Row(
            children: [
              Text(
                'Time Period: ',
                style: TextStyle(
                    color: colors.onSurface, fontWeight: FontWeight.bold),
              ),
              const SizedBox(width: 8),
              DropdownButton<String>(
                value: _selectedPeriod,
                underline: Container(),
                icon: Icon(Icons.arrow_drop_down, color: colors.primary),
                style: TextStyle(
                    color: colors.primary, fontWeight: FontWeight.bold),
                items: const [
                  DropdownMenuItem(value: 'day', child: Text('Today')),
                  DropdownMenuItem(value: 'week', child: Text('This Week')),
                  DropdownMenuItem(value: 'month', child: Text('This Month')),
                  DropdownMenuItem(
                      value: 'quarter', child: Text('This Quarter')),
                  DropdownMenuItem(value: 'year', child: Text('This Year')),
                ],
                onChanged: (value) {
                  if (value != null) {
                    setState(() => _selectedPeriod = value);
                    _loadAnalytics();
                  }
                },
              ),
            ],
          ),
          Row(
            children: [
              IconButton(
                icon: const Icon(Icons.refresh),
                onPressed: _loadAnalytics,
                tooltip: 'Refresh',
              ),
              const SizedBox(width: 8),
              FilledButton.icon(
                onPressed: _exportReport,
                icon: const Icon(Icons.download, size: 18),
                label: const Text('Export Report'),
              ),
            ],
          ),
        ],
      ),
    );
  }

  // ── Tab Content Builders ──────────────────────────────────────────────────

  Widget _buildDashboardTab(ColorScheme colors) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(32),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildKPICards(colors),
          const SizedBox(height: 32),
          _buildRevenueChart(colors),
          const SizedBox(height: 32),
          _buildEnrollmentStats(colors),
          const SizedBox(height: 32),
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(child: _buildTopPrograms(colors)),
              const SizedBox(width: 24),
              Expanded(child: _buildPaymentMethodBreakdown(colors)),
            ],
          ),
          const SizedBox(height: 32),
          _buildRecentActivity(colors),
        ],
      ),
    );
  }

  Widget _buildFinancialsTab(ColorScheme colors) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(32),
      child: Column(
        children: [
          _buildRevenueChart(colors),
          const SizedBox(height: 32),
          _buildPaymentMethodBreakdown(colors),
        ],
      ),
    );
  }

  Widget _buildPerformanceTab(ColorScheme colors) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(32),
      child: Column(
        children: [
          _buildEnrollmentStats(colors),
          const SizedBox(height: 32),
          _buildTopPrograms(colors),
        ],
      ),
    );
  }

  Widget _buildAnalyticsTab(ColorScheme colors) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(32),
      child: Column(
        children: [
          _buildKPICards(colors),
          const SizedBox(height: 32),
          _buildEnrollmentStats(colors),
          const SizedBox(height: 32),
          _buildTopPrograms(colors),
        ],
      ),
    );
  }

  // ── Chart & Data Widgets ──────────────────────────────────────────────────

  Widget _buildKPICards(ColorScheme colors) {
    final totalRevenue = _analytics['total_revenue'] ?? 0.0;
    final totalEnrollments = _analytics['total_enrollments'] ?? 0;
    final activelearners = _analytics['active_learners'] ?? 0;
    final completionRate = _analytics['completion_rate'] ?? 0.0;
    final pendingPayments = _analytics['pending_payments'] ?? 0;

    return LayoutBuilder(builder: (context, constraints) {
      final width = constraints.maxWidth;
      final count = width > 1200 ? 6 : (width > 800 ? 3 : 2);

      return GridView.count(
        crossAxisCount: count,
        shrinkWrap: true,
        physics: const NeverScrollableScrollPhysics(),
        crossAxisSpacing: 16,
        mainAxisSpacing: 16,
        childAspectRatio: 1.5,
        children: [
          _buildKPICard(
            'Total Revenue',
            CurrencyService.instance.formatPrice(totalRevenue),
            Icons.attach_money,
            Colors.green,
            colors,
          ),
          _buildKPICard(
            'Enrollments',
            totalEnrollments.toString(),
            Icons.school,
            colors.primary,
            colors,
          ),
          _buildKPICard(
            'Active Learners',
            activelearners.toString(),
            Icons.people,
            colors.secondary,
            colors,
          ),
          _buildKPICard(
            'Completion Rate',
            '${completionRate.toStringAsFixed(1)}%',
            Icons.verified,
            Colors.blue,
            colors,
          ),
          _buildKPICard(
            'Pending Payments',
            pendingPayments.toString(),
            Icons.hourglass_empty,
            Colors.orange,
            colors,
          ),
          _buildKPICard(
            'Avg. Revenue',
            CurrencyService.instance.formatPrice(
              totalEnrollments > 0 ? totalRevenue / totalEnrollments : 0,
            ),
            Icons.trending_up,
            colors.tertiary,
            colors,
          ),
        ],
      );
    });
  }

  Widget _buildKPICard(
    String title,
    String value,
    IconData icon,
    Color color,
    ColorScheme colors,
  ) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: colors.surface,
        borderRadius: BorderRadius.circular(24),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.05),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(
                  color: color.withValues(alpha: 0.1),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Icon(icon, color: color, size: 20),
              ),
              Icon(Icons.more_horiz, color: colors.onSurfaceVariant, size: 16),
            ],
          ),
          const SizedBox(height: 12),
          Text(
            value,
            style: TextStyle(
              fontSize: 24,
              fontWeight: FontWeight.w900,
              color: colors.onSurface,
            ),
            overflow: TextOverflow.ellipsis,
          ),
          Text(
            title,
            style: TextStyle(
              fontSize: 12,
              color: colors.onSurfaceVariant,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildRevenueChart(ColorScheme colors) {
    final revenueData = _analytics['revenue_chart'] as List? ?? [];

    return Card(
      elevation: 0,
      color: colors.surface,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Revenue Trend',
                style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                    color: colors.onSurface)),
            const SizedBox(height: 24),
            SizedBox(
              height: 300,
              child: revenueData.isEmpty
                  ? Center(
                      child: Text('No data',
                          style: TextStyle(color: colors.onSurfaceVariant)))
                  : LineChart(
                      LineChartData(
                        gridData: FlGridData(show: false),
                        titlesData: FlTitlesData(
                          leftTitles: AxisTitles(
                              sideTitles: SideTitles(
                                  showTitles: true, reservedSize: 40)),
                          bottomTitles: AxisTitles(
                              sideTitles: SideTitles(showTitles: true)),
                          topTitles: AxisTitles(
                              sideTitles: SideTitles(showTitles: false)),
                          rightTitles: AxisTitles(
                              sideTitles: SideTitles(showTitles: false)),
                        ),
                        borderData: FlBorderData(show: false),
                        lineBarsData: [
                          LineChartBarData(
                            spots: revenueData.asMap().entries.map((e) {
                              return FlSpot(e.key.toDouble(),
                                  (e.value['amount'] ?? 0).toDouble());
                            }).toList(),
                            isCurved: true,
                            color: colors.primary,
                            barWidth: 4,
                            isStrokeCapRound: true,
                            dotData: FlDotData(show: false),
                            belowBarData: BarAreaData(
                              show: true,
                              color: colors.primary.withValues(alpha: 0.2),
                            ),
                          ),
                        ],
                      ),
                    ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildEnrollmentStats(ColorScheme colors) {
    final stats = _analytics['enrollment_stats'] as Map? ?? {};
    return Card(
      elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Enrollment Status',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: [
                _buildStatusStat('Active', stats['active'] ?? 0, Colors.green),
                _buildStatusStat(
                    'Pending', stats['pending'] ?? 0, Colors.orange),
                _buildStatusStat(
                    'Completed', stats['completed'] ?? 0, Colors.blue),
              ],
            )
          ],
        ),
      ),
    );
  }

  Widget _buildStatusStat(String label, int count, Color color) {
    return Column(
      children: [
        Icon(Icons.circle, color: color, size: 12),
        const SizedBox(height: 8),
        Text('$count',
            style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold)),
        Text(label, style: const TextStyle(color: Colors.grey)),
      ],
    );
  }

  Widget _buildTopPrograms(ColorScheme colors) {
    final programs = _analytics['top_programs'] as List? ?? [];

    return Card(
      elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Top Performing Programs',
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.w700,
                  color: colors.onSurface,
                )),
            const SizedBox(height: 16),
            if (programs.isEmpty)
              Center(
                child: Padding(
                  padding: const EdgeInsets.all(32),
                  child: Text('No program data',
                      style: TextStyle(color: colors.onSurfaceVariant)),
                ),
              )
            else
              ...programs.take(5).map((program) {
                final title = program['title'] ?? 'Unknown';
                final enrollments = program['enrollments'] ?? 0;
                final revenue = program['revenue'] ?? 0.0;
                return ListTile(
                  dense: true,
                  title: Text(title, style: const TextStyle(fontSize: 13)),
                  subtitle: Text(
                    CurrencyService.instance.formatPrice(revenue),
                    style:
                        TextStyle(fontSize: 11, color: colors.onSurfaceVariant),
                  ),
                  trailing: Container(
                    padding:
                        const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                    decoration: BoxDecoration(
                      color: colors.primary.withValues(alpha: 0.1),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Text(
                      '$enrollments',
                      style: TextStyle(
                        color: colors.primary,
                        fontSize: 11,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
                );
              }),
          ],
        ),
      ),
    );
  }

  Widget _buildPaymentMethodBreakdown(ColorScheme colors) {
    final methods = _analytics['payment_methods'] as List? ?? [];

    return Card(
      elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Payment Methods',
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.w700,
                  color: colors.onSurface,
                )),
            const SizedBox(height: 16),
            if (methods.isEmpty)
              Center(
                child: Padding(
                  padding: const EdgeInsets.all(32),
                  child: Text('No payment data',
                      style: TextStyle(color: colors.onSurfaceVariant)),
                ),
              )
            else
              ...methods.map((method) {
                final name = method['name'] ?? 'Unknown';
                final count = method['count'] ?? 0;
                final percentage = method['percentage'] ?? 0.0;

                return Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Text(name,
                              style: const TextStyle(
                                  fontSize: 13, fontWeight: FontWeight.w600)),
                          Text('$count (${percentage.toStringAsFixed(1)}%)',
                              style: TextStyle(
                                  fontSize: 12,
                                  color: colors.onSurfaceVariant)),
                        ],
                      ),
                      const SizedBox(height: 8),
                      LinearProgressIndicator(
                        value: percentage / 100,
                        backgroundColor: colors.surfaceContainerHighest,
                        valueColor: AlwaysStoppedAnimation(colors.primary),
                        borderRadius: BorderRadius.circular(4),
                        minHeight: 6,
                      ),
                    ],
                  ),
                );
              }),
          ],
        ),
      ),
    );
  }

  Widget _buildRecentActivity(ColorScheme colors) {
    final activities = _analytics['recent_activity'] as List? ?? [];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('Recent Activity',
            style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
                color: colors.onSurface)),
        const SizedBox(height: 16),
        ...activities.take(5).map((a) => Card(
              margin: const EdgeInsets.only(bottom: 8),
              elevation: 0,
              child: ListTile(
                leading:
                    Icon(Icons.notifications_active, color: colors.primary),
                title: Text(a['description'] ?? ''),
                subtitle: Text(a['timestamp'] ?? ''),
              ),
            )),
      ],
    );
  }
}
