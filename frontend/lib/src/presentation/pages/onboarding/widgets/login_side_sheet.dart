// lib/src/presentation/pages/onboarding/widgets/login_side_sheet.dart
import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:go_router/go_router.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../../../core/services/auth_service.dart';
import 'forgot_password_dialog.dart';

class LoginSideSheet extends StatefulWidget {
  final VoidCallback onClose;
  final VoidCallback onLoginSuccess;

  const LoginSideSheet({
    super.key,
    required this.onClose,
    required this.onLoginSuccess,
  });

  @override
  State<LoginSideSheet> createState() => _LoginSideSheetState();
}

class _LoginSideSheetState extends State<LoginSideSheet> {
  final _formKey = GlobalKey<FormState>();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  bool _isLoading = false;
  bool _rememberMe = true;
  bool _showPassword = false;
  String? _errorMessage;

  Future<void> _handleLogin() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });

    try {
      // Simulate API call delay
      await Future.delayed(const Duration(milliseconds: 800));

      // Use AuthService to validate and login
      final email = _emailController.text.trim();
      final password = _passwordController.text.trim();

      final success = await AuthService.login(
        email: email,
        password: password,
      );

      if (!success) {
        setState(() {
          _isLoading = false;
          _errorMessage =
              'Invalid email or password. Please use the test credentials below or contact support.';
        });
        return;
      }

      // Verify role was saved
      final savedRole = await AuthService.getUserRole();
      final userName = await AuthService.getUserName();
      final firstName = userName?.split(' ').first ?? 'User';
      print('?? Login Success: Role saved = $savedRole, User = $userName');

      setState(() => _isLoading = false);

      // Close the side sheet
      widget.onClose();

      // Notify parent (e.g., refresh UI or state)
      widget.onLoginSuccess();

      // Fetch post-login data (courses for students/instructors)
      // This triggers the enrollment fetch for dashboard display
      print('🔄 Fetching post-login course data...');
      AuthService.fetchPostLoginData();

      // Navigate to portal welcome screen based on role
      if (context.mounted) {
        String welcomePath;
        switch (savedRole) {
          case 'admin':
            welcomePath = '/welcome/admin';
            break;
          case 'payment_admin':
            welcomePath = '/welcome/payment-admin';
            break;
          case 'hr_admin':
            welcomePath = '/welcome/hr-admin';
            break;
          case 'executive_admin':
            welcomePath = '/welcome/executive-admin';
            break;
          case 'instructor':
          case 'facilitator':
            welcomePath = '/welcome/instructor';
            break;
          case 'learner':
          default:
            welcomePath = '/welcome/student';
            break;
        }
        print('?? Navigating to welcome screen: $welcomePath');
        context.go(welcomePath, extra: firstName);
      }
    } catch (e) {
      setState(() {
        _isLoading = false;
        _errorMessage = 'Login failed. An unexpected error occurred: $e';
      });
    }
  }

  void _handleForgotPassword() {
    showDialog(
      context: context,
      builder: (context) => ForgotPasswordDialog(
        onClose: () => Navigator.pop(context),
      ),
    );
  }

  void _togglePasswordVisibility() {
    setState(() => _showPassword = !_showPassword);
  }

  void _fillTestCredentials(String email, String password) {
    setState(() {
      _emailController.text = email;
      _passwordController.text = password;
      _errorMessage = null;
    });
  }

  Future<void> _autoLoginRichard() async {
    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });

    try {
      final success = await AuthService.login(
        email: 'richard.masukume@hosiacademy.co.za',
        password: 'Student@2026!',
      );

      if (!success) {
        setState(() {
          _isLoading = false;
          _errorMessage = 'Auto-login failed. Please try manual login.';
        });
        return;
      }

      final savedRole = await AuthService.getUserRole();
      final userName = await AuthService.getUserName();
      print('✅ Auto-login Success: Role saved = $savedRole, User = $userName');

      setState(() => _isLoading = false);

      widget.onClose();
      widget.onLoginSuccess();
      AuthService.fetchPostLoginData();

      if (context.mounted) {
        String welcomePath;
        switch (savedRole) {
          case 'admin':
            welcomePath = '/welcome/admin';
            break;
          case 'payment_admin':
            welcomePath = '/welcome/payment-admin';
            break;
          case 'hr_admin':
            welcomePath = '/welcome/hr-admin';
            break;
          case 'executive_admin':
            welcomePath = '/welcome/executive-admin';
            break;
          case 'instructor':
          case 'facilitator':
            welcomePath = '/welcome/instructor';
            break;
          default:
            welcomePath = '/welcome/student';
        }
        context.go(welcomePath);
      }
    } catch (e) {
      setState(() {
        _isLoading = false;
        _errorMessage = 'Auto-login failed: ${e.toString()}';
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colorScheme = theme.colorScheme;
    final isDark = theme.brightness == Brightness.dark;
    final screenWidth = MediaQuery.of(context).size.width;
    final sheetWidth = screenWidth > 500 ? 400.0 : screenWidth * 0.85;

    return Container(
      width: sheetWidth,
      color: colorScheme.surface,
      child: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Header with logo & close button
            Container(
              height: 60,
              padding: const EdgeInsets.symmetric(horizontal: 20),
              decoration: BoxDecoration(
                color: colorScheme.surface,
                border: Border(
                  bottom: BorderSide(
                    color: isDark
                        ? colorScheme.outline.withValues(alpha: 0.3)
                        : Colors.grey.shade200,
                  ),
                ),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Container(
                    height: 36, // reduced by 4px
                    width: 116, // reduced by 4px proportionally
                    decoration: const BoxDecoration(
                      image: DecorationImage(
                        image: AssetImage('assets/images/logo.png'),
                        fit: BoxFit.contain,
                      ),
                    ),
                  ),
                  IconButton(
                    icon: Icon(Icons.close, color: colorScheme.onSurface),
                    onPressed: widget.onClose,
                  ),
                ],
              ),
            ),

            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(32),
                child: Form(
                  key: _formKey,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(
                        'Welcome Back!',
                        style: theme.textTheme.headlineSmall?.copyWith(
                          fontWeight: FontWeight.w700,
                          fontFamily: 'Poppins',
                          color: colorScheme.onSurface,
                        ),
                      ),
                      const SizedBox(height: 8),
                      Text(
                        'Sign in to continue your learning journey',
                        style: theme.textTheme.bodyMedium?.copyWith(
                          color: colorScheme.onSurface,
                        ),
                      ),
                      const SizedBox(height: 16),

                      // Blockchain Security Badge
                      _buildBlockchainBadge(),
                      const SizedBox(height: 24),

                      // Error message display
                      if (_errorMessage != null) ...[
                        Container(
                          padding: const EdgeInsets.all(12),
                          decoration: BoxDecoration(
                            color: isDark
                                ? Colors.red.shade900.withValues(alpha: 0.2)
                                : Colors.red.shade50,
                            borderRadius: BorderRadius.circular(8),
                            border: Border.all(
                              color: isDark
                                  ? Colors.red.shade300
                                  : Colors.red.shade200,
                            ),
                          ),
                          child: Row(
                            children: [
                              Icon(
                                Icons.error_outline,
                                color: isDark
                                    ? Colors.red.shade300
                                    : Colors.red.shade700,
                                size: 20,
                              ),
                              const SizedBox(width: 8),
                              Expanded(
                                child: Text(
                                  _errorMessage!,
                                  style: TextStyle(
                                    color: isDark
                                        ? Colors.red.shade200
                                        : Colors.red.shade700,
                                    fontSize: 14,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(height: 16),
                      ],

                      // Email field
                      TextFormField(
                        controller: _emailController,
                        decoration: InputDecoration(
                          labelText: 'Email Address',
                          prefixIcon: const Icon(Icons.email_outlined),
                          border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12),
                          ),
                        ),
                        keyboardType: TextInputType.emailAddress,
                        validator: (value) {
                          if (value == null || value.isEmpty) {
                            return 'Please enter your email';
                          }
                          if (!RegExp(r'^[\w-\.]+@([\w-]+\.)+[\w-]{2,}$')
                              .hasMatch(value)) {
                            return 'Please enter a valid email';
                          }
                          return null;
                        },
                      ),
                      const SizedBox(height: 20),

                      // Password field
                      TextFormField(
                        controller: _passwordController,
                        decoration: InputDecoration(
                          labelText: 'Password',
                          prefixIcon: const Icon(Icons.lock_outline),
                          suffixIcon: IconButton(
                            icon: Icon(
                              _showPassword
                                  ? Icons.visibility_outlined
                                  : Icons.visibility_off_outlined,
                            ),
                            onPressed: _togglePasswordVisibility,
                          ),
                          border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12),
                          ),
                        ),
                        obscureText: !_showPassword,
                        validator: (value) {
                          if (value == null || value.isEmpty) {
                            return 'Please enter your password';
                          }
                          // Allow shorter passwords for development/demo
                          if (value.length < 4) {
                            return 'Password must be at least 4 characters';
                          }
                          return null;
                        },
                      ),
                      const SizedBox(height: 16),

                      // Test Credentials Quick Fill (Development only)
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: isDark
                              ? colorScheme.primaryContainer
                                  .withValues(alpha: 0.2)
                              : Colors.blue.shade50,
                          borderRadius: BorderRadius.circular(8),
                          border: Border.all(
                            color: isDark
                                ? colorScheme.primary.withValues(alpha: 0.5)
                                : Colors.blue.shade200,
                          ),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              children: [
                                Icon(
                                  Icons.science_outlined,
                                  size: 16,
                                  color: isDark
                                      ? colorScheme.primary
                                      : Colors.blue.shade700,
                                ),
                                const SizedBox(width: 8),
                                Text(
                                  'Test Credentials (Dev Only)',
                                  style: TextStyle(
                                    fontSize: 12,
                                    fontWeight: FontWeight.w600,
                                    color: isDark
                                        ? colorScheme.primary
                                        : Colors.blue.shade700,
                                  ),
                                ),
                              ],
                            ),
                            const SizedBox(height: 10),
                            // Auto-login button for Richard
                            _buildAutoLoginButton(
                              label: '⚡ Auto-Login: Richard Masukume (Student)',
                              color: Colors.green,
                            ),
                            const SizedBox(height: 10),
                            Wrap(
                              spacing: 8,
                              runSpacing: 8,
                              children: [
                                _buildTestCredentialButton(
                                  label: 'System Admin',
                                  icon: Icons.admin_panel_settings,
                                  email: 'admin@hosiafrica.com',
                                  password: 'admin1234',
                                  color: Colors.red,
                                ),
                                _buildTestCredentialButton(
                                  label: 'Instructor',
                                  icon: Icons.school,
                                  email: 'sam@hosiafrica.com',
                                  password: '2222',
                                  color: Colors.purple,
                                ),
                                _buildTestCredentialButton(
                                  label: 'Student',
                                  icon: Icons.person,
                                  email: 'student@hosiafrica.com',
                                  password: '1111',
                                  color: Colors.green,
                                ),
                                _buildTestCredentialButton(
                                  label: 'Payment Admin',
                                  icon: Icons.payments,
                                  email: 'payment.admin@hosi.academy',
                                  password: 'Payment@2027',
                                  color: Colors.teal,
                                ),
                                _buildTestCredentialButton(
                                  label: 'HR Admin',
                                  icon: Icons.people_alt,
                                  email: 'hr.admin@hosi.academy',
                                  password: 'HRAdmin@2027',
                                  color: Colors.blueAccent,
                                ),
                                _buildTestCredentialButton(
                                  label: 'Exec Admin',
                                  icon: Icons.analytics,
                                  email: 'executive.admin@hosi.academy',
                                  password: 'Executive@2027',
                                  color: Colors.indigo,
                                ),
                                _buildTestCredentialButton(
                                  label: 'Instructor: Takawira',
                                  icon: Icons.menu_book,
                                  email: 'takawira.mazando@hosiacademy.co.za',
                                  password: 'Instructor@2026!',
                                  color: Colors.deepPurple,
                                ),
                                _buildTestCredentialButton(
                                  label: 'Student: Zimbabwe (lnsp)',
                                  icon: Icons.person_outline,
                                  email: 'tariro.moyo.zimbabwe@learner.hosiacademy.co.za',
                                  password: 'Student@2026!',
                                  color: Colors.brown,
                                ),
                                _buildTestCredentialButton(
                                  label: 'Student: Kenya (lnsp)',
                                  icon: Icons.person_outline,
                                  email: 'wanjiru.omondi.kenya@learner.hosiacademy.co.za',
                                  password: 'Student@2026!',
                                  color: Colors.green.shade700,
                                ),
                                _buildTestCredentialButton(
                                  label: 'Student: SA (lnsp)',
                                  icon: Icons.person_outline,
                                  email: 'thabo.dlamini.southafrica@learner.hosiacademy.co.za',
                                  password: 'Student@2026!',
                                  color: Colors.amber.shade700,
                                ),
                                _buildTestCredentialButton(
                                  label: 'Student: Zambia 1 (lnsp)',
                                  icon: Icons.person_outline,
                                  email: 'chanda.mwanza.zambia@learner.hosiacademy.co.za',
                                  password: 'Student@2026!',
                                  color: Colors.blue.shade700,
                                ),
                                _buildTestCredentialButton(
                                  label: 'Student: Zambia 2 (lnsp)',
                                  icon: Icons.person_outline,
                                  email: 'mulenga.phiri.zambia@learner.hosiacademy.co.za',
                                  password: 'Student@2026!',
                                  color: Colors.cyan.shade700,
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 16),

                      // Remember me & Forgot password
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Row(
                            children: [
                              Checkbox(
                                value: _rememberMe,
                                onChanged: (value) => setState(
                                    () => _rememberMe = value ?? false),
                              ),
                              Text(
                                'Remember me',
                                style: theme.textTheme.bodyMedium?.copyWith(
                                  color: colorScheme.onSurface,
                                ),
                              ),
                            ],
                          ),
                          TextButton(
                            onPressed: _handleForgotPassword,
                            child: const Text('Forgot Password?'),
                          ),
                        ],
                      ),
                      const SizedBox(height: 24),

                      // Login button
                      ElevatedButton(
                        onPressed: _isLoading ? null : _handleLogin,
                        style: ElevatedButton.styleFrom(
                          padding: const EdgeInsets.symmetric(vertical: 16),
                          shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(12)),
                          backgroundColor: colorScheme.primary,
                          foregroundColor: colorScheme.onPrimary,
                        ),
                        child: _isLoading
                            ? const SizedBox(
                                height: 20,
                                width: 20,
                                child: CircularProgressIndicator(
                                  strokeWidth: 2,
                                  color: Colors.white,
                                ),
                              )
                            : Text(
                                'Sign In',
                                style: TextStyle(
                                  fontSize: 16,
                                  fontWeight: FontWeight.w600,
                                  color: colorScheme.onPrimary,
                                ),
                              ),
                      ),

                      const SizedBox(height: 32),

                      // Social Media Section (Silent/Transparent as requested)
                      Opacity(
                        opacity: 0.0,
                        child: Column(
                          children: [
                            Row(
                              children: [
                                Expanded(
                                    child: Divider(
                                        color: colorScheme.outline
                                            .withValues(alpha: 0.5))),
                                Padding(
                                  padding: const EdgeInsets.symmetric(
                                      horizontal: 16),
                                  child: Text(
                                    'Follow Hosi Academy',
                                    style: TextStyle(
                                      color: colorScheme.onSurface,
                                      fontSize: 12,
                                      fontWeight: FontWeight.w500,
                                    ),
                                  ),
                                ),
                                Expanded(
                                    child: Divider(
                                        color: colorScheme.outline
                                            .withValues(alpha: 0.5))),
                              ],
                            ),
                            const SizedBox(height: 20),
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                              children: [
                                _buildSocialButton(
                                  label: 'X',
                                  icon: Icons.tag,
                                  color: Colors.black,
                                  url: 'https://x.com/hosiacademy',
                                ),
                                _buildSocialButton(
                                  label: 'Instagram',
                                  icon: Icons.camera_alt,
                                  color: const Color(0xFFE4405F),
                                  url: 'https://instagram.com/hosiacademy',
                                ),
                                _buildSocialButton(
                                  label: 'Facebook',
                                  icon: Icons.facebook,
                                  color: const Color(0xFF1877F2),
                                  url: 'https://facebook.com/hosiacademy',
                                ),
                                _buildSocialButton(
                                  label: 'LinkedIn',
                                  icon: Icons.business,
                                  color: const Color(0xFF0A66C2),
                                  url:
                                      'https://linkedin.com/company/hosiacademy',
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 32),

                      // Enrol now link (optional redirect to register)
                      Center(
                        child: Wrap(
                          alignment: WrapAlignment.center,
                          children: [
                            Text(
                              "Don't have an account? ",
                              style: TextStyle(color: colorScheme.onSurface),
                            ),
                            GestureDetector(
                              onTap: () {
                                widget.onClose();
                                // If you have a register route, uncomment:
                                // if (context.mounted) context.go('/register');
                              },
                              child: Text(
                                'Enrol now',
                                style: TextStyle(
                                  fontWeight: FontWeight.w600,
                                  color: colorScheme.primary,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ]
                        .animate(interval: 50.ms)
                        .slideX(begin: 0.2, duration: 300.ms)
                        .fadeIn(duration: 300.ms),
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _launchSocialUrl(String url) async {
    final uri = Uri.parse(url);
    if (await canLaunchUrl(uri)) {
      await launchUrl(uri, mode: LaunchMode.externalApplication);
    }
  }

  Widget _buildBlockchainBadge() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      decoration: BoxDecoration(
        // THEME FIX: Use theme primary color instead of hardcoded purple
        gradient: LinearGradient(
          colors: [
            Theme.of(context).colorScheme.primary.withValues(alpha: 0.1),
            Theme.of(context).colorScheme.secondary.withValues(alpha: 0.1),
          ],
        ),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: Theme.of(context).colorScheme.primary.withValues(alpha: 0.3),
          width: 1.5,
        ),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              // THEME FIX: Use theme primary color
              color:
                  Theme.of(context).colorScheme.primary.withValues(alpha: 0.15),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Icon(
              Icons.security,
              size: 20,
              color: Theme.of(context).colorScheme.primary,
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Text(
                      'Blockchain Secured',
                      style: TextStyle(
                        fontSize: 14,
                        fontWeight: FontWeight.w700,
                        // THEME FIX: Use theme primary color
                        color: Theme.of(context).colorScheme.primary,
                      ),
                    ),
                    const SizedBox(width: 6),
                    Container(
                      padding: const EdgeInsets.symmetric(
                          horizontal: 6, vertical: 2),
                      decoration: BoxDecoration(
                        // THEME FIX: Use theme tertiary or success color (green indicator)
                        color: Theme.of(context).colorScheme.tertiary,
                        borderRadius: BorderRadius.circular(4),
                      ),
                      child: const Text(
                        'ACTIVE',
                        style: TextStyle(
                          fontSize: 9,
                          fontWeight: FontWeight.w800,
                          color: Colors.white,
                          letterSpacing: 0.5,
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 4),
                Text(
                  'Your credentials are encrypted & verified on-chain',
                  style: TextStyle(
                    fontSize: 11,
                    color: Theme.of(context).brightness == Brightness.dark
                        ? Colors.grey[400]
                        : Colors.grey[700],
                    height: 1.3,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    )
        .animate()
        .fadeIn(duration: 600.ms)
        // THEME FIX: Use theme primary color for shimmer effect
        .shimmer(
            duration: 2000.ms,
            color:
                Theme.of(context).colorScheme.primary.withValues(alpha: 0.2));
  }

  Widget _buildSocialButton({
    required String label,
    required IconData icon,
    required Color color,
    required String url,
  }) {
    return Tooltip(
      message: label,
      child: GestureDetector(
        onTap: () => _launchSocialUrl(url),
        child: Container(
          width: 48,
          height: 48,
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            color: color.withValues(alpha: 0.1),
            border: Border.all(color: color.withValues(alpha: 0.3), width: 1.5),
          ),
          child: Center(
            child: Icon(icon, color: color, size: 22),
          ),
        ),
      ),
    );
  }

  Widget _buildTestCredentialButton({
    required String label,
    required IconData icon,
    required String email,
    required String password,
    required Color color,
  }) {
    return InkWell(
      onTap: () => _fillTestCredentials(email, password),
      borderRadius: BorderRadius.circular(6),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.1),
          borderRadius: BorderRadius.circular(6),
          border: Border.all(color: color.withValues(alpha: 0.3)),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 16, color: color),
            const SizedBox(width: 6),
            Text(
              label,
              style: TextStyle(
                fontSize: 13,
                fontWeight: FontWeight.w600,
                color: color,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildAutoLoginButton({
    required String label,
    required Color color,
  }) {
    return InkWell(
      onTap: _isLoading ? null : _autoLoginRichard,
      borderRadius: BorderRadius.circular(8),
      child: Container(
        width: double.infinity,
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.15),
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: color.withValues(alpha: 0.5), width: 2),
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.flash_on,
              size: 20,
              color: color,
            ),
            const SizedBox(width: 10),
            Text(
              label,
              style: TextStyle(
                fontSize: 14,
                fontWeight: FontWeight.w700,
                color: color,
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }
}
