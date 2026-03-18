import 'package:flutter/material.dart';
import 'package:frontend/src/core/theme/app_theme.dart';
import 'package:frontend/src/core/config/environment.dart';
import 'package:frontend/src/core/services/aicerts_service.dart';
import 'package:frontend/src/core/services/currency_service.dart';
import 'package:frontend/src/core/constants/african_currencies.dart';
import 'package:intl/intl.dart';
import '../sections/safe_network_image.dart';
import '../partnership_marquee.dart';

/// Masterclass detail modal — powered by live AICERTS API data.
/// Shows badge image, real description bullets from the courses catalog,
/// price & seats from the live masterclass schedule, and curated curriculum.
class MasterclassDetailModal extends StatefulWidget {
  final MasterclassSession session;
  final VoidCallback onEnroll;

  const MasterclassDetailModal({
    super.key,
    required this.session,
    required this.onEnroll,
  });

  static void show(
    BuildContext context, {
    required MasterclassSession session,
    required VoidCallback onEnroll,
  }) {
    showDialog(
      context: context,
      barrierColor: Colors.black.withValues(alpha: 0.75),
      builder: (_) =>
          MasterclassDetailModal(session: session, onEnroll: onEnroll),
    );
  }

  @override
  State<MasterclassDetailModal> createState() => _MasterclassDetailModalState();
}

class _MasterclassDetailModalState extends State<MasterclassDetailModal> {
  AICertsCourse? _apiCourse;
  List<String> _bullets = [];
  bool _loadingApi = true;

  @override
  void initState() {
    super.initState();
    _loadApiData();
  }

  Future<void> _loadApiData() async {
    try {
      final course =
          await AICertsService.fetchCourseByTitle(widget.session.title);
      if (!mounted) return;
      setState(() {
        _apiCourse = course;
        _bullets = AICertsService.parseDescriptionBullets(course?.description);
        _loadingApi = false;
      });
    } catch (_) {
      if (mounted) setState(() => _loadingApi = false);
    }
  }

  /// Builds the proxied SVG image URL served through the backend.
  String _proxyUrl(String svgUrl) {
    final encoded = Uri.encodeComponent(svgUrl);
    return '${Environment.apiBaseUrl}/api/v1/courses/masterclasses/proxy/image/?url=$encoded&format=svg';
  }

  @override
  Widget build(BuildContext context) {
    final session = widget.session;
    final screenWidth = MediaQuery.of(context).size.width;
    final isMobile = screenWidth < 600;
    final details = _MasterclassDetails.forTitle(session.title);

    // Badge URL: from API if available, else static map
    final rawBadgeUrl = _apiCourse?.certificateImageUrl ??
        _apiCourse?.imageUrl ??
        _StaticBadgeMap.get(session.title);
    final badgeUrl = rawBadgeUrl != null ? _proxyUrl(rawBadgeUrl) : null;

    // Price display - SPECIAL HANDLING FOR $5 MASTERCLASS
    final isFiveDollarMasterclass = session.priceUsd != null && 
        (session.priceUsd! == 5.0 || session.priceUsd! == 5);
    
    String priceStr;
    if (isFiveDollarMasterclass) {
      // Show $5 prominently with local currency conversion
      final currencyService = CurrencyService.instance;
      final localPrice = session.priceUsd! * currencyService.getExchangeRate(currencyService.currencyCode);
      final currencySymbol = AfricanCurrencies.getSymbol(currencyService.currencyCode);
      priceStr = 'ONLY \$5 USD (${NumberFormat.currency(symbol: currencySymbol, decimalDigits: 0).format(localPrice)})';
    } else {
      priceStr = session.priceFormatted ??
          (session.priceUsd != null
              ? '\$${session.priceUsd!.toStringAsFixed(0)} USD'
              : null) ??
          '\$500 USD';
    }

    // Seats
    final seats = session.seatsRemaining;

    return Dialog(
      backgroundColor: Colors.transparent,
      insetPadding: EdgeInsets.symmetric(
        horizontal: isMobile ? 10 : 36,
        vertical: isMobile ? 10 : 24,
      ),
      child: Container(
        constraints: BoxConstraints(
          maxWidth: 720,
          maxHeight: MediaQuery.of(context).size.height * 0.92,
        ),
        decoration: BoxDecoration(
          color: const Color(0xFF0D1B2A),
          borderRadius: BorderRadius.circular(24),
          border: Border.all(
            color: AppTheme.hosiPeach.withValues(alpha: 0.3),
            width: 1,
          ),
          boxShadow: [
            BoxShadow(
              color: AppTheme.hosiPeach.withValues(alpha: 0.10),
              blurRadius: 60,
              spreadRadius: 8,
            ),
          ],
        ),
        clipBehavior: Clip.antiAlias,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            // ── Header ──────────────────────────────────────────────────────
            _buildHeader(session, badgeUrl, priceStr, seats, isMobile),

            // ── Body ────────────────────────────────────────────────────────
            Flexible(
              child: SingleChildScrollView(
                padding: const EdgeInsets.fromLTRB(24, 20, 24, 28),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    // ── Real API description bullets ─────────────────────
                    if (_loadingApi)
                      _buildBulletsShimmer()
                    else if (_bullets.isNotEmpty) ...[
                      _SectionLabel('About This Programme'),
                      const SizedBox(height: 10),
                      ..._bullets
                          .take(6)
                          .map((b) => _ApiBulletRow(b)),
                      const SizedBox(height: 24),
                    ] else ...[
                      // Fallback summary if no bullets
                      Text(
                        details.summary,
                        style: TextStyle(
                          color: Colors.white.withValues(alpha: 0.80),
                          fontSize: 14,
                          height: 1.75,
                        ),
                      ),
                      const SizedBox(height: 24),
                    ],

                    // ── Target Audience ──────────────────────────────────
                    _SectionLabel('Target Audience'),
                    const SizedBox(height: 10),
                    Wrap(
                      spacing: 8,
                      runSpacing: 6,
                      children: details.audience
                          .map((a) => _AudienceChip(a))
                          .toList(),
                    ),
                    const SizedBox(height: 24),

                    // ── Curriculum ───────────────────────────────────────
                    _SectionLabel('Curriculum Highlights'),
                    const SizedBox(height: 12),
                    ...details.modules.asMap().entries.map(
                          (e) => _ModuleRow(
                            number: e.key + 1,
                            title: e.value.title,
                            description: e.value.description,
                          ),
                        ),
                    const SizedBox(height: 24),

                    // ── What you get ─────────────────────────────────────
                    _SectionLabel('What You Get'),
                    const SizedBox(height: 10),
                    ...details.outcomes.map((o) => _OutcomeRow(o)),
                    const SizedBox(height: 24),

                    // ── Exam card ────────────────────────────────────────
                    if (details.examInfo != null) ...[
                      _ExamCard(details.examInfo!),
                      const SizedBox(height: 24),
                    ],

                    // ── Seats warning ────────────────────────────────────
                    if (seats != null && seats <= 10 && !session.isFull) ...[
                      _SeatsWarning(seats),
                      const SizedBox(height: 16),
                    ],

                    // ── Enroll CTA ───────────────────────────────────────
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton.icon(
                        onPressed: session.isFull
                            ? null
                            : () {
                                Navigator.of(context).pop();
                                widget.onEnroll();
                              },
                        icon: Icon(session.isFull
                            ? Icons.block_rounded
                            : Icons.arrow_forward_rounded),
                        label: Text(
                          session.isFull
                              ? 'Session Full'
                              : 'Enroll in ${session.title}',
                        ),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: session.isFull
                              ? Colors.grey.shade700
                              : AppTheme.hosiPeach,
                          foregroundColor: Colors.white,
                          padding: const EdgeInsets.symmetric(vertical: 16),
                          textStyle: const TextStyle(
                            fontWeight: FontWeight.w800,
                            fontSize: 15,
                            letterSpacing: 0.3,
                          ),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(14),
                          ),
                          elevation: 0,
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

  Widget _buildHeader(
    MasterclassSession session,
    String? badgeUrl,
    String priceStr,
    int? seats,
    bool isMobile,
  ) {
    return Container(
      padding: const EdgeInsets.fromLTRB(24, 20, 14, 20),
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          colors: [Color(0xFF091520), Color(0xFF162B45)],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Badge image
          if (badgeUrl != null)
            Container(
              width: isMobile ? 68 : 88,
              height: isMobile ? 68 : 88,
              margin: const EdgeInsets.only(right: 16, top: 2),
              decoration: BoxDecoration(
                color: Colors.white.withValues(alpha: 0.06),
                borderRadius: BorderRadius.circular(14),
                border: Border.all(
                  color: const Color(0xFFF5A623).withValues(alpha: 0.25),
                  width: 1,
                ),
              ),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(13),
                child: AuthenticatedSvgImage(
                  originalUrl: badgeUrl,
                  fit: BoxFit.contain,
                ),
              ),
            ),

          // Title + info
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // PRO / TECH badge
                Row(
                  children: [
                    _TypeBadge(session.isProfessional),
                    if (session.focusArea != null) ...[
                      const SizedBox(width: 8),
                      Text(
                        session.focusArea!,
                        style: TextStyle(
                          color: Colors.white.withValues(alpha: 0.45),
                          fontSize: 10,
                          fontWeight: FontWeight.w600,
                          letterSpacing: 0.3,
                        ),
                      ),
                    ],
                  ],
                ),
                const SizedBox(height: 8),
                Text(
                  session.title,
                  style: TextStyle( 
                    fontSize: isMobile ? 18 : 24,
                    fontWeight: FontWeight.w900,
                    color: Colors.white,
                    height: 1.15,
                  ),
                ),
                const SizedBox(height: 10),
                // Date · Location · Duration
                Wrap(
                  spacing: 12,
                  runSpacing: 6,
                  children: [
                    _InfoPill(
                      icon: Icons.calendar_today_rounded,
                      text: session.dates,
                      color: AppTheme.hosiPeach,
                    ),
                    _InfoPill(
                      icon: Icons.location_on_rounded,
                      text: '${session.flag} ${session.city}, ${session.country}',
                      color: Colors.white.withValues(alpha: 0.7),
                    ),
                    _InfoPill(
                      icon: Icons.schedule_rounded,
                      text: session.isProfessional
                          ? '3-Day Intensive'
                          : '5-Day Intensive',
                      color: Colors.white.withValues(alpha: 0.7),
                    ),
                  ],
                ),
                const SizedBox(height: 10),
                // Price + seats + certified strip
                Wrap(
                  spacing: 8,
                  runSpacing: 6,
                  children: [
                    _TagChip(
                      icon: Icons.payments_rounded,
                      label: priceStr,
                      color: const Color(0xFF4CAF50),
                    ),
                    if (seats != null)
                      _TagChip(
                        icon: Icons.event_seat_rounded,
                        label: session.isFull
                            ? 'Session Full'
                            : '$seats seats left',
                        color: session.isFull
                            ? Colors.red
                            : seats <= 10
                                ? Colors.orange
                                : Colors.white.withValues(alpha: 0.6),
                      ),
                    _TagChip(
                      icon: Icons.verified_rounded,
                      label: 'AI CERTs™ Certified',
                      color: const Color(0xFFF5A623),
                    ),
                  ],
                ),
              ],
            ),
          ),

          // Close
          IconButton(
            onPressed: () => Navigator.of(context).pop(),
            icon: const Icon(
              Icons.close_rounded,
              color: Colors.white54,
              size: 20,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildBulletsShimmer() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _SectionLabel('About This Programme'),
        const SizedBox(height: 10),
        ...List.generate(
          3,
          (i) => Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Container(
              height: 14,
              width: double.infinity,
              decoration: BoxDecoration(
                color: Colors.white.withValues(alpha: 0.07),
                borderRadius: BorderRadius.circular(6),
              ),
            ),
          ),
        ),
        const SizedBox(height: 24),
      ],
    );
  }
}

// ── Small shared widgets ──────────────────────────────────────────────────────

class _TypeBadge extends StatelessWidget {
  final bool isProfessional;
  const _TypeBadge(this.isProfessional);

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 3),
      decoration: BoxDecoration(
        color: isProfessional
            ? const Color(0xFF1B5E20).withValues(alpha: 0.85)
            : const Color(0xFF0D47A1).withValues(alpha: 0.85),
        borderRadius: BorderRadius.circular(5),
      ),
      child: Text(
        isProfessional ? 'PROFESSIONAL MASTERCLASS' : 'TECHNICAL MASTERCLASS',
        style: const TextStyle(
          color: Colors.white,
          fontSize: 8.5,
          fontWeight: FontWeight.w800,
          letterSpacing: 1.1,
        ),
      ),
    );
  }
}

class _InfoPill extends StatelessWidget {
  final IconData icon;
  final String text;
  final Color color;
  const _InfoPill(
      {required this.icon, required this.text, required this.color});

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 11, color: color),
        const SizedBox(width: 4),
        Text(text,
            style:
                TextStyle(color: color, fontSize: 11.5, fontWeight: FontWeight.w600)),
      ],
    );
  }
}

class _TagChip extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color color;
  const _TagChip(
      {required this.icon, required this.label, required this.color});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.10),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: color.withValues(alpha: 0.30), width: 1),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 12, color: color),
          const SizedBox(width: 5),
          Text(label,
              style: TextStyle(
                  color: color,
                  fontSize: 11,
                  fontWeight: FontWeight.w700,
                  letterSpacing: 0.2)),
        ],
      ),
    );
  }
}

class _SectionLabel extends StatelessWidget {
  final String text;
  const _SectionLabel(this.text);

  @override
  Widget build(BuildContext context) {
    return Text(
      text.toUpperCase(),
      style: TextStyle( 
        fontSize: 10.5,
        fontWeight: FontWeight.w800,
        color: const Color(0xFFF5A623),
        letterSpacing: 1.2,
      ),
    );
  }
}

class _ApiBulletRow extends StatelessWidget {
  final String text;
  const _ApiBulletRow(this.text);

  @override
  Widget build(BuildContext context) {
    // Split at first colon to visually separate bold label from body
    final colon = text.indexOf(':');
    String label = '';
    String body = text;
    if (colon > 0 && colon < 40) {
      label = text.substring(0, colon + 1);
      body = text.substring(colon + 1).trim();
    }
    return Padding(
      padding: const EdgeInsets.only(bottom: 9),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsets.only(top: 5),
            child: Container(
              width: 5,
              height: 5,
              decoration: BoxDecoration(
                color: AppTheme.hosiPeach,
                shape: BoxShape.circle,
              ),
            ),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: RichText(
              text: TextSpan(
                children: [
                  if (label.isNotEmpty)
                    TextSpan(
                      text: '$label ',
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 13,
                        fontWeight: FontWeight.w700,
                        height: 1.5,
                      ),
                    ),
                  TextSpan(
                    text: body,
                    style: TextStyle(
                      color: Colors.white.withValues(alpha: 0.70),
                      fontSize: 13,
                      fontWeight: FontWeight.w400,
                      height: 1.5,
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _AudienceChip extends StatelessWidget {
  final String label;
  const _AudienceChip(this.label);

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 5),
      decoration: BoxDecoration(
        color: Colors.white.withValues(alpha: 0.06),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: Colors.white.withValues(alpha: 0.12)),
      ),
      child: Text(label,
          style: const TextStyle(
              color: Colors.white, fontSize: 12, fontWeight: FontWeight.w500)),
    );
  }
}

class _ModuleRow extends StatelessWidget {
  final int number;
  final String title;
  final String description;
  const _ModuleRow(
      {required this.number,
      required this.title,
      required this.description});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 26,
            height: 26,
            decoration: BoxDecoration(
              color: AppTheme.hosiPeach.withValues(alpha: 0.14),
              borderRadius: BorderRadius.circular(6),
            ),
            child: Center(
              child: Text('$number',
                  style: const TextStyle(
                      color: Color(0xFFF79150),
                      fontSize: 11,
                      fontWeight: FontWeight.w900)),
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(title,
                    style: const TextStyle(
                        color: Colors.white,
                        fontSize: 13,
                        fontWeight: FontWeight.w700)),
                const SizedBox(height: 2),
                Text(description,
                    style: TextStyle(
                        color: Colors.white.withValues(alpha: 0.52),
                        fontSize: 12,
                        height: 1.4)),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _OutcomeRow extends StatelessWidget {
  final String text;
  const _OutcomeRow(this.text);

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(Icons.check_circle_rounded,
              size: 16, color: Color(0xFF4CAF50)),
          const SizedBox(width: 8),
          Expanded(
            child: Text(text,
                style: TextStyle(
                    color: Colors.white.withValues(alpha: 0.80),
                    fontSize: 13,
                    height: 1.5)),
          ),
        ],
      ),
    );
  }
}

class _ExamCard extends StatelessWidget {
  final String info;
  const _ExamCard(this.info);

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: Colors.white.withValues(alpha: 0.04),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Colors.white.withValues(alpha: 0.08)),
      ),
      child: Row(
        children: [
          const Icon(Icons.quiz_rounded, color: Color(0xFFF5A623), size: 20),
          const SizedBox(width: 12),
          Expanded(
            child: Text(info,
                style: TextStyle(
                    color: Colors.white.withValues(alpha: 0.70),
                    fontSize: 12.5,
                    height: 1.5)),
          ),
        ],
      ),
    );
  }
}

class _SeatsWarning extends StatelessWidget {
  final int seats;
  const _SeatsWarning(this.seats);

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
      decoration: BoxDecoration(
        color: Colors.orange.withValues(alpha: 0.10),
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: Colors.orange.withValues(alpha: 0.35)),
      ),
      child: Row(
        children: [
          const Icon(Icons.warning_amber_rounded,
              color: Colors.orange, size: 18),
          const SizedBox(width: 10),
          Expanded(
            child: Text(
              'Only $seats seats remaining — secure your spot now!',
              style: const TextStyle(
                  color: Colors.orange,
                  fontSize: 12.5,
                  fontWeight: FontWeight.w600),
            ),
          ),
        ],
      ),
    );
  }
}

// ── Static badge URL map (sourced from AICERTS API catalog) ──────────────────
// Used instantly while async API call is in-flight.

class _StaticBadgeMap {
  static const _base = 'https://www.aicerts.ai/wp-content/uploads';

  static const Map<String, String> _map = {
    'ai+ finance™': '$_base/2024/02/AIC_AI-Finance.svg',
    'ai+ developer™': '$_base/2024/02/AIC_AI-Developer.svg',
    'ai+ human resources™': '$_base/2024/02/AIC_AI-Human-Resources.svg',
    'ai+ engineer™': '$_base/2024/02/AIC_AI-Engineer.svg',
    'ai+ supply chain™': '$_base/2024/10/AIC_AI-Supply-Chain-1.svg',
    'ai+ vibe coder™': '$_base/2025/09/AIC_AI-Vibe-Coder.svg',
    'ai+ project manager™': '$_base/2024/02/AIC_AI-Project-Manager.svg',
    'ai+ project management practitioner™': '$_base/2025/09/AIC_AI-Project-Management-Practitioner.svg',
    'ai+ prompt engineer level 2™': '$_base/2024/10/AIC_AI-Prompt-Engineer-Level-2.svg',
    'ai+ agile pm fundamentals™': '$_base/2026/02/AIC_AI-Agile-Project-Management-Fundamentals.svg',
    'ai+ program director – practitioner™': '$_base/2025/09/AIC_AI-Program-Director-Practitioner.svg',
    'ai+ context engineering™': '$_base/2025/11/AIC_AI-Context-Engineering.svg',
    'ai+ legal™': '$_base/2024/02/AIC_AI-Legal.svg',
    'ai+ real estate™': '$_base/2025/09/AIC_AI-Real-Estate.svg',
    'ai+ security level 1™': '$_base/2024/10/AIC_AI-Security-Level-1-1.svg',
    'ai+ sales™': '$_base/2024/02/AIC_AI-Sales.svg',
    'ai+ marketing™': '$_base/2024/02/AIC_AI-Marketing.svg',
    'ai+ security level 2™': '$_base/2024/10/AIC_AI-Security-Level-2-1.svg',
    'ai+ customer service™': '$_base/2024/02/AIC_AI-Customer-Service.svg',
    'ai+ product manager™': '$_base/2024/02/AIC_AI-Product-Manager-1.svg',
    'ai+ security level 3™': '$_base/2024/10/AIC_AI-Security-Level-3-1.svg',
    'ai+ ethics™': '$_base/2024/02/AIC_AI-Ethics.svg',
    'ai+ writer™': '$_base/2024/02/AIC_AI-Writer.svg',
    'ai+ security compliance™': '$_base/2024/10/AIC_AI-Security-Compliance.svg',
    'ai+ researcher™': '$_base/2024/02/AIC_AI-Researcher.svg',
    'ai+ chief ai officer™': '$_base/2024/12/AIC_AI-Chief-AI-Officer-1.svg',
    'ai+ network™': '$_base/2024/10/AIC_AI-Network.svg',
    'ai+ government™': '$_base/2025/03/AIC_AI-Government.svg',
    'ai+ policy maker™': '$_base/2025/03/AIC_AI-Policy-Maker.svg',
    'ai+ ethical hacker™': '$_base/2024/02/AIC_AI-Ethical-Hacker.svg',
    'ai+ mining™': '$_base/2025/03/AIC_AI-Mining.svg',
    'ai+ telecommunications™': '$_base/2025/02/AIC_AI-Telecommunications.svg',
    'executive intro to rsaif': '$_base/2025/10/AIC_Practitioners-Playbook-for-RSAIF.svg',
  };

  static String? get(String title) {
    return _map[title.toLowerCase().trim()];
  }
}

// ── Curriculum data (curated per-course modules + outcomes) ──────────────────

class _Module {
  final String title;
  final String description;
  const _Module(this.title, this.description);
}

class _MasterclassDetails {
  final String summary;
  final List<String> audience;
  final List<_Module> modules;
  final List<String> outcomes;
  final String? examInfo;

  const _MasterclassDetails({
    required this.summary,
    required this.audience,
    required this.modules,
    required this.outcomes,
    this.examInfo,
  });

  static _MasterclassDetails forTitle(String title) {
    final key = title
        .replaceAll('™', '')
        .replaceAll('AI+ ', '')
        .trim()
        .toLowerCase();
    return _lookup[key] ?? _generic;
  }

  static const _generic = _MasterclassDetails(
    summary:
        'An intensive AI certification masterclass by AI CERTs™ — combining theory with hands-on practice to make you AI-ready in your professional field.',
    audience: ['Professionals', 'Managers', 'Team Leaders', 'Graduates'],
    modules: [
      _Module('Introduction to AI', 'Core concepts, key applications, and industry impact.'),
      _Module('AI Tools & Techniques', 'Practical AI frameworks and methodologies.'),
      _Module('Sector Applications', 'Domain-specific AI use cases and implementation.'),
      _Module('Ethics & Governance', 'Responsible AI, bias, and regulatory compliance.'),
      _Module('Strategy & Implementation', 'Building an AI roadmap for your organisation.'),
    ],
    outcomes: [
      'Official AI CERTs™ digital badge & certificate',
      'Competitive edge in the AI-transformed job market',
      'Practical frameworks you can apply immediately',
      '12 months of learning portal resource access',
    ],
    examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
  );

  static final Map<String, _MasterclassDetails> _lookup = {
    'finance': _MasterclassDetails(
      summary:
          'AI+ Finance™ is a fast-track executive masterclass teaching finance professionals how AI is transforming credit scoring, fraud detection, algorithmic trading, and risk management — no coding required.',
      audience: ['Financial Analysts', 'Risk Managers', 'CFOs', 'Investment Professionals', 'Fintech Leaders'],
      modules: [
        _Module('AI & Machine Learning Foundations', 'Key ML concepts and their evolution in finance.'),
        _Module('Data-Driven Decision Making', 'Extracting insights with AI for analysis & forecasting.'),
        _Module('Credit & Lending Transformation', 'AI-powered credit scoring and automated loan origination.'),
        _Module('Fraud Detection with AI', 'Real-time anomaly detection and ML for prevention.'),
        _Module('Algorithmic Trading & Forecasting', 'Predictive models, portfolio optimisation, market signals.'),
        _Module('Blockchain & Emerging Finance', 'DeFi, smart contracts, quantum computing, and RegTech.'),
      ],
      outcomes: [
        'Official AI+ Finance™ certificate & digital badge',
        'Analyse large financial datasets to drive strategy',
        'Implement real-time fraud detection and credit automation',
        'Competitive edge in AI-driven financial markets',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'developer': _MasterclassDetails(
      summary:
          'AI+ Developer™ equips software developers with skills to build intelligent applications using modern AI frameworks — integrating LLMs, computer vision, and automation pipelines into production systems.',
      audience: ['Software Developers', 'Full-Stack Engineers', 'Tech Leads', 'CS Graduates'],
      modules: [
        _Module('AI Development Fundamentals', 'Python, ML frameworks, and the modern AI stack.'),
        _Module('Large Language Models (LLMs)', 'Prompt engineering, fine-tuning, and API integration.'),
        _Module('Computer Vision', 'Image classification, object detection, and OpenCV.'),
        _Module('AI Automation & Pipelines', 'Building end-to-end ML workflows with modern tooling.'),
        _Module('Deploying AI Applications', 'Cloud deployment, APIs, and production best practices.'),
      ],
      outcomes: [
        'Build production-ready AI-powered applications',
        'Integrate LLMs and vision models into existing systems',
        'Automate complex workflows with AI pipelines',
        'AI+ Developer™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'human resources': _MasterclassDetails(
      summary:
          'AI+ Human Resources™ shows HR professionals how to harness AI for talent acquisition, predictive analytics, employee engagement, and building future-ready workforces.',
      audience: ['HR Managers', 'Talent Acquisition Specialists', 'CHROs', 'L&D Professionals'],
      modules: [
        _Module('AI in Modern HR', 'How AI is reshaping recruitment, retention, and performance.'),
        _Module('Intelligent Recruitment', 'AI-powered screening, bias reduction, and candidate ranking.'),
        _Module('Predictive People Analytics', 'Turnover prediction, engagement scoring, and workforce planning.'),
        _Module('AI-Powered Learning & Development', 'Personalised training and skills gap analysis.'),
        _Module('Ethics & Compliance in HR AI', 'Fairness, GDPR, and responsible AI in hiring.'),
      ],
      outcomes: [
        'Reduce time-to-hire with AI screening tools',
        'Predict and prevent employee turnover',
        'Build data-driven L&D programmes',
        'AI+ Human Resources™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'engineer': _MasterclassDetails(
      summary:
          'AI+ Engineer™ is a deep-dive technical masterclass for engineers building scalable AI systems — covering MLOps, model deployment, distributed training, and AI infrastructure at enterprise scale.',
      audience: ['AI/ML Engineers', 'Data Engineers', 'DevOps Engineers', 'Solutions Architects'],
      modules: [
        _Module('ML Systems Design', 'Architecting scalable ML platforms from scratch.'),
        _Module('MLOps & CI/CD for AI', 'Model versioning, monitoring, and automated retraining.'),
        _Module('Distributed Training', 'GPU clusters, data parallelism, and model sharding.'),
        _Module('Model Serving & APIs', 'REST/gRPC inference servers and latency optimisation.'),
        _Module('AI Observability', 'Drift detection, explainability, and production monitoring.'),
      ],
      outcomes: [
        'Build production ML pipelines at scale',
        'Implement MLOps best practices across the team',
        'Reduce model deployment time by 60%+',
        'AI+ Engineer™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'supply chain': _MasterclassDetails(
      summary:
          'AI+ Supply Chain™ empowers logistics and operations professionals to use AI for demand forecasting, inventory optimisation, supplier risk management, and autonomous procurement.',
      audience: ['Supply Chain Managers', 'Procurement Officers', 'Logistics Directors', 'Operations Analysts'],
      modules: [
        _Module('AI in Modern Supply Chains', 'End-to-end visibility, digital twins, and autonomous ops.'),
        _Module('Demand Forecasting with AI', 'Time-series models, seasonality, and demand sensing.'),
        _Module('Inventory Optimisation', 'Dynamic safety stock, just-in-time AI, and replenishment.'),
        _Module('Supplier Risk & ESG Analytics', 'Predictive risk scoring and sustainability metrics.'),
        _Module('Autonomous Procurement', 'AI-powered sourcing, contract intelligence, and negotiation.'),
      ],
      outcomes: [
        'Reduce stockouts and overstock with predictive ordering',
        'Identify supplier risks before they materialise',
        'Automate procurement decisions end-to-end',
        'AI+ Supply Chain™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'vibe coder': _MasterclassDetails(
      summary:
          'AI+ Vibe Coder™ is the masterclass for the new era of AI-assisted development — using natural language interfaces, LLM-powered IDEs, and collaborative AI tools to build software 10× faster.',
      audience: ['Developers', 'Product Managers who code', 'No-code builders', 'Startup Founders'],
      modules: [
        _Module('Vibe Coding Philosophy', 'Prompting as programming — the new developer mindset.'),
        _Module('AI-Powered IDEs', 'GitHub Copilot, Cursor, Windsurf, and Claude Code in practice.'),
        _Module('LLM-Driven Architecture', 'Generating, refactoring, and testing with AI.'),
        _Module('Building Faster with AI Agents', 'Agentic coding workflows and automation.'),
        _Module('Deploying Vibe-Built Apps', 'Quality gates, security, and production readiness.'),
      ],
      outcomes: [
        'Ship features 5–10× faster with AI assistance',
        'Master the most in-demand AI coding tools',
        'Build full-stack apps with natural language',
        'AI+ Vibe Coder™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'project manager': _MasterclassDetails(
      summary:
          'AI+ Project Manager™ equips PMs with AI-powered tools for planning, risk management, resource allocation, and stakeholder communication.',
      audience: ['Project Managers', 'Programme Managers', 'PMO Directors', 'Agile Coaches'],
      modules: [
        _Module('AI-Enhanced Project Planning', 'Smart scheduling, WBS generation, and effort estimation.'),
        _Module('Risk Intelligence', 'Predictive risk modelling and proactive mitigation.'),
        _Module('Resource Optimisation', 'AI-driven capacity planning and team productivity analytics.'),
        _Module('Stakeholder Communication', 'Automated reporting, sentiment analysis, NLP insights.'),
        _Module('Agile + AI Delivery', 'Sprint intelligence, backlog prioritisation, velocity prediction.'),
      ],
      outcomes: [
        'Deliver projects 30% faster with AI planning tools',
        'Predict and mitigate risks before they escalate',
        'Automate status reporting and stakeholder updates',
        'AI+ Project Manager™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'project management practitioner': _MasterclassDetails(
      summary:
          'AI+ Project Management Practitioner™ is an advanced certification for senior PMs and PMO leaders applying AI across enterprise project portfolios at scale.',
      audience: ['Senior PMs', 'PMO Directors', 'Portfolio Managers', 'Programme Directors'],
      modules: [
        _Module('Portfolio AI Intelligence', 'AI-driven portfolio prioritisation and governance.'),
        _Module('Advanced Risk Analytics', 'Monte Carlo simulations, ML risk scoring, scenario planning.'),
        _Module('Enterprise Resource Management', 'AI for cross-project capacity and competency management.'),
        _Module('Change Management with AI', 'Predicting adoption, sentiment, and transformation success.'),
        _Module('AI PMO Transformation', 'Building an AI-first PMO and digital project office.'),
      ],
      outcomes: [
        'Lead AI transformation across entire project portfolios',
        'Apply advanced risk analytics to enterprise programmes',
        'Build a data-driven, AI-enabled PMO',
        'AI+ PM Practitioner™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'prompt engineer level 2': _MasterclassDetails(
      summary:
          'AI+ Prompt Engineer Level 2™ advances practitioners beyond basics — mastering chain-of-thought, multi-agent orchestration, context engineering, and adversarial prompt testing.',
      audience: ['AI Practitioners', 'LLM Developers', 'Content Strategists', 'AI Product Managers'],
      modules: [
        _Module('Advanced Prompt Patterns', 'Chain-of-thought, tree-of-thought, and few-shot mastery.'),
        _Module('Multi-Agent Orchestration', 'Designing agent pipelines and tool-use workflows.'),
        _Module('Context Engineering', 'System prompts, memory, and long-context management.'),
        _Module('Adversarial Prompting & Safety', 'Jailbreak testing, red-teaming, and guardrails.'),
        _Module('Production Prompt Systems', 'Prompt versioning, evaluation, and A/B testing.'),
      ],
      outcomes: [
        'Build sophisticated multi-agent AI systems',
        'Create reliable production-grade prompt pipelines',
        'Red-team and secure AI deployments effectively',
        'AI+ Prompt Engineer L2™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'agile pm fundamentals': _MasterclassDetails(
      summary:
          'AI+ Agile PM Fundamentals™ teaches agile practitioners how AI augments sprint planning, backlog management, retrospectives, and continuous delivery.',
      audience: ['Scrum Masters', 'Agile Coaches', 'Product Owners', 'Dev Team Leads'],
      modules: [
        _Module('Agile Meets AI', 'Where AI and agile intersect and amplify each other.'),
        _Module('AI-Augmented Sprint Planning', 'Story estimation, capacity planning, velocity prediction.'),
        _Module('Intelligent Backlog Management', 'AI-ranked priorities and automated user story generation.'),
        _Module('Retrospective Intelligence', 'Sentiment analysis and pattern recognition across sprints.'),
        _Module('Continuous Delivery with AI', 'Predictive quality gates and release optimisation.'),
      ],
      outcomes: [
        'Run more effective sprints with AI-powered planning',
        'Auto-generate and rank user stories effortlessly',
        'Identify team blockers before they slow delivery',
        'AI+ Agile PM Fundamentals™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'program director – practitioner': _MasterclassDetails(
      summary:
          'AI+ Program Director – Practitioner™ prepares senior programme leaders to govern large-scale AI transformation initiatives and lead enterprise change.',
      audience: ['Programme Directors', 'C-Suite Executives', 'Head of PMO', 'Transformation Leaders'],
      modules: [
        _Module('AI Programme Governance', 'Frameworks for overseeing AI-driven transformation.'),
        _Module('Benefits Realisation with AI', 'Measuring, tracking, and maximising AI programme ROI.'),
        _Module('Executive Stakeholder Management', 'AI-enabled reporting and board-level communication.'),
        _Module('Scaling AI Across the Enterprise', 'Centres of excellence, AI literacy, and culture.'),
        _Module('Regulatory & Ethical AI at Scale', 'EU AI Act, governance frameworks, and risk boards.'),
      ],
      outcomes: [
        'Govern multi-million-dollar AI programmes',
        'Demonstrate measurable ROI from AI investment',
        'Build enterprise AI centres of excellence',
        'AI+ Program Director Practitioner™ certificate',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'context engineering': _MasterclassDetails(
      summary:
          'AI+ Context Engineering™ is a cutting-edge technical masterclass on designing, managing, and optimising context windows, memory, and retrieval systems for modern LLM applications.',
      audience: ['AI Engineers', 'LLM Developers', 'Backend Engineers', 'AI Researchers'],
      modules: [
        _Module('Context Window Mastery', 'Token management, truncation strategies, and long-context models.'),
        _Module('Retrieval-Augmented Generation (RAG)', 'Vector stores, chunking, and hybrid retrieval.'),
        _Module('Memory Architectures', 'Short-term, long-term, and episodic memory for AI agents.'),
        _Module('Semantic Caching', 'Reducing LLM costs with intelligent caching layers.'),
        _Module('Context Evaluation & Benchmarking', 'Measuring relevance, faithfulness, and context quality.'),
      ],
      outcomes: [
        'Build production RAG systems at scale',
        'Design efficient LLM memory architectures',
        'Reduce AI inference costs with smart caching',
        'AI+ Context Engineering™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'legal': _MasterclassDetails(
      summary:
          'AI+ Legal™ equips legal professionals to leverage AI in contract review, legal research, due diligence, compliance monitoring, and litigation prediction.',
      audience: ['Lawyers', 'Legal Counsels', 'Compliance Officers', 'Paralegal Professionals'],
      modules: [
        _Module('AI in Legal Practice', 'How AI is reshaping the legal profession and law firms.'),
        _Module('Contract Intelligence', 'AI-powered contract review, clause extraction, risk flagging.'),
        _Module('Legal Research with AI', 'Accelerating case research and precedent discovery.'),
        _Module('Compliance & Regulatory AI', 'Automated compliance monitoring and regulatory change tracking.'),
        _Module('Litigation Analytics & Prediction', 'AI tools for case outcome prediction and strategy.'),
      ],
      outcomes: [
        'Review contracts 10× faster with AI tools',
        'Automate compliance monitoring workflows',
        'Predict litigation outcomes with data analytics',
        'AI+ Legal™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'real estate': _MasterclassDetails(
      summary:
          'AI+ Real Estate™ shows property professionals how AI is transforming valuation, investment analysis, property search, tenant management, and smart building operations.',
      audience: ['Real Estate Agents', 'Property Investors', 'Asset Managers', 'PropTech Professionals'],
      modules: [
        _Module('AI Property Valuation', 'Automated valuation models (AVMs) and market prediction.'),
        _Module('Investment Intelligence', 'AI-driven ROI analysis, deal scoring, and portfolio optimisation.'),
        _Module('Smart Property Search', 'NLP-powered matching and recommendation engines.'),
        _Module('Tenant Analytics & Management', 'Predictive maintenance, churn prediction, and AI leasing.'),
        _Module('Smart Buildings & IoT', 'AI-powered energy optimisation, security, and building ops.'),
      ],
      outcomes: [
        'Predict property values with AI models',
        'Identify high-return investment opportunities faster',
        'Automate tenant communications and maintenance',
        'AI+ Real Estate™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'security level 1': _MasterclassDetails(
      summary:
          'AI+ Security Level 1™ introduces cybersecurity professionals to AI-powered threat detection, automated incident response, and building intelligent security operations centres.',
      audience: ['Security Analysts', 'IT Professionals', 'SOC Analysts', 'Network Administrators'],
      modules: [
        _Module('AI in Cybersecurity', 'How ML transforms threat detection and security operations.'),
        _Module('Threat Intelligence with AI', 'AI-powered threat hunting and indicator correlation.'),
        _Module('Anomaly & Intrusion Detection', 'Behavioural analytics and AI-driven IDS systems.'),
        _Module('Automated Incident Response', 'SOAR platforms, AI playbooks, and automated triage.'),
        _Module('AI Security Operations Centre', 'Building an AI-first SOC with modern tooling.'),
      ],
      outcomes: [
        'Detect threats 3× faster with AI analytics',
        'Automate repetitive SOC tasks efficiently',
        'Build AI-powered incident response playbooks',
        'AI+ Security Level 1™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'sales': _MasterclassDetails(
      summary:
          'AI+ Sales™ equips sales professionals with AI tools for lead scoring, pipeline intelligence, personalised outreach, churn prevention, and AI-assisted negotiation.',
      audience: ['Sales Managers', 'Account Executives', 'CROs', 'Sales Operations Professionals'],
      modules: [
        _Module('AI-Powered Lead Intelligence', 'Predictive lead scoring and opportunity prioritisation.'),
        _Module('Pipeline & Revenue Analytics', 'AI-driven forecasting and deal health monitoring.'),
        _Module('Personalised Outreach at Scale', 'LLM-generated proposals and hyper-personalised messaging.'),
        _Module('Churn Prediction & Retention', 'Customer health scores and proactive intervention.'),
        _Module('AI Negotiation & Closing', 'Sentiment analysis, objection handling, and AI coaching.'),
      ],
      outcomes: [
        'Increase win rates with AI-scored opportunities',
        'Personalise outreach to thousands automatically',
        'Predict churn and retain high-value customers',
        'AI+ Sales™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'marketing': _MasterclassDetails(
      summary:
          'AI+ Marketing™ teaches marketers how to use AI for audience segmentation, content generation, campaign optimisation, attribution modelling, and personalised customer journeys.',
      audience: ['Marketing Managers', 'CMOs', 'Digital Marketers', 'Content Strategists'],
      modules: [
        _Module('AI Audience Intelligence', 'Segmentation, lookalike modelling, and persona generation.'),
        _Module('Generative Content at Scale', 'AI copy, images, video, and campaign assets.'),
        _Module('Campaign Optimisation', 'Multivariate testing, budget allocation, and bid strategies.'),
        _Module('Attribution & Analytics', 'Multi-touch attribution and AI-powered ROI modelling.'),
        _Module('Personalised Customer Journeys', 'Real-time AI personalisation and recommendation engines.'),
      ],
      outcomes: [
        'Produce 10× more content with AI assistance',
        'Improve campaign ROI with intelligent optimisation',
        'Build personalised customer journeys at scale',
        'AI+ Marketing™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'security level 2': _MasterclassDetails(
      summary:
          'AI+ Security Level 2™ advances practitioners to offensive security with AI — penetration testing augmentation, adversarial ML, model poisoning, and AI-assisted red teaming.',
      audience: ['Security Engineers', 'Penetration Testers', 'Red Team Analysts', 'Security Researchers'],
      modules: [
        _Module('Adversarial Machine Learning', 'Attacks on ML models: evasion, poisoning, and inference.'),
        _Module('AI-Augmented Penetration Testing', 'Automated vulnerability discovery and exploitation.'),
        _Module('Red Team AI Automation', 'AI-powered recon, phishing generation, lateral movement.'),
        _Module('Securing ML Pipelines', 'Protecting training data, models, and inference infrastructure.'),
        _Module('AI Threat Modelling', 'Systematic threat modelling for AI-integrated systems.'),
      ],
      outcomes: [
        'Execute AI-assisted penetration testing efficiently',
        'Understand and defend against adversarial ML attacks',
        'Secure ML pipelines end-to-end',
        'AI+ Security Level 2™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'customer service': _MasterclassDetails(
      summary:
          'AI+ Customer Service™ empowers CX professionals to build AI-powered support systems — chatbots, sentiment analysis, smart routing, agent assist, and predictive service recovery.',
      audience: ['CX Managers', 'Contact Centre Leaders', 'Support Team Leads', 'CX Directors'],
      modules: [
        _Module('AI Chatbots & Virtual Agents', 'Building conversational AI for first-line support.'),
        _Module('Sentiment Analysis & VoC', 'Real-time customer emotion detection and feedback mining.'),
        _Module('Intelligent Ticket Routing', 'AI classification, priority scoring, and smart assignment.'),
        _Module('Agent Assist & Copilot', 'Real-time AI suggestions and knowledge surfacing for agents.'),
        _Module('Predictive Service Recovery', 'Identifying at-risk customers and proactive intervention.'),
      ],
      outcomes: [
        'Deflect 40%+ of tickets with AI chatbots',
        'Improve CSAT with sentiment-driven service recovery',
        'Equip agents with real-time AI assistance',
        'AI+ Customer Service™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'product manager': _MasterclassDetails(
      summary:
          'AI+ Product Manager™ teaches PMs how to integrate AI into product strategy, user research, feature prioritisation, roadmapping, and AI-native product development.',
      audience: ['Product Managers', 'CPOs', 'Product Directors', 'UX Researchers'],
      modules: [
        _Module('AI-Native Product Strategy', 'Where to embed AI for maximum user and business value.'),
        _Module('AI User Research', 'Synthesising user feedback at scale with NLP.'),
        _Module('Feature Prioritisation with AI', 'AI-scored backlogs and impact-effort modelling.'),
        _Module('AI Roadmapping', 'Dynamic roadmaps informed by usage data and market signals.'),
        _Module('Measuring AI Product Success', 'KPIs, A/B testing, and AI feature evaluation.'),
      ],
      outcomes: [
        'Define compelling AI product strategies',
        'Synthesise user research 5× faster',
        'Build data-driven, dynamic product roadmaps',
        'AI+ Product Manager™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'security level 3': _MasterclassDetails(
      summary:
          'AI+ Security Level 3™ is an advanced certification for security architects designing AI-resilient enterprise systems, AI governance frameworks, and zero-trust AI architectures.',
      audience: ['Security Architects', 'CISOs', 'Enterprise Security Leaders', 'AI Governance Officers'],
      modules: [
        _Module('Zero-Trust AI Architecture', 'Designing secure-by-default AI-integrated infrastructures.'),
        _Module('AI Governance & Policy', 'Enterprise AI policies, standards, and risk frameworks.'),
        _Module('Secure AI Model Deployment', 'Encryption, access control, and AI supply chain security.'),
        _Module('Advanced Threat Intelligence', 'Nation-state actors, AI-powered APTs, and attribution.'),
        _Module('Incident Management for AI', 'AI-specific playbooks, forensics, and crisis response.'),
      ],
      outcomes: [
        'Design enterprise AI security architectures',
        'Establish AI governance frameworks',
        'Lead AI-specific incident response',
        'AI+ Security Level 3™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'ethics': _MasterclassDetails(
      summary:
          'AI+ Ethics™ equips professionals with frameworks for responsible AI — addressing bias, fairness, transparency, accountability, and the societal impact of AI systems.',
      audience: ['AI Practitioners', 'Policy Makers', 'HR Leaders', 'Legal & Compliance Officers'],
      modules: [
        _Module('Foundations of AI Ethics', 'Core principles: fairness, accountability, transparency, privacy.'),
        _Module('Bias Detection & Mitigation', 'Identifying, measuring, and reducing algorithmic bias.'),
        _Module('Explainable AI (XAI)', 'Making AI decisions interpretable to humans.'),
        _Module('Regulatory Frameworks', 'EU AI Act, UNESCO recommendations, and national standards.'),
        _Module('Building an Ethical AI Culture', 'Governance boards, red teams, and ethical reviews.'),
      ],
      outcomes: [
        'Audit AI systems for bias and fairness',
        'Apply explainability techniques to ML models',
        'Navigate global AI regulatory requirements',
        'AI+ Ethics™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'writer': _MasterclassDetails(
      summary:
          'AI+ Writer™ is designed for content professionals who want to harness generative AI for long-form writing, journalism, technical documentation, and marketing copy — with quality and voice preserved.',
      audience: ['Content Writers', 'Journalists', 'Technical Writers', 'Marketing Copywriters'],
      modules: [
        _Module('Generative Writing Fundamentals', 'How LLMs generate text and how to direct them effectively.'),
        _Module('Prompt Crafting for Writers', 'Advanced prompting for style, tone, and voice consistency.'),
        _Module('AI-Assisted Research & Fact-Checking', 'Using AI tools for research while maintaining accuracy.'),
        _Module('Long-Form Content with AI', 'Structuring articles, reports, and books with AI collaboration.'),
        _Module('Ethical & Legal Considerations', 'Copyright, plagiarism, and responsible AI content use.'),
      ],
      outcomes: [
        'Produce high-quality AI-assisted content at scale',
        'Maintain authentic voice while leveraging AI efficiency',
        'Navigate copyright and ethical concerns in AI writing',
        'AI+ Writer™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'security compliance': _MasterclassDetails(
      summary:
          'AI+ Security Compliance™ prepares compliance officers to navigate AI deployment and regulatory requirements — including GDPR, ISO 27001, SOC 2, HIPAA, and the EU AI Act.',
      audience: ['Compliance Officers', 'Risk Managers', 'DPOs', 'Security Auditors'],
      modules: [
        _Module('AI Regulatory Landscape', 'Overview of global AI regulations and compliance obligations.'),
        _Module('EU AI Act Deep Dive', 'Risk categories, conformity assessments, and documentation.'),
        _Module('Data Privacy & AI', 'GDPR implications for AI training data and model outputs.'),
        _Module('Security Standards for AI', 'ISO 27001, SOC 2, and AI-specific control frameworks.'),
        _Module('Audit & Certification', 'Preparing for AI compliance audits and certification.'),
      ],
      outcomes: [
        'Navigate EU AI Act requirements confidently',
        'Implement GDPR-compliant AI data practices',
        'Prepare comprehensive AI compliance documentation',
        'AI+ Security Compliance™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'researcher': _MasterclassDetails(
      summary:
          'AI+ Researcher™ equips academic and industry researchers with AI tools for literature review, hypothesis generation, experimental design, data analysis, and research publication acceleration.',
      audience: ['Academic Researchers', 'R&D Professionals', 'Data Scientists', 'Policy Researchers'],
      modules: [
        _Module('AI Literature Review', 'Systematic reviews with AI: search, screen, synthesise.'),
        _Module('Hypothesis Generation with LLMs', 'Using AI to explore novel research directions.'),
        _Module('AI-Augmented Data Analysis', 'Statistical AI tools and automated insights.'),
        _Module('Research Writing with AI', 'Drafting, editing, and formatting academic papers.'),
        _Module('Research Ethics in the AI Era', 'Authorship, reproducibility, and AI disclosure standards.'),
      ],
      outcomes: [
        'Complete literature reviews in hours not weeks',
        'Generate and test hypotheses with AI assistance',
        'Write and publish research faster',
        'AI+ Researcher™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'chief ai officer': _MasterclassDetails(
      summary:
          'AI+ Chief AI Officer™ (CAIO) is the premier executive certification for C-suite leaders responsible for enterprise AI strategy, governance, investment decisions, and organisational AI transformation.',
      audience: ['CTOs', 'CIOs', 'CDOs', 'CEO Sponsors of AI', 'Board Members'],
      modules: [
        _Module('AI Strategy & Vision', 'Defining enterprise AI ambition and competitive differentiation.'),
        _Module('AI Investment & ROI', 'Business cases, portfolio management, and value measurement.'),
        _Module('AI Talent & Organisation', 'Building AI teams, skills frameworks, and culture.'),
        _Module('AI Risk & Governance', 'Ethics boards, model risk management, and audit frameworks.'),
        _Module('Regulatory Engagement', 'Engaging regulators, shaping policy, and thought leadership.'),
      ],
      outcomes: [
        'Lead enterprise AI strategy at board level',
        'Build a world-class AI governance framework',
        'Drive measurable business value from AI investment',
        'AI+ Chief AI Officer™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'network': _MasterclassDetails(
      summary:
          'AI+ Network™ teaches network engineers and architects how AI is transforming network management — from intelligent traffic routing and anomaly detection to self-healing networks and AIOps.',
      audience: ['Network Engineers', 'Network Architects', 'NOC Analysts', 'Telecom Professionals'],
      modules: [
        _Module('AI in Network Operations', 'AIOps fundamentals and network intelligence overview.'),
        _Module('Intelligent Traffic Management', 'AI-driven load balancing, QoS, and SD-WAN optimisation.'),
        _Module('Network Anomaly Detection', 'ML-based intrusion detection and fault prediction.'),
        _Module('Self-Healing Networks', 'Automated remediation and predictive maintenance.'),
        _Module('5G & AI Integration', 'AI at the network edge and intelligent 5G management.'),
      ],
      outcomes: [
        'Implement AIOps for network operations',
        'Detect and remediate network faults autonomously',
        'Optimise network performance with AI traffic management',
        'AI+ Network™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'government': _MasterclassDetails(
      summary:
          'AI+ Government™ equips public sector leaders with the knowledge to drive AI adoption in government services, policy design, public administration, and citizen experience.',
      audience: ['Government Officials', 'Public Sector Leaders', 'Policy Advisors', 'Civil Servants'],
      modules: [
        _Module('AI in Public Administration', 'Automating government processes and improving services.'),
        _Module('Data-Driven Policy Making', 'Using AI for evidence-based policy design and impact assessment.'),
        _Module('Citizen Service Innovation', 'AI chatbots, digital identity, and seamless public services.'),
        _Module('AI Ethics in Government', 'Fairness, transparency, and accountability in public AI.'),
        _Module('Digital Transformation Strategy', 'Building a government AI roadmap and digital capability.'),
      ],
      outcomes: [
        'Lead AI transformation of public services',
        'Design evidence-based policies with AI analytics',
        'Improve citizen satisfaction through intelligent services',
        'AI+ Government™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'policy maker': _MasterclassDetails(
      summary:
          'AI+ Policy Maker™ provides regulators and policy professionals with frameworks to understand, regulate, and shape AI development in ways that maximise societal benefit.',
      audience: ['Regulators', 'Policy Officials', 'Think Tank Researchers', 'IR Professionals'],
      modules: [
        _Module('Global AI Policy Landscape', 'Comparing national AI strategies and regulatory approaches.'),
        _Module('Risk-Based AI Regulation', 'Designing proportionate, innovation-friendly AI rules.'),
        _Module('AI Standards & Certification', 'ISO, IEEE, and government AI standards frameworks.'),
        _Module('AI & Democracy', 'Disinformation, electoral integrity, and AI governance.'),
        _Module('International AI Governance', 'UN, OECD, and multilateral AI cooperation frameworks.'),
      ],
      outcomes: [
        'Design effective AI regulatory frameworks',
        'Engage with international AI governance bodies',
        'Balance innovation and societal protection',
        'AI+ Policy Maker™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'ethical hacker': _MasterclassDetails(
      summary:
          'AI+ Ethical Hacker™ combines traditional penetration testing with AI-powered offensive tools — equipping security professionals to find vulnerabilities faster and deliver more comprehensive findings.',
      audience: ['Ethical Hackers', 'Penetration Testers', 'Security Consultants'],
      modules: [
        _Module('AI-Augmented Reconnaissance', 'OSINT automation, target profiling, and AI-assisted scanning.'),
        _Module('Intelligent Vulnerability Discovery', 'ML-driven fuzzing and automated exploit generation.'),
        _Module('Social Engineering with AI', 'AI-generated phishing, deepfakes, and vishing.'),
        _Module('AI Post-Exploitation', 'Lateral movement automation and AI-assisted persistence.'),
        _Module('AI-Powered Reporting', 'Automated pentest report generation and executive summaries.'),
      ],
      outcomes: [
        'Conduct penetration tests 3× faster with AI tools',
        'Identify vulnerabilities traditional scanners miss',
        'Generate comprehensive pentest reports automatically',
        'AI+ Ethical Hacker™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'mining': _MasterclassDetails(
      summary:
          'AI+ Mining™ shows mining engineers and operations managers how AI transforms ore body modelling, predictive maintenance, safety monitoring, and autonomous mining operations.',
      audience: ['Mining Engineers', 'Operations Managers', 'Safety Officers', 'Mining Executives'],
      modules: [
        _Module('AI in Modern Mining', 'Digital twins, sensor fusion, and intelligent mine management.'),
        _Module('Ore Body Modelling with AI', 'ML-enhanced geological modelling and grade prediction.'),
        _Module('Predictive Equipment Maintenance', 'Condition monitoring, failure prediction, and optimisation.'),
        _Module('Safety & Environmental AI', 'Real-time hazard detection, air quality, and compliance.'),
        _Module('Autonomous Mining Operations', 'AI-driven haul trucks, drills, and process automation.'),
      ],
      outcomes: [
        'Reduce equipment downtime with predictive maintenance',
        'Improve ore recovery with AI geological modelling',
        'Enhance mine safety with real-time AI monitoring',
        'AI+ Mining™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'telecommunications': _MasterclassDetails(
      summary:
          'AI+ Telecommunications™ prepares telecom professionals for the AI revolution in networks — from intelligent spectrum management and predictive churn to AI-powered customer experience.',
      audience: ['Telecom Engineers', 'Network Managers', 'CX Professionals', 'Telecom Executives'],
      modules: [
        _Module('AI in Telecoms Overview', 'AI applications across the full telecom value chain.'),
        _Module('Intelligent Network Management', 'AI-driven fault prediction, self-optimisation, automation.'),
        _Module('Spectrum & Resource Optimisation', 'ML-based spectrum allocation and energy efficiency.'),
        _Module('Customer Experience AI', 'Predictive churn, personalised offers, and AI service recovery.'),
        _Module('5G & AI Convergence', 'Network slicing, edge AI, and AI-native 5G architectures.'),
      ],
      outcomes: [
        'Reduce network downtime with AI fault prediction',
        'Improve customer retention with churn analytics',
        'Optimise spectrum usage and energy consumption',
        'AI+ Telecommunications™ certificate & digital badge',
      ],
      examInfo: 'Exam: 50 MCQ · 90 minutes · 70% passing score · Online proctored',
    ),
    'executive intro to rsaif': _MasterclassDetails(
      summary:
          'Executive Intro to RSAIF (Responsible, Scalable, Accountable, Inclusive Finance) provides senior financial and regulatory leaders with an AI-grounded framework for building equitable, responsible financial systems.',
      audience: ['Finance Executives', 'Regulators', 'Central Bankers', 'ESG Leaders', 'Development Finance Leaders'],
      modules: [
        _Module('RSAIF Framework Overview', 'Principles of responsible, scalable, and inclusive AI finance.'),
        _Module('AI in Financial Inclusion', 'Reaching underserved markets with AI-powered financial services.'),
        _Module('Accountability in AI Finance', 'Governance, model explainability, and audit trails.'),
        _Module('Scalable AI Financial Infrastructure', 'Cloud, APIs, and data architecture for inclusive finance.'),
        _Module('Regulatory Approaches to RSAIF', 'Sandbox frameworks, policy design, and international cooperation.'),
      ],
      outcomes: [
        'Apply RSAIF principles to financial product design',
        'Build accountability frameworks for AI-driven finance',
        'Extend financial services to underserved populations',
        'Executive RSAIF certificate & digital badge',
      ],
      examInfo: 'Executive format · No formal exam · Certificate of completion awarded',
    ),
  };
}
