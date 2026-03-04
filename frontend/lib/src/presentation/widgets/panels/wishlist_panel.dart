// lib/src/presentation/widgets/panels/wishlist_panel.dart

import 'package:flutter/material.dart';
import '../../../core/services/wishlist_service.dart';
import '../../../core/services/cart_service.dart';
import '../../../core/theme/app_theme.dart';
import '../../../data/models/course.dart';
import '../../../data/models/learnership.dart';

/// Wishlist Panel - Displays items added to wishlist
/// Accessible from Student Portal header
class WishlistPanel extends StatefulWidget {
  const WishlistPanel({super.key});

  @override
  State<WishlistPanel> createState() => _WishlistPanelState();
}

class _WishlistPanelState extends State<WishlistPanel> {
  @override
  void initState() {
    super.initState();
    WishlistService().init();
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    final wishlist = WishlistService();

    final courses = wishlist.courses;
    final totalItems = wishlist.itemCount;

    return Container(
      decoration: BoxDecoration(
        color: colors.surface,
        borderRadius:
            const BorderRadius.vertical(top: Radius.circular(24)),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          // Handle
          Center(
            child: Container(
              width: 40,
              height: 4,
              margin: const EdgeInsets.symmetric(vertical: 12),
              decoration: BoxDecoration(
                color: colors.onSurface.withValues(alpha: 0.2),
                borderRadius: BorderRadius.circular(2),
              ),
            ),
          ),

          // Header
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 8),
            child: Row(
              children: [
                Icon(Icons.favorite_outline, color: colors.primary),
                const SizedBox(width: 12),
                Text(
                  'Wishlist ($totalItems)',
                  style: theme.textTheme.titleLarge
                      ?.copyWith(fontWeight: FontWeight.bold),
                ),
              ],
            ),
          ),

          const Divider(height: 1),

          if (totalItems == 0)
            Padding(
              padding: const EdgeInsets.all(32),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.favorite_border,
                      size: 64,
                      color: colors.onSurface.withValues(alpha: 0.3)),
                  const SizedBox(height: 16),
                  Text(
                    'Your wishlist is empty',
                    style: theme.textTheme.titleMedium?.copyWith(
                      color: colors.onSurface.withValues(alpha: 0.6),
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Save courses you like to your wishlist',
                    style: theme.textTheme.bodyMedium?.copyWith(
                      color: colors.onSurface.withValues(alpha: 0.4),
                    ),
                    textAlign: TextAlign.center,
                  ),
                ],
              ),
            )
          else
            Flexible(
              child: ListView.builder(
                shrinkWrap: true,
                itemCount: courses.length,
                itemBuilder: (context, index) {
                  final course = courses[index];
                  return _WishlistCourseItem(
                    course: course,
                    onRemove: () async {
                      await WishlistService().removeCourse(course.id);
                      setState(() {});
                    },
                    onAddToCart: () async {
                      await CartService().addCourse(course);
                      setState(() {});
                      if (context.mounted) {
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            content: Text('${course.displayTitle} added to cart'),
                            duration: const Duration(seconds: 2),
                          ),
                        );
                      }
                    },
                  );
                },
              ),
            ),

          const SizedBox(height: 16),
        ],
      ),
    );
  }
}

class _WishlistCourseItem extends StatelessWidget {
  final Course course;
  final VoidCallback onRemove;
  final VoidCallback onAddToCart;

  const _WishlistCourseItem({
    required this.course,
    required this.onRemove,
    required this.onAddToCart,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return ListTile(
      leading: course.featureImageUrl != null
          ? ClipRRect(
              borderRadius: BorderRadius.circular(4),
              child: Image.network(
                course.featureImageUrl!,
                width: 48,
                height: 48,
                fit: BoxFit.cover,
              ),
            )
          : Container(
              width: 48,
              height: 48,
              decoration: BoxDecoration(
                color: colors.primaryContainer,
                borderRadius: BorderRadius.circular(4),
              ),
              child: Icon(Icons.school, color: colors.primary),
            ),
      title: Text(
        course.displayTitle,
        maxLines: 1,
        overflow: TextOverflow.ellipsis,
        style: theme.textTheme.bodyMedium
            ?.copyWith(fontWeight: FontWeight.w600),
      ),
      subtitle: Text(
        course.price != null
            ? '\$${course.price!.toStringAsFixed(2)}'
            : 'Free',
        style: theme.textTheme.bodySmall?.copyWith(
          color: AppTheme.successGreen,
          fontWeight: FontWeight.bold,
        ),
      ),
      trailing: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          IconButton(
            icon: const Icon(Icons.add_shopping_cart_outlined),
            tooltip: 'Add to cart',
            onPressed: onAddToCart,
          ),
          IconButton(
            icon: const Icon(Icons.delete_outline),
            tooltip: 'Remove',
            color: colors.error,
            onPressed: onRemove,
          ),
        ],
      ),
    );
  }
}
