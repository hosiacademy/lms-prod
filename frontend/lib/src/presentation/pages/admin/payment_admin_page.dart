// lib/src/presentation/pages/admin/payment_admin_page.dart

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:fl_chart/fl_chart.dart';
import 'package:intl/intl.dart';
import '../../../core/api/api_client.dart';
import '../../../core/services/auth_service.dart';
import '../../../core/services/currency_service.dart';
import '../../widgets/headers/dashboard_header.dart';

/// **Payment Operations Admin Dashboard - OPTIMIZED**
/// 
/// Comprehensive dashboard for Payment Administrators managing:
/// - In-office cash payments and verification
/// - Provisional enrollments (cash pending & learnership verification)
/// - Sales & Marketing analytics
/// - Country-filtered operations (based on role assignment)
/// 
/// **Key Features:**
/// 1. Country-based filtering from role assignment
/// 2. Cash payment verification workflow
/// 3. Provisional enrollment management
/// 4. Marketing lead tracking and conversion
/// 5. Sales performance analytics
/// 6. Revenue tracking by country, payment method, course type
class PaymentAdminPage extends StatefulWidget {
  const PaymentAdminPage({super.key});

  @override
  State<PaymentAdminPage> createState() => _PaymentAdminPageState();
}

class _PaymentAdminPageState extends State<PaymentAdminPage> {
  bool _isLoading = true;
  String _userName = 'Admin';
  
  // Country filtering from role assignment
  List<Map<String, dynamic>> _allowedCountries = [];
  String? _selectedCountry; // null = all countries

  // Operational Data
  List<Map<String, dynamic>> _provisionalEnrollments = [];
  List<Map<String, dynamic>> _cashPayments = [];
  List<Map<String, dynamic>> _eftPayments = []; // EFT/Bank Transfer payments
  List<Map<String, dynamic>> _verifiedEnrollments = [];
  List<Map<String, dynamic>> _rejectedEnrollments = [];
  Map<String, dynamic> _summaryStats = {};
  
  // Marketing Analytics
  Map<String, dynamic> _marketingStats = {};
  List<Map<String, dynamic>> _wishlistLeads = [];
  List<Map<String, dynamic>> _recentConversions = [];
  
  // Sales Analytics
  Map<String, dynamic> _salesStats = {};
  List<Map<String, dynamic>> _revenueByCountry = [];
  List<Map<String, dynamic>> _revenueByCourseType = [];
  List<Map<String, dynamic>> _paymentMethodBreakdown = [];

  // Failed Provisioning Data
  List<Map<String, dynamic>> _failedProvisioning = [];
  Map<String, dynamic> _failedProvisioningSummary = {};
  String _failedProvisioningStatusFilter = 'all';
  String _failedProvisioningDaysFilter = '30';

  // Date range filter
  DateTime _startDate = DateTime.now().subtract(const Duration(days: 30));
  DateTime _endDate = DateTime.now();

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  Future<void> _loadData() async {
    setState(() => _isLoading = true);
    try {
      final name = await AuthService.getUserName();

      // Load country restrictions from role assignment
      await _loadCountryRestrictions();

      // Load all operational data with country filter
      await _loadOperationalData();

      // Load marketing analytics
      await _loadMarketingAnalytics();

      // Load sales analytics
      await _loadSalesAnalytics();

      // Load failed provisioning data
      await _loadFailedProvisioningData();

      if (mounted) {
        setState(() {
          _userName = name ?? 'Payment Admin';
          _isLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() => _isLoading = false);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error loading data: $e')),
        );
      }
    }
  }

  Future<void> _loadCountryRestrictions() async {
    try {
      // Fetch role assignment with countries of operation
      final roleData = await ApiClient.get('/api/v1/admin/role-assignment/');
      if (roleData.data != null && roleData.data['countries'] != null) {
        setState(() {
          _allowedCountries = List<Map<String, dynamic>>.from(
            roleData.data['countries']
          );
          // Default to first country if only one allowed
          if (_allowedCountries.length == 1) {
            _selectedCountry = _allowedCountries.first['code'];
          }
        });
      }
    } catch (e) {
      debugPrint('Could not load country restrictions: $e');
      // If no restrictions, show all countries
      final countries = await ApiClient.getAfricanCountries();
      setState(() {
        _allowedCountries = countries;
      });
    }
  }

  Future<void> _loadOperationalData() async {
    try {
      final queryParams = <String, dynamic>{};
      if (_selectedCountry != null) {
        queryParams['country'] = _selectedCountry;
      }
      queryParams['start_date'] = DateFormat('yyyy-MM-dd').format(_startDate);
      queryParams['end_date'] = DateFormat('yyyy-MM-dd').format(_endDate);

      final operationalData = await ApiClient.getOperationalAdminData(
        searchQuery: null,
        queryParams: queryParams,
      );

      // Load EFT payments separately
      List<Map<String, dynamic>> eftPayments = [];
      try {
        final eftData = await ApiClient.get('/api/v1/payments/eft/admin/pending/');
        if (eftData.data != null && eftData.data['results'] != null) {
          eftPayments = List<Map<String, dynamic>>.from(eftData.data['results']);
        }
      } catch (e) {
        debugPrint('Could not load EFT payments: $e');
      }

      setState(() {
        _provisionalEnrollments = List<Map<String, dynamic>>.from(
          operationalData['provisional_enrollments'] ?? []
        );
        _cashPayments = List<Map<String, dynamic>>.from(
          operationalData['cash_payments'] ?? []
        );
        _eftPayments = eftPayments;
        _verifiedEnrollments = List<Map<String, dynamic>>.from(
          operationalData['verified_enrollments'] ?? []
        );
        _rejectedEnrollments = List<Map<String, dynamic>>.from(
          operationalData['rejected_enrollments'] ?? []
        );
        _summaryStats = operationalData['summary'] ?? {};
      });
    } catch (e) {
      debugPrint('Error loading operational data: $e');
    }
  }

  Future<void> _loadMarketingAnalytics() async {
    try {
      final queryParams = <String, dynamic>{};
      if (_selectedCountry != null) {
        queryParams['country'] = _selectedCountry;
      }
      
      final marketingData = await ApiClient.getMarketingAnalytics(
        limit: 50,
        queryParams: queryParams,
      );

      setState(() {
        _marketingStats = marketingData['stats'] ?? {};
        _wishlistLeads = List<Map<String, dynamic>>.from(
          marketingData['high_priority_leads'] ?? []
        );
        _recentConversions = List<Map<String, dynamic>>.from(
          marketingData['recent_conversions'] ?? []
        );
      });
    } catch (e) {
      debugPrint('Error loading marketing analytics: $e');
    }
  }

  Future<void> _loadSalesAnalytics() async {
    try {
      final queryParams = <String, dynamic>{};
      if (_selectedCountry != null) {
        queryParams['country'] = _selectedCountry;
      }
      queryParams['start_date'] = DateFormat('yyyy-MM-dd').format(_startDate);
      queryParams['end_date'] = DateFormat('yyyy-MM-dd').format(_endDate);

      final salesData = await ApiClient.getPaymentAdminSalesAnalytics(
        queryParams: queryParams,
      );

      setState(() {
        _salesStats = salesData['stats'] ?? {};
        _revenueByCountry = List<Map<String, dynamic>>.from(
          salesData['revenue_by_country'] ?? []
        );
        _revenueByCourseType = List<Map<String, dynamic>>.from(
          salesData['revenue_by_course_type'] ?? []
        );
        _paymentMethodBreakdown = List<Map<String, dynamic>>.from(
          salesData['payment_method_breakdown'] ?? []
        );
      });
    } catch (e) {
      debugPrint('Error loading sales analytics: $e');
    }
  }

  Future<void> _loadFailedProvisioningData() async {
    try {
      final data = await ApiClient.getFailedProvisioningData(
        status: _failedProvisioningStatusFilter,
        days: _failedProvisioningDaysFilter,
      );

      setState(() {
        _failedProvisioning = List<Map<String, dynamic>>.from(
          data['failed_provisioning'] ?? []
        );
        _failedProvisioningSummary = data['summary'] ?? {};
      });
    } catch (e) {
      debugPrint('Error loading failed provisioning data: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final screenWidth = MediaQuery.of(context).size.width;
    final isMobile = screenWidth < 768;

    return DefaultTabController(
      length: 7,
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
                title: Text('Payment Operations',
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
                userDesignation: 'Payment & Operations Administrator',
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
                child: Column(
                  children: [
                    _buildFiltersBar(colors),
                    _buildTabBar(colors, screenWidth),
                  ],
                ),
              ),
            Expanded(
              child: _isLoading
                  ? const Center(child: CircularProgressIndicator())
                  : TabBarView(
                      children: [
                        _buildDashboardOverview(theme, colors),
                        _buildCashPaymentsView(theme, colors),
                        _buildVerificationView(theme, colors),
                        _buildEnrollmentsView(theme, colors),
                        _buildMarketingView(theme, colors),
                        _buildSalesView(theme, colors),
                        _buildFailedProvisioningView(theme, colors),
                      ],
                    ),
            ),
          ],
        ),
        floatingActionButton: _buildFloatingActions(colors),
      ),
    );
  }

  Widget _buildFiltersBar(ColorScheme colors) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
      decoration: BoxDecoration(
        color: colors.surface,
        border: Border(
          bottom: BorderSide(color: colors.outline.withValues(alpha: 0.1)),
        ),
      ),
      child: Row(
        children: [
          // Country Filter
          if (_allowedCountries.length > 1) ...[
            Text(
              'Country:',
              style: TextStyle(
                fontWeight: FontWeight.bold,
                color: colors.onSurface,
              ),
            ),
            const SizedBox(width: 8),
            Expanded(
              flex: 2,
              child: DropdownButtonFormField<String>(
                value: _selectedCountry,
                decoration: InputDecoration(
                  contentPadding: const EdgeInsets.symmetric(
                    horizontal: 12,
                    vertical: 8,
                  ),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                ),
                items: [
                  const DropdownMenuItem(
                    value: null,
                    child: Text('All Countries'),
                  ),
                  ..._allowedCountries.map((country) => DropdownMenuItem(
                    value: country['code'],
                    child: Text(country['name'] ?? country['code']),
                  )),
                ],
                onChanged: (value) {
                  setState(() => _selectedCountry = value);
                  _loadData();
                },
              ),
            ),
            const SizedBox(width: 16),
          ],
          
          // Date Range Filter
          Text(
            'Period:',
            style: TextStyle(
              fontWeight: FontWeight.bold,
              color: colors.onSurface,
            ),
          ),
          const SizedBox(width: 8),
          Expanded(
            flex: 3,
            child: Row(
              children: [
                Expanded(
                  child: InkWell(
                    onTap: () => _selectDateRange(),
                    child: InputDecorator(
                      decoration: InputDecoration(
                        labelText: 'From',
                        contentPadding: const EdgeInsets.symmetric(
                          horizontal: 12,
                          vertical: 8,
                        ),
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(8),
                        ),
                        suffixIcon: const Icon(Icons.calendar_today, size: 18),
                      ),
                      child: Text(
                        DateFormat('dd MMM').format(_startDate),
                        style: const TextStyle(fontWeight: FontWeight.bold),
                      ),
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                const Icon(Icons.arrow_forward, size: 16),
                const SizedBox(width: 8),
                Expanded(
                  child: InkWell(
                    onTap: () => _selectDateRange(),
                    child: InputDecorator(
                      decoration: InputDecoration(
                        labelText: 'To',
                        contentPadding: const EdgeInsets.symmetric(
                          horizontal: 12,
                          vertical: 8,
                        ),
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(8),
                        ),
                        suffixIcon: const Icon(Icons.calendar_today, size: 18),
                      ),
                      child: Text(
                        DateFormat('dd MMM').format(_endDate),
                        style: const TextStyle(fontWeight: FontWeight.bold),
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
          
          const SizedBox(width: 16),
          
          // Refresh Button
          IconButton(
            onPressed: _loadData,
            icon: const Icon(Icons.refresh),
            tooltip: 'Refresh Data',
          ),
        ],
      ),
    );
  }

  Future<void> _selectDateRange() async {
    final picked = await showDateRangePicker(
      context: context,
      firstDate: DateTime.now().subtract(const Duration(days: 365)),
      lastDate: DateTime.now(),
      initialEntryMode: DatePickerEntryMode.calendar,
    );
    
    if (picked != null) {
      setState(() {
        _startDate = picked.start;
        _endDate = picked.end;
      });
      _loadData();
    }
  }

  Widget _buildTabBar(ColorScheme colors, double screenWidth) {
    final pendingCount = _provisionalEnrollments.length;
    final highPriorityLeads = _wishlistLeads.length;
    
    return Container(
      width: double.infinity,
      padding: EdgeInsets.symmetric(horizontal: screenWidth * 0.02),
      child: TabBar(
        isScrollable: screenWidth < 1200,
        indicatorColor: colors.primary,
        labelColor: colors.primary,
        unselectedLabelColor: colors.onSurface,
        labelPadding: EdgeInsets.symmetric(horizontal: screenWidth < 1200 ? 12 : 16),
        indicatorWeight: 3,
        tabs: [
          const Tab(icon: Icon(Icons.dashboard_rounded, size: 20), text: 'Overview'),
          Tab(
            icon: Badge(
              label: Text('${_cashPayments.length}'),
              isLabelVisible: _cashPayments.isNotEmpty,
              child: const Icon(Icons.money_rounded, size: 20),
            ),
            text: 'Cash Payments',
          ),
          Tab(
            icon: Badge(
              label: pendingCount > 0 ? Text('$pendingCount') : null,
              isLabelVisible: pendingCount > 0,
              child: const Icon(Icons.verified_user_rounded, size: 20),
            ),
            text: 'Verification',
          ),
          const Tab(icon: Icon(Icons.assignment_rounded, size: 20), text: 'Enrollments'),
          Tab(
            icon: Badge(
              label: highPriorityLeads > 0 ? Text('$highPriorityLeads') : null,
              isLabelVisible: highPriorityLeads > 0,
              child: const Icon(Icons.mark_email_read_rounded, size: 20),
            ),
            text: 'Marketing',
          ),
          const Tab(icon: Icon(Icons.trending_up_rounded, size: 20), text: 'Sales'),
          Tab(
            icon: Badge(
              label: _failedProvisioningSummary['pending_review'] != null &&
                      (_failedProvisioningSummary['pending_review'] as int) > 0
                  ? Text('${_failedProvisioningSummary['pending_review']}')
                  : null,
              isLabelVisible: _failedProvisioningSummary['pending_review'] != null &&
                  (_failedProvisioningSummary['pending_review'] as int) > 0,
              child: const Icon(Icons.error_outline_rounded, size: 20),
            ),
            text: 'Failed Provisioning',
          ),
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
              'PAYMENT OPERATIONS',
              style: theme.textTheme.labelSmall?.copyWith(
                color: colors.onSurface,
                fontWeight: FontWeight.bold,
                letterSpacing: 2,
              ),
            ),
          ),
          _buildDrawerItem(context, Icons.dashboard_rounded, 'Overview', 0),
          _buildDrawerItem(context, Icons.money_rounded, 'Cash Payments', 1),
          _buildDrawerItem(context, Icons.verified_user_rounded, 'Verification', 2),
          _buildDrawerItem(context, Icons.assignment_rounded, 'Enrollments', 3),
          const Divider(),
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            child: Text(
              'MARKETING & SALES',
              style: theme.textTheme.labelSmall?.copyWith(
                color: colors.onSurface,
                fontWeight: FontWeight.bold,
                letterSpacing: 2,
              ),
            ),
          ),
          _buildDrawerItem(context, Icons.mark_email_read_rounded, 'Marketing', 4),
          _buildDrawerItem(context, Icons.trending_up_rounded, 'Sales', 5),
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

  Widget _buildFloatingActions(ColorScheme colors) {
    return Column(
      mainAxisAlignment: MainAxisAlignment.end,
      children: [
        FloatingActionButton.small(
          heroTag: 'export',
          onPressed: _exportReport,
          backgroundColor: colors.secondary,
          foregroundColor: colors.onSecondary,
          child: const Icon(Icons.download),
        ),
        const SizedBox(height: 8),
        FloatingActionButton.small(
          heroTag: 'refresh',
          onPressed: _loadData,
          backgroundColor: colors.primary,
          foregroundColor: colors.onPrimary,
          child: const Icon(Icons.refresh),
        ),
      ],
    );
  }

  // ──────────────────────────────────────────────────────────────────────────
  // TAB 1: DASHBOARD OVERVIEW
  // ──────────────────────────────────────────────────────────────────────────

  Widget _buildDashboardOverview(ThemeData theme, ColorScheme colors) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Payment Operations Overview',
                    style: theme.textTheme.headlineSmall?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  Text(
                    _selectedCountry != null
                        ? 'Country: ${_getCountryName(_selectedCountry!)}'
                        : 'All Countries',
                    style: theme.textTheme.bodyMedium?.copyWith(
                      color: colors.onSurfaceVariant,
                    ),
                  ),
                ],
              ),
              FilledButton.icon(
                onPressed: _loadData,
                icon: const Icon(Icons.refresh),
                label: const Text('Refresh'),
              ),
            ],
          ),
          const SizedBox(height: 24),
          
          // KPI Cards
          _buildKPICardsGrid(theme, colors),
          const SizedBox(height: 32),
          
          // Charts Row
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                flex: 2,
                child: _buildRevenueTrendChart(theme, colors),
              ),
              const SizedBox(width: 24),
              Expanded(
                child: _buildPaymentMethodPieChart(theme, colors),
              ),
            ],
          ),
          const SizedBox(height: 32),
          
          // Recent Activity
          _buildRecentActivitySection(theme, colors),
        ],
      ),
    );
  }

  Widget _buildKPICardsGrid(ThemeData theme, ColorScheme colors) {
    final totalRevenue = _summaryStats['total_revenue'] ?? 0.0;
    final pendingCash = _cashPayments.length;
    final pendingEft = _eftPayments.length;
    final pendingVerification = _provisionalEnrollments.length;
    final verifiedToday = _verifiedEnrollments
        .where((e) => _isToday(e['verified_at']))
        .length;
    final conversionRate = _marketingStats['conversion_rate'] ?? 0.0;
    final totalLeads = _marketingStats['total_leads'] ?? 0;

    return GridView.count(
      crossAxisCount: MediaQuery.of(context).size.width > 1200 ? 6 : 3,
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
          'Cash Pending',
          '$pendingCash',
          Icons.money_rounded,
          Colors.orange,
          colors,
        ),
        _buildKPICard(
          'EFT Pending',
          '$pendingEft',
          Icons.account_balance_rounded,
          Colors.blue,
          colors,
        ),
        _buildKPICard(
          'Awaiting Verification',
          '$pendingVerification',
          Icons.verified_user_rounded,
          Colors.blue,
          colors,
        ),
        _buildKPICard(
          'Verified Today',
          '$verifiedToday',
          Icons.check_circle_rounded,
          Colors.green,
          colors,
        ),
        _buildKPICard(
          'Conversion Rate',
          '${conversionRate.toStringAsFixed(1)}%',
          Icons.trending_up_rounded,
          Colors.purple,
          colors,
        ),
        _buildKPICard(
          'Total Leads',
          '$totalLeads',
          Icons.mark_email_read_rounded,
          Colors.teal,
          colors,
        ),
      ],
    );
  }

  Widget _buildKPICard(
    String label,
    String value,
    IconData icon,
    Color color,
    ColorScheme colors,
  ) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: colors.surface,
        borderRadius: BorderRadius.circular(16),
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
            ],
          ),
          const SizedBox(height: 12),
          Text(
            value,
            style: const TextStyle(
              fontSize: 24,
              fontWeight: FontWeight.bold,
            ),
          ),
          Text(
            label,
            style: TextStyle(
              fontSize: 12,
              color: colors.onSurfaceVariant,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildRevenueTrendChart(ThemeData theme, ColorScheme colors) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Revenue Trend (30 Days)',
              style: theme.textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 24),
            SizedBox(
              height: 250,
              child: _buildLineChart(colors),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildLineChart(ColorScheme colors) {
    // Mock data - replace with actual API data
    final spots = List.generate(30, (index) {
      return FlSpot(
        index.toDouble(),
        (1000 + index * 100 + (index % 5) * 200).toDouble(),
      );
    });

    return LineChart(
      LineChartData(
        gridData: FlGridData(
          show: true,
          drawVerticalLine: true,
          horizontalInterval: 500,
          verticalInterval: 5,
        ),
        titlesData: FlTitlesData(
          leftTitles: AxisTitles(
            sideTitles: SideTitles(
              showTitles: true,
              reservedSize: 50,
              getTitlesWidget: (value, meta) {
                return Text(
                  '\$${(value / 1000).toStringAsFixed(0)}k',
                  style: const TextStyle(fontSize: 10),
                );
              },
            ),
          ),
          bottomTitles: AxisTitles(
            sideTitles: SideTitles(
              showTitles: true,
              reservedSize: 30,
              interval: 5,
              getTitlesWidget: (value, meta) {
                return Text(
                  'D${value.toInt()}',
                  style: const TextStyle(fontSize: 10),
                );
              },
            ),
          ),
          topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
          rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        ),
        borderData: FlBorderData(show: false),
        lineBarsData: [
          LineChartBarData(
            spots: spots,
            isCurved: true,
            color: colors.primary,
            barWidth: 3,
            isStrokeCapRound: true,
            dotData: FlDotData(show: false),
            belowBarData: BarAreaData(
              show: true,
              color: colors.primary.withValues(alpha: 0.1),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildPaymentMethodPieChart(ThemeData theme, ColorScheme colors) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Payment Methods',
              style: theme.textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 24),
            Expanded(
              child: _buildPieChart(colors),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildPieChart(ColorScheme colors) {
    return PieChart(
      PieChartData(
        sections: [
          PieChartSectionData(
            value: 45,
            title: 'Card\n45%',
            color: colors.primary,
            radius: 80,
            titleStyle: const TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.bold,
              color: Colors.white,
            ),
          ),
          PieChartSectionData(
            value: 30,
            title: 'Cash\n30%',
            color: colors.secondary,
            radius: 80,
            titleStyle: const TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.bold,
              color: Colors.white,
            ),
          ),
          PieChartSectionData(
            value: 15,
            title: 'Mobile\n15%',
            color: Colors.orange,
            radius: 80,
            titleStyle: const TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.bold,
              color: Colors.white,
            ),
          ),
          PieChartSectionData(
            value: 10,
            title: 'Bank\n10%',
            color: Colors.green,
            radius: 80,
            titleStyle: const TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.bold,
              color: Colors.white,
            ),
          ),
        ],
        sectionsSpace: 2,
        centerSpaceRadius: 40,
      ),
    );
  }

  Widget _buildRecentActivitySection(ThemeData theme, ColorScheme colors) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Recent Activity',
              style: theme.textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 16),
            ..._cashPayments.take(5).map((payment) => ListTile(
              leading: CircleAvatar(
                backgroundColor: Colors.orange.withValues(alpha: 0.1),
                child: const Icon(Icons.money_rounded, color: Colors.orange),
              ),
              title: Text(payment['learner_name'] ?? 'Unknown'),
              subtitle: Text('Course: ${payment['course_title'] ?? 'N/A'}'),
              trailing: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                crossAxisAlignment: CrossAxisAlignment.end,
                children: [
                  Text(
                    CurrencyService.instance.formatPrice(
                      payment['amount'] ?? 0,
                    ),
                    style: const TextStyle(fontWeight: FontWeight.bold),
                  ),
                  Text(
                    DateFormat('dd MMM').format(
                      DateTime.parse(payment['created_at'] ?? DateTime.now().toIso8601String()),
                    ),
                    style: TextStyle(fontSize: 10, color: colors.onSurfaceVariant),
                  ),
                ],
              ),
            )),
          ],
        ),
      ),
    );
  }

  // ──────────────────────────────────────────────────────────────────────────
  // TAB 2: PAYMENTS (CASH + IN-PERSON + ONLINE EFT)
  // ──────────────────────────────────────────────────────────────────────────

  Widget _buildCashPaymentsView(ThemeData theme, ColorScheme colors) {
    // Combine cash payments and EFT payments
    final allPayments = [
      ..._cashPayments.map((p) => {...p, 'payment_method': 'cash'}),
      ..._eftPayments.map((p) => {...p, 'payment_method': 'eft_online'}),
    ];

    if (allPayments.isEmpty) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.payment_rounded, size: 80, color: colors.onSurfaceVariant),
            const SizedBox(height: 16),
            Text(
              'No pending payments',
              style: theme.textTheme.titleLarge,
            ),
            const SizedBox(height: 8),
            Text(
              'Cash, EFT, and in-person payments will appear here',
              style: theme.textTheme.bodyMedium?.copyWith(
                color: colors.onSurfaceVariant,
              ),
            ),
          ],
        ),
      );
    }

    return ListView.builder(
      padding: const EdgeInsets.all(24),
      itemCount: allPayments.length,
      itemBuilder: (context, index) {
        final payment = allPayments[index];
        final isEft = payment['payment_method'] == 'eft_online';
        
        return Card(
          margin: const EdgeInsets.only(bottom: 16),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              children: [
                Row(
                  children: [
                    CircleAvatar(
                      backgroundColor: isEft 
                          ? colors.secondary.withValues(alpha: 0.1)
                          : colors.primary.withValues(alpha: 0.1),
                      child: Icon(
                        isEft ? Icons.account_balance : Icons.money,
                        color: isEft ? colors.secondary : colors.primary,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            payment['learner_name'] ?? payment['customer_name'] ?? 'Unknown',
                            style: const TextStyle(fontWeight: FontWeight.bold),
                          ),
                          Text(
                            payment['course_title'] ?? payment['program_title'] ?? 'N/A',
                            style: TextStyle(
                              fontSize: 12,
                              color: colors.onSurfaceVariant,
                            ),
                          ),
                        ],
                      ),
                    ),
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                      decoration: BoxDecoration(
                        color: isEft ? colors.secondary.withValues(alpha: 0.1) : Colors.orange.withValues(alpha: 0.1),
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(
                            isEft ? Icons.account_balance : Icons.money,
                            size: 12,
                            color: isEft ? colors.secondary : Colors.orange,
                          ),
                          const SizedBox(width: 4),
                          Text(
                            isEft ? 'EFT Online' : 'Cash/In-Person',
                            style: TextStyle(
                              fontSize: 10,
                              fontWeight: FontWeight.bold,
                              color: isEft ? colors.secondary : Colors.orange,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Email: ${payment['email'] ?? payment['customer_email'] ?? 'N/A'}',
                            style: TextStyle(fontSize: 12, color: colors.onSurfaceVariant),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            'Phone: ${payment['phone'] ?? payment['customer_phone'] ?? 'N/A'}',
                            style: TextStyle(fontSize: 12, color: colors.onSurfaceVariant),
                          ),
                        ],
                      ),
                    ),
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.end,
                      children: [
                        Text(
                          CurrencyService.instance.formatPrice(payment['amount'] ?? 0),
                          style: TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                            color: Colors.green,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          'Ref: ${payment['reference_code'] ?? payment['reference']}',
                          style: TextStyle(fontSize: 10, color: colors.onSurfaceVariant),
                        ),
                      ],
                    ),
                  ],
                ),
                if (isEft) ...[
                  const SizedBox(height: 12),
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: colors.secondary.withValues(alpha: 0.05),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(color: colors.secondary.withValues(alpha: 0.2)),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Bank Transfer Details',
                          style: TextStyle(
                            fontSize: 12,
                            fontWeight: FontWeight.bold,
                            color: colors.secondary,
                          ),
                        ),
                        const SizedBox(height: 8),
                        if (payment['bank_details_submitted'] == true) ...[
                          Text(
                            '✓ Customer submitted bank details',
                            style: TextStyle(fontSize: 11, color: colors.secondary),
                          ),
                        ],
                        if (payment['proof_of_payment_uploaded'] == true) ...[
                          const SizedBox(height: 4),
                          Text(
                            '✓ Proof of payment uploaded',
                            style: TextStyle(fontSize: 11, color: colors.secondary),
                          ),
                        ],
                        if (payment['time_remaining'] != null) ...[
                          const SizedBox(height: 4),
                          Text(
                            '⏱ ${payment['time_remaining']}',
                            style: TextStyle(
                              fontSize: 11,
                              color: payment['is_expired'] == true ? Colors.red : Colors.orange,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ],
                      ],
                    ),
                  ),
                ],
                const Divider(height: 24),
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                  children: [
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: () => _verifyPayment(payment, 'verified'),
                        icon: const Icon(Icons.check, color: Colors.green),
                        label: const Text('Verify', style: TextStyle(color: Colors.green)),
                        style: OutlinedButton.styleFrom(
                          side: const BorderSide(color: Colors.green),
                          padding: const EdgeInsets.symmetric(vertical: 12),
                        ),
                      ),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: () => _verifyPayment(payment, 'rejected'),
                        icon: const Icon(Icons.close, color: Colors.red),
                        label: const Text('Reject', style: TextStyle(color: Colors.red)),
                        style: OutlinedButton.styleFrom(
                          side: const BorderSide(color: Colors.red),
                          padding: const EdgeInsets.symmetric(vertical: 12),
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  // Verification method for both Cash and EFT payments
  Future<void> _verifyPayment(Map<String, dynamic> payment, String status) async {
    final isEft = payment['payment_method'] == 'eft_online';
    final reference = payment['reference_code'] ?? payment['reference'];
    
    try {
      final confirm = await showDialog<bool>(
        context: context,
        builder: (context) => AlertDialog(
          title: Text(status == 'verified' ? 'Verify Payment' : 'Reject Payment'),
          content: Text(
            status == 'verified'
                ? 'Confirm you have verified this payment in your bank statement?\n\nReference: $reference'
                : 'Are you sure you want to reject this payment?\n\nReference: $reference',
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: const Text('Cancel'),
            ),
            FilledButton(
              onPressed: () => Navigator.pop(context, true),
              child: Text(status == 'verified' ? 'Verify' : 'Reject',
                style: TextStyle(
                  color: status == 'verified' ? Colors.green : Colors.red,
                ),
              ),
            ),
          ],
        ),
      );

      if (confirm != true) return;

      if (isEft) {
        // Verify EFT payment via API
        await ApiClient.post(
          '/api/v1/payments/admin/eft/verify/$reference/',
          data: {'notes': 'Verified by admin via payment dashboard'},
        );
      } else {
        // Verify cash/in-person payment
        await ApiClient.post(
          '/api/v1/payments/admin/verify/${payment['id']}/',
          data: {
            'status': status,
            'notes': 'Verified by admin via payment dashboard',
            'payment_method': 'cash',
          },
        );
      }

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Payment ${status == 'verified' ? 'verified' : 'rejected'} successfully'),
            backgroundColor: status == 'verified' ? Colors.green : Colors.red,
          ),
        );
        _loadData();
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Error: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  // ──────────────────────────────────────────────────────────────────────────
  // TAB 3: VERIFICATION QUEUE
  // ──────────────────────────────────────────────────────────────────────────

  Widget _buildVerificationView(ThemeData theme, ColorScheme colors) {
    if (_provisionalEnrollments.isEmpty) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.verified_user_rounded, size: 80, color: colors.onSurfaceVariant),
            const SizedBox(height: 16),
            Text(
              'All enrollments verified',
              style: theme.textTheme.titleLarge,
            ),
          ],
        ),
      );
    }

    return ListView.builder(
      padding: const EdgeInsets.all(24),
      itemCount: _provisionalEnrollments.length,
      itemBuilder: (context, index) {
        final enrollment = _provisionalEnrollments[index];
        final isLearnership = enrollment['enrollment_type'] == 'learnership';
        final expiryDate = DateTime.parse(
          enrollment['expires_at'] ?? DateTime.now().toIso8601String(),
        );
        final isExpiringSoon = expiryDate.difference(DateTime.now()).inDays < 3;

        return Card(
          margin: const EdgeInsets.only(bottom: 16),
          color: isExpiringSoon ? Colors.orange.withValues(alpha: 0.05) : null,
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              children: [
                Row(
                  children: [
                    CircleAvatar(
                      backgroundColor: isLearnership ? colors.secondary.withValues(alpha: 0.1) : colors.primary.withValues(alpha: 0.1),
                      child: Icon(
                        isLearnership ? Icons.school : Icons.money,
                        color: isLearnership ? colors.secondary : colors.primary,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            enrollment['learner_name'] ?? 'Unknown',
                            style: const TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          Text(
                            enrollment['course_title'] ?? 'N/A',
                            style: TextStyle(
                              fontSize: 12,
                              color: colors.onSurfaceVariant,
                            ),
                          ),
                        ],
                      ),
                    ),
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                      decoration: BoxDecoration(
                        color: isLearnership ? colors.secondary.withValues(alpha: 0.1) : Colors.orange.withValues(alpha: 0.1),
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Text(
                        isLearnership ? 'Learnership' : 'Cash',
                        style: TextStyle(
                          fontSize: 10,
                          fontWeight: FontWeight.bold,
                          color: isLearnership ? colors.secondary : Colors.orange,
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Icon(Icons.access_time, size: 14, color: colors.onSurfaceVariant),
                    const SizedBox(width: 4),
                    Text(
                      'Expires: ${DateFormat('dd MMM yyyy').format(expiryDate)}',
                      style: TextStyle(
                        fontSize: 12,
                        color: isExpiringSoon ? Colors.orange : colors.onSurfaceVariant,
                        fontWeight: isExpiringSoon ? FontWeight.bold : FontWeight.normal,
                      ),
                    ),
                  ],
                ),
                if (enrollment['verification_notes'] != null &&
                    enrollment['verification_notes'].toString().isNotEmpty) ...[
                  const SizedBox(height: 8),
                  Text(
                    'Notes: ${enrollment['verification_notes']}',
                    style: TextStyle(
                      fontSize: 12,
                      color: colors.onSurfaceVariant,
                      fontStyle: FontStyle.italic,
                    ),
                  ),
                ],
                const Divider(height: 24),
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                  children: [
                    Expanded(
                      child: FilledButton.icon(
                        onPressed: () => _verifyProvisionalEnrollment(
                          enrollment['id'],
                          'confirmed',
                        ),
                        icon: const Icon(Icons.check),
                        label: const Text('Confirm'),
                        style: FilledButton.styleFrom(
                          backgroundColor: Colors.green,
                          padding: const EdgeInsets.symmetric(vertical: 12),
                        ),
                      ),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: () => _showRejectionDialog(enrollment),
                        icon: const Icon(Icons.close, color: Colors.red),
                        label: const Text('Reject', style: TextStyle(color: Colors.red)),
                        style: OutlinedButton.styleFrom(
                          side: const BorderSide(color: Colors.red),
                          padding: const EdgeInsets.symmetric(vertical: 12),
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  // ──────────────────────────────────────────────────────────────────────────
  // TAB 4: ENROLLMENTS HISTORY
  // ──────────────────────────────────────────────────────────────────────────

  Widget _buildEnrollmentsView(ThemeData theme, ColorScheme colors) {
    return Column(
      children: [
        // Summary Cards
        Container(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              Expanded(
                child: _buildSummaryCard(
                  'Verified',
                  _verifiedEnrollments.length.toString(),
                  Colors.green,
                  Icons.check_circle_rounded,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSummaryCard(
                  'Rejected',
                  _rejectedEnrollments.length.toString(),
                  Colors.red,
                  Icons.cancel_rounded,
                ),
              ),
            ],
          ),
        ),
        // List
        Expanded(
          child: ListView.builder(
            padding: const EdgeInsets.all(24),
            itemCount: _verifiedEnrollments.length,
            itemBuilder: (context, index) {
              final enrollment = _verifiedEnrollments[index];
              return Card(
                margin: const EdgeInsets.only(bottom: 12),
                child: ListTile(
                  leading: CircleAvatar(
                    backgroundColor: Colors.green.withValues(alpha: 0.1),
                    child: const Icon(Icons.check_circle, color: Colors.green),
                  ),
                  title: Text(enrollment['learner_name'] ?? 'Unknown'),
                  subtitle: Text(enrollment['course_title'] ?? 'N/A'),
                  trailing: Text(
                    DateFormat('dd MMM yyyy').format(
                      DateTime.parse(
                        enrollment['verified_at'] ?? DateTime.now().toIso8601String(),
                      ),
                    ),
                  ),
                ),
              );
            },
          ),
        ),
      ],
    );
  }

  Widget _buildSummaryCard(String label, String value, Color color, IconData icon) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: color.withValues(alpha: 0.3)),
      ),
      child: Row(
        children: [
          Icon(icon, color: color, size: 32),
          const SizedBox(width: 16),
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                value,
                style: TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                  color: color,
                ),
              ),
              Text(
                label,
                style: TextStyle(
                  fontSize: 12,
                  color: color,
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  // ──────────────────────────────────────────────────────────────────────────
  // TAB 5: MARKETING ANALYTICS
  // ──────────────────────────────────────────────────────────────────────────

  Widget _buildMarketingView(ThemeData theme, ColorScheme colors) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Marketing & Lead Management',
            style: theme.textTheme.headlineSmall?.copyWith(
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 24),
          
          // Marketing KPIs
          _buildMarketingKPICards(theme, colors),
          const SizedBox(height: 32),
          
          // High Priority Leads
          _buildHighPriorityLeadsTable(theme, colors),
          const SizedBox(height: 32),
          
          // Recent Conversions
          _buildRecentConversionsTable(theme, colors),
        ],
      ),
    );
  }

  Widget _buildMarketingKPICards(ThemeData theme, ColorScheme colors) {
    return GridView.count(
      crossAxisCount: MediaQuery.of(context).size.width > 1200 ? 4 : 2,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      crossAxisSpacing: 16,
      mainAxisSpacing: 16,
      childAspectRatio: 1.5,
      children: [
        _buildKPICard(
          'Total Leads',
          '${_marketingStats['total_leads'] ?? 0}',
          Icons.mark_email_read_rounded,
          Colors.blue,
          colors,
        ),
        _buildKPICard(
          'High Priority',
          '${_marketingStats['high_priority_leads'] ?? 0}',
          Icons.priority_high_rounded,
          Colors.orange,
          colors,
        ),
        _buildKPICard(
          'Cart Conversion',
          '${(_marketingStats['cart_conversion_rate'] ?? 0.0).toStringAsFixed(1)}%',
          Icons.shopping_cart_rounded,
          Colors.green,
          colors,
        ),
        _buildKPICard(
          'Enrollment Conversion',
          '${(_marketingStats['enrollment_conversion_rate'] ?? 0.0).toStringAsFixed(1)}%',
          Icons.school_rounded,
          Colors.purple,
          colors,
        ),
      ],
    );
  }

  Widget _buildHighPriorityLeadsTable(ThemeData theme, ColorScheme colors) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'High Priority Leads',
              style: theme.textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 16),
            if (_wishlistLeads.isEmpty)
              const Padding(
                padding: EdgeInsets.all(32),
                child: Center(child: Text('No high priority leads')),
              )
            else
              ..._wishlistLeads.map((lead) => ListTile(
                leading: CircleAvatar(
                  backgroundColor: Colors.orange.withValues(alpha: 0.1),
                  child: const Icon(Icons.priority_high_rounded, color: Colors.orange),
                ),
                title: Text(lead['learner_name'] ?? 'Unknown'),
                subtitle: Text(
                  '${lead['course_title']} • ${lead['interest_level']} interest',
                ),
                trailing: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  crossAxisAlignment: CrossAxisAlignment.end,
                  children: [
                    Text(
                      '${lead['days_waiting']} days',
                      style: TextStyle(
                        fontWeight: FontWeight.bold,
                        color: lead['days_waiting'] > 7 ? Colors.red : Colors.orange,
                      ),
                    ),
                    Text(
                      'Waiting',
                      style: TextStyle(fontSize: 10, color: colors.onSurfaceVariant),
                    ),
                  ],
                ),
              )),
          ],
        ),
      ),
    );
  }

  Widget _buildRecentConversionsTable(ThemeData theme, ColorScheme colors) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Recent Conversions',
              style: theme.textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 16),
            if (_recentConversions.isEmpty)
              const Padding(
                padding: EdgeInsets.all(32),
                child: Center(child: Text('No recent conversions')),
              )
            else
              ..._recentConversions.map((conversion) => ListTile(
                leading: CircleAvatar(
                  backgroundColor: Colors.green.withValues(alpha: 0.1),
                  child: const Icon(Icons.check_circle_rounded, color: Colors.green),
                ),
                title: Text(conversion['learner_name'] ?? 'Unknown'),
                subtitle: Text(conversion['course_title'] ?? 'N/A'),
                trailing: Text(
                  DateFormat('dd MMM').format(
                    DateTime.parse(
                      conversion['converted_at'] ?? DateTime.now().toIso8601String(),
                    ),
                  ),
                ),
              )),
          ],
        ),
      ),
    );
  }

  // ──────────────────────────────────────────────────────────────────────────
  // TAB 6: SALES ANALYTICS
  // ──────────────────────────────────────────────────────────────────────────

  Widget _buildSalesView(ThemeData theme, ColorScheme colors) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Sales Performance Analytics',
            style: theme.textTheme.headlineSmall?.copyWith(
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 24),
          
          // Sales KPIs
          _buildSalesKPICards(theme, colors),
          const SizedBox(height: 32),
          
          // Revenue by Country
          _buildRevenueByCountryChart(theme, colors),
          const SizedBox(height: 32),
          
          // Revenue by Course Type
          _buildRevenueByCourseTypeChart(theme, colors),
        ],
      ),
    );
  }

  Widget _buildSalesKPICards(ThemeData theme, ColorScheme colors) {
    final totalSales = _salesStats['total_revenue'] ?? 0.0;
    final totalTransactions = _salesStats['total_transactions'] ?? 0;
    final avgOrderValue = _salesStats['avg_order_value'] ?? 0.0;
    final refundRate = _salesStats['refund_rate'] ?? 0.0;

    return GridView.count(
      crossAxisCount: MediaQuery.of(context).size.width > 1200 ? 4 : 2,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      crossAxisSpacing: 16,
      mainAxisSpacing: 16,
      childAspectRatio: 1.5,
      children: [
        _buildKPICard(
          'Total Sales',
          CurrencyService.instance.formatPrice(totalSales),
          Icons.trending_up_rounded,
          Colors.green,
          colors,
        ),
        _buildKPICard(
          'Transactions',
          totalTransactions.toString(),
          Icons.receipt_long_rounded,
          Colors.blue,
          colors,
        ),
        _buildKPICard(
          'Avg Order Value',
          CurrencyService.instance.formatPrice(avgOrderValue),
          Icons.shopping_bag_rounded,
          Colors.purple,
          colors,
        ),
        _buildKPICard(
          'Refund Rate',
          '${refundRate.toStringAsFixed(1)}%',
          Icons.arrow_back,
          Colors.orange,
          colors,
        ),
      ],
    );
  }

  Widget _buildRevenueByCountryChart(ThemeData theme, ColorScheme colors) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Revenue by Country',
              style: theme.textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 24),
            if (_revenueByCountry.isEmpty)
              const Padding(
                padding: EdgeInsets.all(32),
                child: Center(child: Text('No revenue data by country')),
              )
            else
              ..._revenueByCountry.map((item) => Padding(
                padding: const EdgeInsets.only(bottom: 16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text(
                          item['country_name'] ?? 'Unknown',
                          style: const TextStyle(fontWeight: FontWeight.bold),
                        ),
                        Text(
                          CurrencyService.instance.formatPrice(
                            item['revenue'] ?? 0,
                          ),
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            color: colors.primary,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    LinearProgressIndicator(
                      value: (item['percentage'] ?? 0) / 100,
                      backgroundColor: colors.surfaceContainerHighest,
                      valueColor: AlwaysStoppedAnimation(colors.primary),
                      borderRadius: BorderRadius.circular(4),
                      minHeight: 8,
                    ),
                    Text(
                      '${item['percentage'].toStringAsFixed(1)}% of total',
                      style: TextStyle(
                        fontSize: 12,
                        color: colors.onSurfaceVariant,
                      ),
                    ),
                  ],
                ),
              )),
          ],
        ),
      ),
    );
  }

  Widget _buildRevenueByCourseTypeChart(ThemeData theme, ColorScheme colors) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Revenue by Course Type',
              style: theme.textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 24),
            if (_revenueByCourseType.isEmpty)
              const Padding(
                padding: EdgeInsets.all(32),
                child: Center(child: Text('No revenue data by course type')),
              )
            else
              SizedBox(
                height: 200,
                child: Row(
                  children: [
                    Expanded(
                      child: PieChart(
                        PieChartData(
                          sections: _revenueByCourseType.map((item) => PieChartSectionData(
                            value: item['revenue'] ?? 0,
                            title: '${item['type'] ?? 'Unknown'}\n${item['percentage'].toStringAsFixed(0)}%',
                            color: _getCourseTypeColor(item['type']),
                            radius: 80,
                            titleStyle: const TextStyle(
                              fontSize: 11,
                              fontWeight: FontWeight.bold,
                              color: Colors.white,
                            ),
                          )).toList(),
                          sectionsSpace: 2,
                          centerSpaceRadius: 40,
                        ),
                      ),
                    ),
                    const SizedBox(width: 24),
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: _revenueByCourseType.map((item) => Padding(
                        padding: const EdgeInsets.only(bottom: 8),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Container(
                              width: 16,
                              height: 16,
                              decoration: BoxDecoration(
                                color: _getCourseTypeColor(item['type']),
                                shape: BoxShape.circle,
                              ),
                            ),
                            const SizedBox(width: 8),
                            Text(
                              '${item['type'] ?? 'Unknown'}: ${CurrencyService.instance.formatPrice(item['revenue'] ?? 0)}',
                              style: const TextStyle(fontSize: 12),
                            ),
                          ],
                        ),
                      )).toList(),
                    ),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }

  Color _getCourseTypeColor(String? type) {
    switch (type?.toLowerCase()) {
      case 'masterclass':
        return Colors.blue;
      case 'learnership':
        return Colors.purple;
      case 'industry':
      case 'industry training':
        return Colors.green;
      case 'aicerts':
        return Colors.orange;
      default:
        return Colors.grey;
    }
  }

  Widget _buildFailedProvisioningView(ThemeData theme, ColorScheme colors) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Failed Provisioning Management',
            style: theme.textTheme.headlineSmall?.copyWith(
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'Review and retry failed enrollment provisioning after successful payments',
            style: theme.textTheme.bodyMedium?.copyWith(
              color: colors.onSurface.withOpacity(0.7),
            ),
          ),
          const SizedBox(height: 24),

          // Summary Statistics
          _buildFailedProvisioningSummary(theme, colors),
          const SizedBox(height: 32),

          // Filters
          _buildFailedProvisioningFilters(theme, colors),
          const SizedBox(height: 24),

          // Failed Provisioning Table
          _buildFailedProvisioningTable(theme, colors),
        ],
      ),
    );
  }

  Widget _buildFailedProvisioningSummary(ThemeData theme, ColorScheme colors) {
    final totalSuccessful = _failedProvisioningSummary['total_successful_payments'] ?? 0;
    final totalProvisioned = _failedProvisioningSummary['total_provisioned'] ?? 0;
    final totalFailed = _failedProvisioningSummary['total_failed'] ?? 0;
    final pendingReview = _failedProvisioningSummary['pending_review'] ?? 0;
    final successRate = _failedProvisioningSummary['success_rate'] ?? 0.0;
    final failureRate = _failedProvisioningSummary['failure_rate'] ?? 0.0;

    return GridView.count(
      crossAxisCount: MediaQuery.of(context).size.width > 1200 ? 6 : 3,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      crossAxisSpacing: 16,
      mainAxisSpacing: 16,
      childAspectRatio: 1.5,
      children: [
        _buildKPICard(
          'Total Successful Payments',
          totalSuccessful.toString(),
          Icons.check_circle_outline_rounded,
          Colors.green,
          colors,
        ),
        _buildKPICard(
          'Successfully Provisioned',
          totalProvisioned.toString(),
          Icons.verified_rounded,
          Colors.blue,
          colors,
        ),
        _buildKPICard(
          'Failed After Retries',
          totalFailed.toString(),
          Icons.error_outline_rounded,
          Colors.red,
          colors,
        ),
        _buildKPICard(
          'Pending Review',
          pendingReview.toString(),
          Icons.pending_actions_rounded,
          Colors.orange,
          colors,
        ),
        _buildKPICard(
          'Success Rate',
          '${successRate.toStringAsFixed(1)}%',
          Icons.trending_up_rounded,
          Colors.green,
          colors,
        ),
        _buildKPICard(
          'Failure Rate',
          '${failureRate.toStringAsFixed(1)}%',
          Icons.trending_down_rounded,
          Colors.red,
          colors,
        ),
      ],
    );
  }

  Widget _buildFailedProvisioningFilters(ThemeData theme, ColorScheme colors) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            Text(
              'Status:',
              style: theme.textTheme.labelLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(width: 8),
            SegmentedButton<String>(
              segments: const [
                ButtonSegment(value: 'all', label: Text('All')),
                ButtonSegment(value: 'pending_review', label: Text('Pending')),
                ButtonSegment(value: 'retry_failed', label: Text('Failed')),
                ButtonSegment(value: 'resolved', label: Text('Resolved')),
              ],
              selected: {_failedProvisioningStatusFilter},
              onSelectionChanged: (Set<String> selection) {
                setState(() {
                  _failedProvisioningStatusFilter = selection.first;
                });
                _loadFailedProvisioningData();
              },
            ),
            const SizedBox(width: 24),
            Text(
              'Period:',
              style: theme.textTheme.labelLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(width: 8),
            SegmentedButton<String>(
              segments: const [
                ButtonSegment(value: '7', label: Text('7D')),
                ButtonSegment(value: '30', label: Text('30D')),
                ButtonSegment(value: '90', label: Text('90D')),
              ],
              selected: {_failedProvisioningDaysFilter},
              onSelectionChanged: (Set<String> selection) {
                setState(() {
                  _failedProvisioningDaysFilter = selection.first;
                });
                _loadFailedProvisioningData();
              },
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildFailedProvisioningTable(ThemeData theme, ColorScheme colors) {
    if (_failedProvisioning.isEmpty) {
      return Card(
        child: Padding(
          padding: const EdgeInsets.all(48),
          child: Center(
            child: Column(
              children: [
                Icon(
                  Icons.check_circle_outline_rounded,
                  size: 64,
                  color: colors.primary.withOpacity(0.5),
                ),
                const SizedBox(height: 16),
                Text(
                  'No failed provisioning cases',
                  style: theme.textTheme.titleLarge?.copyWith(
                    color: colors.onSurface.withOpacity(0.7),
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  'All payments have been successfully provisioned',
                  style: theme.textTheme.bodyMedium?.copyWith(
                    color: colors.onSurface.withOpacity(0.5),
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    }

    return Card(
      child: SingleChildScrollView(
        scrollDirection: Axis.horizontal,
        child: DataTable(
          headingRowColor: WidgetStateProperty.all(colors.surface),
          columns: const [
            DataColumn(label: Text('Transaction ID')),
            DataColumn(label: Text('User')),
            DataColumn(label: Text('Amount')),
            DataColumn(label: Text('Type')),
            DataColumn(label: Text('Status')),
            DataColumn(label: Text('Error')),
            DataColumn(label: Text('Actions')),
          ],
          rows: _failedProvisioning.map((item) {
            final status = item['provisioning_status'] ?? 'pending';
            final statusColor = status == 'resolved'
                ? Colors.green
                : status == 'retry_failed'
                    ? Colors.red
                    : Colors.orange;

            return DataRow(
              cells: [
                DataCell(
                  SelectableText(
                    item['transaction_id'] ?? 'N/A',
                    style: const TextStyle(fontFamily: 'monospace', fontSize: 12),
                  ),
                ),
                DataCell(
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        item['user_name'] ?? 'N/A',
                        style: const TextStyle(fontWeight: FontWeight.bold),
                      ),
                      Text(
                        item['user_email'] ?? 'N/A',
                        style: TextStyle(fontSize: 12, color: colors.onSurface.withOpacity(0.7)),
                      ),
                    ],
                  ),
                ),
                DataCell(
                  Text(
                    '${CurrencyService.instance.formatPrice(item['amount'] ?? 0)} ${item['currency'] ?? ''}',
                    style: const TextStyle(fontWeight: FontWeight.bold),
                  ),
                ),
                DataCell(
                  Text(
                    (item['enrollment_type'] ?? 'Unknown').replaceAll('_', ' ').toUpperCase(),
                    style: const TextStyle(fontSize: 12),
                  ),
                ),
                DataCell(
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                    decoration: BoxDecoration(
                      color: statusColor.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Text(
                      status.replaceAll('_', ' ').toUpperCase(),
                      style: TextStyle(
                        color: statusColor,
                        fontSize: 11,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                ),
                DataCell(
                  SizedBox(
                    width: 200,
                    child: Text(
                      item['provisioning_error'] ?? '-',
                      style: TextStyle(fontSize: 11, color: colors.onSurface.withOpacity(0.7)),
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                ),
                DataCell(
                  Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      if (status != 'resolved')
                        IconButton(
                          icon: const Icon(Icons.refresh_rounded, size: 18),
                          tooltip: 'Retry Provisioning',
                          onPressed: () => _retryProvisioning(
                            item['id'],
                            item['transaction_id'],
                            item['user_email'],
                          ),
                          style: IconButton.styleFrom(
                            backgroundColor: colors.primary.withOpacity(0.1),
                            foregroundColor: colors.primary,
                          ),
                        ),
                      IconButton(
                        icon: const Icon(Icons.check_circle_outline_rounded, size: 18),
                        tooltip: 'Mark as Resolved',
                        onPressed: () => _markProvisioningResolved(
                          item['id'],
                          item['transaction_id'],
                        ),
                        style: IconButton.styleFrom(
                          backgroundColor: Colors.green.withOpacity(0.1),
                          foregroundColor: Colors.green,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            );
          }).toList(),
        ),
      ),
    );
  }

  Future<void> _retryProvisioning(
    String id,
    String transactionId,
    String userEmail,
  ) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Retry Provisioning'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Transaction: $transactionId'),
            const SizedBox(height: 8),
            Text('User: $userEmail'),
            const SizedBox(height: 16),
            const Text(
              'This will attempt to provision enrollment again. Continue?',
              style: TextStyle(fontStyle: FontStyle.italic),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Cancel'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('Retry'),
          ),
        ],
      ),
    );

    if (confirmed != true) return;

    try {
      final result = await ApiClient.retryProvisioning(
        transactionId: id,
        notes: 'Manual retry initiated by admin',
      );

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(result['message'] ?? 'Provisioning retried'),
            backgroundColor: result['success'] == true ? Colors.green : Colors.red,
          ),
        );
        _loadFailedProvisioningData();
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Error: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  Future<void> _markProvisioningResolved(
    String id,
    String transactionId,
  ) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Mark as Resolved'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Transaction: $transactionId'),
            const SizedBox(height: 16),
            const Text(
              'Mark this provisioning as manually resolved. Use this when enrollment was completed outside the system.',
              style: TextStyle(fontStyle: FontStyle.italic),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Cancel'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('Mark Resolved'),
          ),
        ],
      ),
    );

    if (confirmed != true) return;

    try {
      final result = await ApiClient.markProvisioningResolved(
        transactionId: id,
        notes: 'Manually resolved by admin',
      );

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(result['message'] ?? 'Marked as resolved'),
            backgroundColor: Colors.green,
          ),
        );
        _loadFailedProvisioningData();
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Error: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  // ──────────────────────────────────────────────────────────────────────────
  // ACTION HANDLERS
  // ──────────────────────────────────────────────────────────────────────────

  Future<void> _verifyCashPayment(String id, String status) async {
    try {
      await ApiClient.verifyProvisionalEnrollment(
        enrollmentId: int.parse(id.toString()),
        status: status,
      );
      
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Payment $status successfully'),
            backgroundColor: status == 'verified' ? Colors.green : Colors.red,
          ),
        );
        _loadData();
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Error: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  Future<void> _verifyProvisionalEnrollment(String id, String status) async {
    try {
      await ApiClient.verifyProvisionalEnrollment(
        enrollmentId: int.parse(id.toString()),
        status: status,
      );
      
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Enrollment $status successfully'),
            backgroundColor: status == 'confirmed' ? Colors.green : Colors.red,
          ),
        );
        _loadData();
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Error: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  void _showRejectionDialog(Map<String, dynamic> enrollment) {
    final reasonController = TextEditingController();
    
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Reject Enrollment'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text('Learner: ${enrollment['learner_name']}'),
            const SizedBox(height: 16),
            TextField(
              controller: reasonController,
              decoration: const InputDecoration(
                labelText: 'Rejection Reason',
                hintText: 'Enter reason for rejection',
                border: OutlineInputBorder(),
              ),
              maxLines: 3,
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Cancel'),
          ),
          FilledButton(
            onPressed: () {
              Navigator.pop(context);
              _verifyProvisionalEnrollment(
                enrollment['id'],
                'rejected',
              );
            },
            style: FilledButton.styleFrom(backgroundColor: Colors.red),
            child: const Text('Reject'),
          ),
        ],
      ),
    );
  }

  void _exportReport() {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Exporting report...')),
    );
    // TODO: Implement PDF/CSV export
  }

  String _getCountryName(String code) {
    final country = _allowedCountries.firstWhere(
      (c) => c['code'] == code,
      orElse: () => {'name': code},
    );
    return country['name'] ?? code;
  }

  bool _isToday(DateTime? date) {
    if (date == null) return false;
    final now = DateTime.now();
    return date.year == now.year &&
           date.month == now.month &&
           date.day == now.day;
  }
}
