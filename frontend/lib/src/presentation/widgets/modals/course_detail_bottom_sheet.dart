// lib/src/presentation/widgets/modals/course_detail_bottom_sheet.dart

import 'package:flutter/material.dart';

/// Course Detail Bottom Sheet — shows detailed course information.
class CourseDetailBottomSheet extends StatelessWidget {
  final String title;
  final double price;
  final String? description;
  final String? instructor;

  const CourseDetailBottomSheet({
    super.key,
    required this.title,
    required this.price,
    this.description,
    this.instructor,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final textTheme = theme.textTheme;
    final colors = theme.colorScheme;

    return DraggableScrollableSheet(
      expand: false,
      initialChildSize: 0.6,
      maxChildSize: 0.9,
      builder: (context, scrollController) {
        return Container(
          decoration: BoxDecoration(
            color: colors.surface,
            borderRadius:
                const BorderRadius.vertical(top: Radius.circular(20)),
          ),
          child: SingleChildScrollView(
            controller: scrollController,
            padding: const EdgeInsets.all(24),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Handle
                Center(
                  child: Container(
                    width: 40,
                    height: 4,
                    margin: const EdgeInsets.only(bottom: 20),
                    decoration: BoxDecoration(
                      color: colors.onSurface.withValues(alpha: 0.2),
                      borderRadius: BorderRadius.circular(2),
                    ),
                  ),
                ),

                // Title
                Text(
                  title,
                  style: textTheme.headlineSmall
                      ?.copyWith(fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 8),

                // Price
                Text(
                  '\$${price.toStringAsFixed(2)}',
                  style: textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: colors.primary,
                  ),
                ),
                const SizedBox(height: 24),

                // Instructor
                if (instructor != null) ...[
                  Row(
                    children: [
                      const Icon(Icons.person, size: 18),
                      const SizedBox(width: 8),
                      Text('Instructor: $instructor',
                          style: textTheme.bodyMedium),
                    ],
                  ),
                  const SizedBox(height: 12),
                ],

                // Description
                if (description != null) ...[
                  Text(
                    'About this course',
                    style: textTheme.titleMedium
                        ?.copyWith(fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 8),
                  Text(description!, style: textTheme.bodyMedium),
                ],

                const SizedBox(height: 32),

                // Enroll button
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton(
                    onPressed: () => Navigator.pop(context),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: colors.primary,
                      foregroundColor: colors.onPrimary,
                      padding: const EdgeInsets.symmetric(vertical: 16),
                    ),
                    child: const Text('Enroll Now'),
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}
