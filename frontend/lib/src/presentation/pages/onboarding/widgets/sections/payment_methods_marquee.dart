import 'dart:async';
import 'package:flutter/material.dart';

/// Payment Methods Marquee — uses local asset images
/// Local assets avoid CORS issues and external dependency failures
class PaymentMethodsMarquee extends StatefulWidget {
  const PaymentMethodsMarquee({super.key});

  @override
  State<PaymentMethodsMarquee> createState() => _PaymentMethodsMarqueeState();
}

class _PaymentMethodsMarqueeState extends State<PaymentMethodsMarquee> {
  final ScrollController _scrollController = ScrollController();
  Timer? _timer;
  bool _isDisposed = false;

  // Local asset paths for payment logos (no external dependencies)
  static const _logoAssets = [
    'assets/images/payments/stripe.png',
    'assets/images/payments/paypal.png',
    'assets/images/payments/paystack.png',
    'assets/images/payments/visa_mastercard.png',
    'assets/images/payments/mpesa.png',
    'assets/images/payments/mtn.png',
    'assets/images/payments/vodacom.png',
    'assets/images/payments/payfast.png',
    'assets/images/payments/pesapal.png',
    'assets/images/payments/remita.png',
    'assets/images/payments/fawry.png',
    'assets/images/payments/flutterwave.png',
    'assets/images/payments/chipper.png',
    'assets/images/payments/airtel.png',
    'assets/images/payments/orange.png',
    'assets/images/payments/interswitch.png',
    'assets/images/payments/paymob.png',
    'assets/images/payments/snapscan.png',
  ];

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!_isDisposed && mounted) _startAutoScroll();
    });
  }

  @override
  void dispose() {
    _isDisposed = true;
    _timer?.cancel();
    _scrollController.dispose();
    super.dispose();
  }

  void _startAutoScroll() {
    if (_isDisposed || !mounted) return;
    _timer?.cancel();
    _timer = Timer(const Duration(milliseconds: 500), () {
      if (!_isDisposed && mounted && _scrollController.hasClients) {
        _animate();
      }
    });
  }

  void _animate() {
    if (_isDisposed || !mounted || !_scrollController.hasClients) return;
    final max = _scrollController.position.maxScrollExtent;
    if (max <= 0) return;
    final cur = _scrollController.offset;
    _scrollController
        .animateTo(
          max,
          duration: Duration(milliseconds: ((max - cur) * 38).toInt()),
          curve: Curves.linear,
        )
        .then((_) {
          if (!_isDisposed && mounted && _scrollController.hasClients) {
            _scrollController.jumpTo(0);
            _animate();
          }
        });
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    // Triple the assets for seamless infinite scroll effect
    final allAssets = [..._logoAssets, ..._logoAssets, ..._logoAssets];

    return Container(
      width: double.infinity,
      color: colors.surface,
      padding: const EdgeInsets.symmetric(vertical: 20),
      child: Column(
        children: [
          // SmatPay branding header
          Container(
            padding: const EdgeInsets.symmetric(vertical: 8, horizontal: 16),
            margin: const EdgeInsets.only(bottom: 12),
            decoration: BoxDecoration(
              color: const Color(0xFF172E3D),
              borderRadius: BorderRadius.circular(20),
              border: Border.all(color: colors.primary.withAlpha(40), width: 1),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(
                  Icons.lock_outline_rounded,
                  color: colors.primary,
                  size: 14,
                ),
                const SizedBox(width: 6),
                Text(
                  'Secure Payments',
                  style: theme.textTheme.labelSmall?.copyWith(
                    color: colors.primary,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 0.5,
                  ),
                ),
                const SizedBox(width: 4),
                Text(
                  '|',
                  style: theme.textTheme.labelSmall?.copyWith(
                    color: colors.onSurface.withAlpha(80),
                  ),
                ),
                const SizedBox(width: 4),
                Text(
                  'Powered by SmatPay AFRICA',
                  style: theme.textTheme.labelSmall?.copyWith(
                    color: const Color(0xFFF79150),
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
          ),
          SizedBox(
            height: 52,
            child: ListView.builder(
              controller: _scrollController,
              scrollDirection: Axis.horizontal,
              physics: const NeverScrollableScrollPhysics(),
              itemCount: allAssets.length,
              itemBuilder: (context, index) {
                return _PaymentLogoItem(
                  asset: allAssets[index],
                  colors: colors,
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}

class _PaymentLogoItem extends StatelessWidget {
  final String asset;
  final ColorScheme colors;

  const _PaymentLogoItem({required this.asset, required this.colors});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 20),
      child: Container(
        height: 44,
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(10),
          border: Border.all(color: colors.outline.withValues(alpha: 0.12)),
          boxShadow: [
            BoxShadow(
              color: colors.shadow.withValues(alpha: 0.06),
              blurRadius: 6,
              offset: const Offset(0, 2),
            ),
          ],
        ),
        child: Image.asset(
          asset,
          fit: BoxFit.contain,
          errorBuilder: (_, __, ___) {
            // Return empty container if asset not found
            return const SizedBox.shrink();
          },
        ),
      ),
    );
  }
}
