# apps/aicerts_courses/admin.py
from django.contrib import admin
from django.utils.html import format_html, mark_safe
import json
from .models import AiCertsCourse  # ONLY THIS


# =========================
# AiCertsCourse Admin
# =========================
@admin.register(AiCertsCourse)
class AiCertsCourseAdmin(admin.ModelAdmin):
    """
    Strictly READ-ONLY admin for AICERTS courses.
    No editing allowed. Fields are displayed for reference only.
    """
    list_display = (
        'title_truncated',
        'external_id',
        'provider',
        'categories_display',
        'is_offered',
        'price_display',
        'package_display',
        'certificate_badge_preview',
        'last_synced',
    )

    list_filter = (
        'provider',
        'is_offered',
        'is_in_package',
        'is_self_paced',
    )

    search_fields = (
        'title',
        'shortname',
        'summary',
        'description',
        'category_name',
        'external_id',
        'package_name',
    )

    readonly_fields = (
        'title', 'shortname', 'description', 'summary', 'category_name',
        'provider', 'external_id', 'certificate_badge_url', 'feature_image_url',
        'lms_course_id', 'last_synced', 'created_at', 'updated_at', 'raw_data_preview',
        'price_individual', 'price_package', 'is_in_package', 'package_name', 'is_self_paced',
        'is_offered'
    )

    fieldsets = (
        ('Course Information (Synced from AICERTs API v1.1)', {
            'fields': (
                'provider', 'external_id', 'title', 'shortname', 'description',
                'summary', 'category_name', 'certificate_badge_url', 'feature_image_url',
                'lms_course_id', 'raw_data_preview'
            ),
            'description': 'Read-only data from AICERTs API.',
            'classes': ('collapse',),
        }),
        ('System Metadata', {
            'fields': ('is_offered', 'is_self_paced', 'price_individual', 'is_in_package',
                       'package_name', 'price_package', 'last_synced', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    ordering = ('-last_synced',)
    date_hierarchy = 'last_synced'
    list_per_page = 50

    # -----------------------------
    # Display Helpers
    # -----------------------------
    def title_truncated(self, obj):
        return obj.title[:70] + '...' if obj.title and len(obj.title) > 70 else obj.title
    title_truncated.short_description = "Course Title"
    title_truncated.admin_order_field = 'title'

    def categories_display(self, obj):
        if obj.category_name:
            cats = [cat.strip() for cat in obj.category_name.split(',')]
            return ', '.join(cats[:3]) + ('...' if len(cats) > 3 else '')
        return "-"
    categories_display.short_description = "Categories"

    def price_display(self, obj):
        if obj.price_individual:
            return format_html('<span style="color:blue;font-weight:bold;">${:,.2f}</span>', obj.price_individual)
        return "-"
    price_display.short_description = "Individual Price"

    def package_display(self, obj):
        if obj.is_in_package:
            return format_html('<span style="color:purple;">{} (${:,.2f})</span>',
                               obj.package_name or "Package",
                               obj.price_package or 0)
        return "-"
    package_display.short_description = "Package"

    def certificate_badge_preview(self, obj):
        if obj.certificate_badge_url:
            return format_html('<img src="{}" style="max-height:40px;" alt="Badge" />', obj.certificate_badge_url)
        return "-"
    certificate_badge_preview.short_description = "Badge"

    def raw_data_preview(self, obj):
        if not obj.raw_data:
            return "-"
        try:
            pretty = json.dumps(obj.raw_data, indent=2, ensure_ascii=False)
            return mark_safe(
                f'<pre style="font-size:0.9em; background:#f8f9fa; padding:12px; border-radius:6px; '
                f'max-height:350px; overflow:auto; white-space:pre-wrap; font-family:monospace;">{pretty}</pre>'
            )
        except Exception:
            return "Invalid data preview"
    raw_data_preview.short_description = "API Raw Data (JSON)"
