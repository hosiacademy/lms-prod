import 'package:flutter/material.dart';
import '../../blocs/course/corporate/combined_masterclass_page.dart';

class TechnicalMasterclassModal extends StatelessWidget {
  const TechnicalMasterclassModal({super.key});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Dialog(
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
      ),
      child: Container(
        constraints: BoxConstraints(
          maxWidth: 600,
          maxHeight: MediaQuery.of(context).size.height * 0.8,
        ),
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Text(
                    'Technical Masterclasses',
                    style: theme.textTheme.headlineSmall?.copyWith(
                      fontWeight: FontWeight.bold,
                      color: colors.primary,
                    ),
                  ),
                ),
                IconButton(
                  icon: const Icon(Icons.close),
                  onPressed: () => Navigator.of(context).pop(),
                ),
              ],
            ),
            const SizedBox(height: 16),

            // Content
            Expanded(
              child: SingleChildScrollView(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Master Cutting-Edge Technologies',
                      style: theme.textTheme.titleLarge?.copyWith(
                        fontWeight: FontWeight.bold,
                        color: colors.primary,
                      ),
                    ),
                    const SizedBox(height: 12),
                    Text(
                      'Technical masterclasses are hands-on, in-depth training programs for developers, engineers, and IT professionals who want to master specific technologies and build real-world projects.',
                      style: theme.textTheme.bodyMedium?.copyWith(
                        color: colors.onSurface.withValues(alpha: 0.8),
                        height: 1.6,
                      ),
                    ),
                    const SizedBox(height: 24),

                    _buildMasterclassTopic(
                      theme,
                      colors,
                      Icons.psychology_outlined,
                      'Artificial Intelligence & Machine Learning',
                      'Build AI models, work with neural networks, and deploy ML solutions. Covers TensorFlow, PyTorch, and practical AI applications.',
                    ),
                    _buildMasterclassTopic(
                      theme,
                      colors,
                      Icons.shield_outlined,
                      'Blockchain Development',
                      'Create smart contracts, build DApps, and understand blockchain architecture. Includes Ethereum, Solidity, and Web3 development.',
                    ),
                    _buildMasterclassTopic(
                      theme,
                      colors,
                      Icons.cloud_outlined,
                      'Cloud Architecture & DevOps',
                      'Master AWS, Azure, and GCP. Learn CI/CD pipelines, containerization, Kubernetes, and cloud-native development.',
                    ),
                    _buildMasterclassTopic(
                      theme,
                      colors,
                      Icons.security_outlined,
                      'Cybersecurity & Ethical Hacking',
                      'Learn penetration testing, vulnerability assessment, and security best practices. Gain hands-on experience with security tools.',
                    ),
                    _buildMasterclassTopic(
                      theme,
                      colors,
                      Icons.data_object,
                      'Data Science & Analytics',
                      'Master Python, R, SQL, and data visualization. Build predictive models and extract insights from complex datasets.',
                    ),
                    const SizedBox(height: 24),

                    // Learning Approach
                    Text(
                      'Hands-On Learning Approach',
                      style: theme.textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.bold,
                        color: colors.primary,
                      ),
                    ),
                    const SizedBox(height: 12),
                    _buildFeature(colors, '70% practical coding exercises'),
                    _buildFeature(colors, 'Build 3-5 real-world projects'),
                    _buildFeature(colors, 'Code reviews from expert instructors'),
                    _buildFeature(colors, 'GitHub portfolio development'),
                    _buildFeature(colors, 'Industry-standard tools and frameworks'),
                    _buildFeature(colors, 'Capstone project for certification'),
                    const SizedBox(height: 24),

                    // Prerequisites & Format
                    Row(
                      children: [
                        Expanded(
                          child: _buildInfoCard(
                            theme,
                            colors,
                            Icons.code,
                            'Prerequisites',
                            'Basic coding',
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: _buildInfoCard(
                            theme,
                            colors,
                            Icons.schedule,
                            'Duration',
                            '6-12 weeks',
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 24),

                    // Career Impact
                    Container(
                      padding: const EdgeInsets.all(16),
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          colors: [
                            colors.primary.withValues(alpha: 0.1),
                            colors.secondary.withValues(alpha: 0.1),
                          ],
                        ),
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(color: colors.primary.withValues(alpha: 0.3)),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              Icon(Icons.workspace_premium, color: colors.primary, size: 32),
                              const SizedBox(width: 12),
                              Expanded(
                                child: Text(
                                  'Career Impact',
                                  style: theme.textTheme.titleMedium?.copyWith(
                                    fontWeight: FontWeight.bold,
                                    color: colors.primary,
                                  ),
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 12),
                          _buildCareerStat('85%', 'Career advancement within 6 months'),
                          _buildCareerStat('40%', 'Average salary increase'),
                          _buildCareerStat('95%', 'Project completion rate'),
                        ],
                      ),
                    ),
                    const SizedBox(height: 20),

                    // Testimonial
                    Container(
                      padding: const EdgeInsets.all(16),
                      decoration: BoxDecoration(
                        color: colors.primaryContainer.withValues(alpha: 0.2),
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(color: colors.primary.withValues(alpha: 0.2)),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              Icon(Icons.format_quote, color: colors.primary, size: 32),
                              const SizedBox(width: 8),
                              Text(
                                'Graduate Success',
                                style: theme.textTheme.titleSmall?.copyWith(
                                  fontWeight: FontWeight.bold,
                                  color: colors.primary,
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 12),
                          Text(
                            '"The hands-on projects and expert mentorship helped me transition from junior to senior developer. Built my portfolio and landed my dream job!"',
                            style: theme.textTheme.bodyMedium?.copyWith(
                              color: colors.onSurface.withValues(alpha: 0.8),
                              fontStyle: FontStyle.italic,
                              height: 1.5,
                            ),
                          ),
                          const SizedBox(height: 8),
                          Text(
                            '— David K., Senior AI Engineer',
                            style: theme.textTheme.bodySmall?.copyWith(
                              color: colors.onSurface.withValues(alpha: 0.6),
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 24),

                    // CTA Button
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton.icon(
                        onPressed: () {
                          Navigator.of(context).pop();
                          // Navigate to technical masterclasses only
                          Navigator.of(context).push(
                            PageRouteBuilder(
                              opaque: false,
                              barrierDismissible: true,
                              barrierColor: Colors.black.withValues(alpha: 0.4),
                              pageBuilder: (context, animation, secondaryAnimation) {
                                return Align(
                                  alignment: Alignment.centerLeft,
                                  child: Padding(
                                    padding: const EdgeInsets.symmetric(vertical: 20, horizontal: 10),
                                    child: ConstrainedBox(
                                      constraints: const BoxConstraints(maxWidth: 900, maxHeight: 950),
                                      child: Container(
                                        decoration: BoxDecoration(
                                          color: colors.surface,
                                          borderRadius: const BorderRadius.only(
                                            topRight: Radius.circular(32),
                                            bottomRight: Radius.circular(32),
                                            topLeft: Radius.circular(16),
                                            bottomLeft: Radius.circular(16),
                                          ),
                                          boxShadow: [
                                            BoxShadow(
                                              color: Colors.black.withValues(alpha: 0.2),
                                              blurRadius: 30,
                                              offset: const Offset(10, 0),
                                            ),
                                          ],
                                        ),
                                        child: const CombinedMasterclassPage(initialType: 'technical', embedMode: true),
                                      ),
                                    ),
                                  ),
                                );
                              },
                              transitionsBuilder: (context, animation, secondaryAnimation, child) {
                                const begin = Offset(-1.0, 0.0);
                                const end = Offset.zero;
                                var tween = Tween(begin: begin, end: end).chain(CurveTween(curve: Curves.easeInOut));
                                return SlideTransition(position: animation.drive(tween), child: child);
                              },
                              transitionDuration: const Duration(milliseconds: 300),
                            ),
                          );
                        },
                        icon: const Icon(Icons.code),
                        label: const Text('Browse Technical Masterclasses'),
                        style: ElevatedButton.styleFrom(
                          padding: const EdgeInsets.symmetric(vertical: 16),
                        ),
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

  Widget _buildMasterclassTopic(
    ThemeData theme,
    ColorScheme colors,
    IconData icon,
    String title,
    String description,
  ) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              color: colors.primary.withValues(alpha: 0.1),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Icon(icon, color: colors.primary, size: 24),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: theme.textTheme.titleSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: colors.onSurface,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  description,
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: colors.onSurface.withValues(alpha: 0.7),
                    height: 1.4,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildFeature(ColorScheme colors, String text) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(Icons.check_circle, size: 20, color: colors.primary),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              text,
              style: TextStyle(
                color: colors.onSurface.withValues(alpha: 0.8),
                height: 1.5,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildInfoCard(
    ThemeData theme,
    ColorScheme colors,
    IconData icon,
    String label,
    String value,
  ) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: colors.surface,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: colors.outline.withValues(alpha: 0.2)),
      ),
      child: Column(
        children: [
          Icon(icon, color: colors.primary, size: 32),
          const SizedBox(height: 8),
          Text(
            label,
            style: theme.textTheme.labelSmall?.copyWith(
              color: colors.onSurface.withValues(alpha: 0.6),
            ),
          ),
          const SizedBox(height: 4),
          Text(
            value,
            style: theme.textTheme.titleMedium?.copyWith(
              fontWeight: FontWeight.bold,
              color: colors.primary,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCareerStat(String stat, String label) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        children: [
          Text(
            stat,
            style: const TextStyle(
              fontSize: 24,
              fontWeight: FontWeight.bold,
              color: Colors.green,
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Text(
              label,
              style: const TextStyle(
                fontSize: 14,
                height: 1.3,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
