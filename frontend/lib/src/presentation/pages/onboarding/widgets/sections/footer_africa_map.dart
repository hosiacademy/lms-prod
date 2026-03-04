import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

// ── Contact data ──────────────────────────────────────────────────────────────

class _Office {
  final String flag;
  final String country;
  final String city;
  final String? email;
  final String? phone;
  /// Normalized position on the ChatGPT Africa map image (0–1).
  final double nx;
  final double ny;

  const _Office({
    required this.flag,
    required this.country,
    required this.city,
    this.email,
    this.phone,
    required this.nx,
    required this.ny,
  });
}

/// Calibrated for full-Africa map (AfricaMap.png, 1024×1536 px, white background).
/// Geographic extent: ~20°W–52°E lon, ~37°N–35°S lat (8 % margin each side).
/// Projection: nx = 0.01083 * lon + 0.327 ; ny = 0.01208 * (37 − lat) + 0.065
const _kOffices = [
  _Office(
    flag: '🇿🇦', country: 'South Africa', city: 'Johannesburg',
    email: 'info@hosiacademy.com', phone: '+27 (0) 11 023 1995',
    nx: 0.630, ny: 0.826,  // 28°E, 26°S
  ),
  _Office(
    flag: '🇰🇪', country: 'Kenya', city: 'Nairobi',
    email: 'info@hosiacademy.com', phone: '+27 (0) 11 023 1995',
    nx: 0.728, ny: 0.528,  // 37°E,  1°S
  ),
  _Office(
    flag: '🇿🇲', country: 'Zambia', city: 'Lusaka',
    email: 'info@hosiacademy.com', phone: '+27 (0) 11 023 1995',
    nx: 0.633, ny: 0.698,  // 28°E, 15°S
  ),
  _Office(
    flag: '🇿🇼', country: 'Zimbabwe', city: 'Harare',
    email: 'info@hosiacademy.com', phone: '+27 (0) 11 023 1995',
    nx: 0.664, ny: 0.727,  // 31°E, 18°S
  ),
  _Office(
    flag: '🇧🇼', country: 'Botswana', city: 'Gaborone',
    email: 'info@hosiacademy.com', phone: '+27 (0) 11 023 1995',
    nx: 0.607, ny: 0.809,  // 26°E, 25°S
  ),
];

// ── Widget ────────────────────────────────────────────────────────────────────

/// Embedded interactive Africa contacts map for the onboarding footer.
/// Shows the ChatGPT-generated Africa map image with tappable country dots.
/// Tapping a dot reveals the office contact card on the right / below.
class FooterAfricaMap extends StatefulWidget {
  const FooterAfricaMap({super.key});

  @override
  State<FooterAfricaMap> createState() => _FooterAfricaMapState();
}

class _FooterAfricaMapState extends State<FooterAfricaMap>
    with SingleTickerProviderStateMixin {
  _Office _selected = _kOffices.first; // SA selected by default
  late AnimationController _anim;
  late Animation<double> _fade;

  @override
  void initState() {
    super.initState();
    _anim = AnimationController(
        vsync: this, duration: const Duration(milliseconds: 220));
    _fade = CurvedAnimation(parent: _anim, curve: Curves.easeOut);
    _anim.forward();
  }

  @override
  void dispose() {
    _anim.dispose();
    super.dispose();
  }

  void _pick(_Office office) {
    if (office == _selected) return;
    _anim.reverse().then((_) {
      if (mounted) {
        setState(() => _selected = office);
        _anim.forward();
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final screenWidth = MediaQuery.of(context).size.width;
    final isMobile = screenWidth < 700;

    return Container(
      padding: EdgeInsets.symmetric(
        vertical: 36,
        horizontal: screenWidth < 600 ? 20 : 48,
      ),
      decoration: BoxDecoration(
        color: const Color(0xFF0D1E2B),
        border: Border(
          top: BorderSide(
              color: Colors.white.withValues(alpha: 0.06), width: 1),
          bottom: BorderSide(
              color: Colors.white.withValues(alpha: 0.06), width: 1),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // ── Section header ────────────────────────────────────────────
          Row(
            children: [
              Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(
                  color: const Color(0xFFF79150).withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: const Icon(Icons.language_rounded,
                    color: Color(0xFFF79150), size: 18),
              ),
              const SizedBox(width: 12),
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Our African Offices',
                    style: GoogleFonts.plusJakartaSans(
                      color: Colors.white,
                      fontWeight: FontWeight.w800,
                      fontSize: screenWidth < 600 ? 16 : 20,
                      letterSpacing: 0.2,
                    ),
                  ),
                  Text(
                    'Tap a country to see contact details',
                    style: TextStyle(
                      color: Colors.white.withValues(alpha: 0.45),
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ],
          ),

          const SizedBox(height: 24),

          // ── Map + info ────────────────────────────────────────────────
          isMobile ? _buildMobileLayout() : _buildDesktopLayout(),

          const SizedBox(height: 20),

          // ── Country chips (quick-select) ──────────────────────────────
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: _kOffices.map((o) {
              final sel = o == _selected;
              return GestureDetector(
                onTap: () => _pick(o),
                child: AnimatedContainer(
                  duration: const Duration(milliseconds: 180),
                  padding: const EdgeInsets.symmetric(
                      horizontal: 12, vertical: 6),
                  decoration: BoxDecoration(
                    color: sel
                        ? const Color(0xFFF79150).withValues(alpha: 0.18)
                        : Colors.white.withValues(alpha: 0.05),
                    borderRadius: BorderRadius.circular(20),
                    border: Border.all(
                      color: sel
                          ? const Color(0xFFF79150)
                          : Colors.white.withValues(alpha: 0.10),
                    ),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Text(o.flag,
                          style: const TextStyle(fontSize: 14)),
                      const SizedBox(width: 6),
                      Text(
                        o.country,
                        style: TextStyle(
                          color: sel
                              ? const Color(0xFFF79150)
                              : Colors.white.withValues(alpha: 0.6),
                          fontSize: 12,
                          fontWeight: sel
                              ? FontWeight.w700
                              : FontWeight.w400,
                        ),
                      ),
                    ],
                  ),
                ),
              );
            }).toList(),
          ),
        ],
      ),
    );
  }

  // ── Layouts ───────────────────────────────────────────────────────────────

  Widget _buildDesktopLayout() {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // Map — 58 %
        Expanded(
          flex: 58,
          child: SizedBox(height: 340, child: _buildMap()),
        ),
        const SizedBox(width: 32),
        // Contact card — 42 %
        Expanded(
          flex: 42,
          child: _buildContactCard(),
        ),
      ],
    );
  }

  Widget _buildMobileLayout() {
    return Column(
      children: [
        SizedBox(
          height: 240,
          width: double.infinity,
          child: _buildMap(),
        ),
        const SizedBox(height: 20),
        _buildContactCard(),
      ],
    );
  }

  // ── Interactive map ───────────────────────────────────────────────────────

  // Image native aspect ratio: 1024 / 1536 = 0.6667
  static const double _kImgAspect = 1024.0 / 1536.0;

  Widget _buildMap() {
    return LayoutBuilder(
      builder: (context, constraints) {
        final containerW = constraints.maxWidth;
        final containerH = constraints.maxHeight;
        const r = 13.0; // dot radius

        // Compute actual rendered image bounds under BoxFit.contain
        final double renderedW, renderedH;
        if (containerW / containerH > _kImgAspect) {
          renderedH = containerH;
          renderedW = containerH * _kImgAspect;
        } else {
          renderedW = containerW;
          renderedH = containerW / _kImgAspect;
        }
        final offsetX = (containerW - renderedW) / 2;
        final offsetY = (containerH - renderedH) / 2;

        return Stack(
          clipBehavior: Clip.none,
          children: [
            // Map image
            Positioned.fill(
              child: ClipRRect(
                borderRadius: BorderRadius.circular(16),
                child: Image.asset(
                  'assets/images/social/africa_contacts_map.png',
                  fit: BoxFit.contain,
                  alignment: Alignment.center,
                  errorBuilder: (_, __, ___) => Container(
                    decoration: BoxDecoration(
                      color: const Color(0xFF1A3347),
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: const Center(
                      child: Icon(Icons.map_outlined,
                          color: Color(0x44FFFFFF), size: 60),
                    ),
                  ),
                ),
              ),
            ),

            // Country dots — placed at geographic capital-city positions
            for (final o in _kOffices)
              Positioned(
                left: offsetX + (o.nx * renderedW) - r,
                top: offsetY + (o.ny * renderedH) - r,
                child: Tooltip(
                  message: '${o.flag} ${o.country}',
                  preferBelow: false,
                  child: GestureDetector(
                    onTap: () => _pick(o),
                    child: MouseRegion(
                      cursor: SystemMouseCursors.click,
                      child: _buildDot(o, r),
                    ),
                  ),
                ),
              ),
          ],
        );
      },
    );
  }

  Widget _buildDot(_Office o, double r) {
    final sel = o == _selected;
    return AnimatedContainer(
      duration: const Duration(milliseconds: 200),
      width: r * 2,
      height: r * 2,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: sel
            ? const Color(0xFFF79150)
            : const Color(0xFFF79150).withValues(alpha: 0.5),
        border: Border.all(
          color: Colors.white,
          width: sel ? 2.5 : 1.5,
        ),
        boxShadow: sel
            ? [
                BoxShadow(
                  color: const Color(0xFFF79150).withValues(alpha: 0.7),
                  blurRadius: 14,
                  spreadRadius: 2,
                )
              ]
            : [],
      ),
      child: Center(
        child: Text(o.flag, style: TextStyle(fontSize: sel ? 9 : 8)),
      ),
    );
  }

  // ── Contact card ──────────────────────────────────────────────────────────

  Widget _buildContactCard() {
    return FadeTransition(
      opacity: _fade,
      child: Container(
        padding: const EdgeInsets.all(22),
        decoration: BoxDecoration(
          color: Colors.white.withValues(alpha: 0.05),
          borderRadius: BorderRadius.circular(16),
          border: Border.all(
            color: const Color(0xFFF79150).withValues(alpha: 0.35),
          ),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            // Flag + country
            Row(
              children: [
                Text(_selected.flag,
                    style: const TextStyle(fontSize: 32)),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        _selected.country,
                        style: GoogleFonts.plusJakartaSans(
                          color: Colors.white,
                          fontWeight: FontWeight.w800,
                          fontSize: 20,
                        ),
                      ),
                      Text(
                        _selected.city,
                        style: TextStyle(
                          color: Colors.white.withValues(alpha: 0.5),
                          fontSize: 13,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),

            const SizedBox(height: 18),
            Divider(color: Colors.white.withValues(alpha: 0.1)),
            const SizedBox(height: 14),

            if (_selected.email != null)
              _InfoRow(
                icon: Icons.email_outlined,
                text: _selected.email!,
                color: const Color(0xFFF79150),
              ),
            if (_selected.phone != null) ...[
              const SizedBox(height: 10),
              _InfoRow(
                icon: Icons.phone_outlined,
                text: _selected.phone!,
                color: Colors.white.withValues(alpha: 0.7),
              ),
            ],

            const SizedBox(height: 16),
            Container(
              padding:
                  const EdgeInsets.symmetric(horizontal: 12, vertical: 5),
              decoration: BoxDecoration(
                color: const Color(0xFFF79150).withValues(alpha: 0.15),
                borderRadius: BorderRadius.circular(20),
              ),
              child: const Text(
                'Active Office',
                style: TextStyle(
                  color: Color(0xFFF79150),
                  fontSize: 11,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _InfoRow extends StatelessWidget {
  final IconData icon;
  final String text;
  final Color color;
  const _InfoRow(
      {required this.icon, required this.text, required this.color});

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Icon(icon, size: 15, color: color),
        const SizedBox(width: 10),
        Expanded(
          child: Text(text,
              style: TextStyle(color: color, fontSize: 13)),
        ),
      ],
    );
  }
}
