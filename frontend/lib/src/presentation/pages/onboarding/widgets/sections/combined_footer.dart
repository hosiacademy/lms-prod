import 'package:flutter/material.dart';
import '../modals/privacy_policy_modal.dart';
import '../modals/terms_of_service_modal.dart';
import '../shared/footer_column.dart';

class CombinedFooterSection extends StatelessWidget {
  final Function(String) onShowOverlay;
  final VoidCallback onHideOverlay;

  const CombinedFooterSection({
    super.key,
    required this.onShowOverlay,
    required this.onHideOverlay,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colorScheme = theme.colorScheme;
    final isDesktop = MediaQuery.of(context).size.width > 900;

    return Container(
      color: colorScheme.surfaceContainerHighest,
      padding: const EdgeInsets.symmetric(vertical: 64, horizontal: 32),
      child: Column(
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Logo and Description
              Expanded(
                flex: 2,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.school_rounded,
                            color: colorScheme.primary, size: 40),
                        const SizedBox(width: 16),
                        Text(
                          'Hosi Academy',
                          style: theme.textTheme.headlineSmall?.copyWith(
                            fontWeight: FontWeight.bold,
                            color: colorScheme.onSurface,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 24),
                    Text(
                      'Empowering the future through technology education and skills development. Join us to master the skills of tomorrow.',
                      style: theme.textTheme.bodyLarge?.copyWith(
                        color: colorScheme.onSurfaceVariant,
                        height: 1.5,
                      ),
                    ),
                    const SizedBox(height: 32),
                    // Contact Info Placeholder
                    Row(
                      children: [
                        Icon(Icons.email_outlined,
                            size: 20, color: colorScheme.primary),
                        const SizedBox(width: 12),
                        Text('admissions@hosiacademy.africa',
                            style: theme.textTheme.bodyMedium),
                      ],
                    ),
                  ],
                ),
              ),
              if (isDesktop) ...[
                const SizedBox(width: 64),
                // Links Column 1
                Expanded(
                  child: FooterColumn(
                    title: 'Programs',
                    items: const [
                      'Masterclasses',
                      'Learnerships',
                      'Industry Training',
                    ],
                    onItemTap: (index, item) {
                      switch (item) {
                        case 'Masterclasses':
                          onShowOverlay('corporate');
                          break;
                        case 'Learnerships':
                          onShowOverlay('learnerships');
                          break;
                        case 'Industry Training':
                          onShowOverlay('industry');
                          break;
                      }
                    },
                  ),
                ),
                // Links Column 2
                Expanded(
                  child: FooterColumn(
                    title: 'Support',
                    items: const [
                      'Contact Us',
                      'FAQ',
                      'Terms of Service',
                      'Privacy Policy',
                    ],
                    onItemTap: (index, item) {
                      switch (item) {
                        case 'Terms of Service':
                          showDialog(
                            context: context,
                            builder: (_) => const TermsOfServiceModal(),
                          );
                          break;
                        case 'Privacy Policy':
                          showDialog(
                            context: context,
                            builder: (_) => const PrivacyPolicyModal(),
                          );
                          break;
                      }
                    },
                  ),
                ),
              ],
            ],
          ),
          const SizedBox(height: 64),
          const Divider(),
          const SizedBox(height: 32),
          // Copyright
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                '© ${DateTime.now().year} Hosi Academy. All rights reserved.',
                style: theme.textTheme.bodyMedium?.copyWith(
                  color: colorScheme.onSurfaceVariant,
                ),
              ),
              Row(
                children: [
                  _SocialIcon(icon: Icons.facebook, onTap: () {}),
                  const SizedBox(width: 16),
                  _SocialIcon(icon: Icons.link, onTap: () {}), // LinkedIn
                  const SizedBox(width: 16),
                  _SocialIcon(
                      icon: Icons.camera_alt, onTap: () {}), // Instagram
                  const SizedBox(width: 16),
                  _SocialIcon(
                      icon: Icons.alternate_email, onTap: () {}), // Twitter/X
                ],
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class _SocialIcon extends StatelessWidget {
  final IconData icon;
  final VoidCallback onTap;

  const _SocialIcon({required this.icon, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return IconButton(
      icon: Icon(icon),
      onPressed: onTap,
      style: IconButton.styleFrom(
        foregroundColor: Theme.of(context).colorScheme.onSurfaceVariant,
        hoverColor:
            Theme.of(context).colorScheme.primary.withValues(alpha: 0.1),
      ),
    );
  }
}
