from django.contrib import admin
from django.utils.html import format_html
from django import forms
from .models import Industry, AiCertsCourse, Offering
from apps.aicerts_courses.models import AiCertsCourse as RawCourse


# =====================================================
# Offering ↔ Courses Inline (KEEP THIS - for multiple selection)
# =====================================================
class CourseInline(admin.TabularInline):
    model = Offering.courses.through
    extra = 1
    verbose_name = "Course in Offering"
    verbose_name_plural = "Courses in Offering"


# =====================================================
# Custom Form for Location JavaScript
# =====================================================
class AiCertsCourseAdminForm(forms.ModelForm):
    class Meta:
        model = AiCertsCourse
        fields = '__all__'
        widgets = {
            'venue': forms.TextInput(attrs={
                'placeholder': 'e.g., Sandton Convention Centre, Online Platform'
            }),
            'country': forms.Select(attrs={'id': 'id_country', 'class': 'country-select'}),
            'city': forms.Select(attrs={'id': 'id_city', 'class': 'city-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Order raw courses by title
        self.fields['raw_course'].queryset = RawCourse.objects.all().order_by('title')

    class Media:
        js = (
            "https://ajax.googleapis.com/ajax/libs/jquery/3.6.0/jquery.min.js",
            "admin/js/simple_locations.js",
        )


# =====================================================
# Industry Admin (UNCHANGED)
# =====================================================
@admin.register(Industry)
class IndustryAdmin(admin.ModelAdmin):
    list_display = ["name", "description_preview", "course_count"]
    search_fields = ["name", "description"]
    list_per_page = 25

    def description_preview(self, obj):
        if not obj.description:
            return "—"
        return obj.description[:100] + ("…" if len(obj.description) > 100 else "")
    description_preview.short_description = "Description"

    def course_count(self, obj):
        return obj.courses.count()
    course_count.short_description = "Courses"


# =====================================================
# AiCertsCourse Admin - UPDATED FIELDSETS
# =====================================================
@admin.register(AiCertsCourse)
class AiCertsCourseAdmin(admin.ModelAdmin):
    form = AiCertsCourseAdminForm
    
    list_display = [
        "raw_title",
        "industry",
        "raw_course_link",
        "is_offered",
        "active",
        "is_offered_badge",
        "duration_display",
        "offering_period_display",
        "our_price_display",
        "location_display",
        "raw_badge_preview",
    ]
    list_filter = [
        "is_offered",
        "active",
        "industry",
        "country",
        "raw_course__provider",
    ]
    search_fields = [
        "course_id",
        "city",
        "raw_course__title",
        "raw_course__summary",
    ]
    list_editable = ["is_offered", "active"]
    raw_id_fields = ["raw_course"]
    list_per_page = 25

    readonly_fields = [
        # RAW fields
        "raw_title",
        "raw_description",
        "raw_categories",
        "raw_certificate_badge_url",
        "raw_feature_image_url",
        "raw_lms_id",
        "created_at",
        "updated_at",
    ]

    # ==================== UPDATED FIELDSETS ====================
    fieldsets = (
        (
            "RAW AICERTS Course (Read-only)",
            {
                "fields": (
                    "raw_course",
                    "raw_title",
                    "raw_description",
                    "raw_categories",
                    "raw_certificate_badge_url",
                    "raw_feature_image_url",
                    "raw_lms_id",
                    "course_id",
                ),
                "description": (
                    "This data comes directly from the synced AICERTS API "
                    "and cannot be edited here."
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "Hosi Academy Business Controls",
            {
                "fields": (
                    "industry",
                    "is_offered",
                    "active",
                    "our_price_usd",
                ),
                "description": "Control which courses are offered and set pricing.",
            },
        ),
        (
            "Location & Dates",  # CHANGED FROM "Location" and "Hosi Academy Controls"
            {
                "fields": (
                    ("country", "city", "venue"),  # Location fields
                    ("duration_days", "offering_start", "offering_end"),  # Date fields
                ),
                "description": "Set location details and course scheduling.",
            },
        ),
        (
            "Metadata",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    # -----------------------
    # RAW Preview Fields (UNCHANGED)
    # -----------------------
    def raw_title(self, obj):
        return obj.raw_course.title if obj.raw_course else "—"
    raw_title.short_description = "Title (RAW)"

    def raw_description(self, obj):
        return obj.raw_course.description if obj.raw_course else "—"
    raw_description.short_description = "Description (RAW)"

    def raw_categories(self, obj):
        return obj.raw_course.category_name if obj.raw_course else "—"
    raw_categories.short_description = "Categories (RAW)"

    def raw_certificate_badge_url(self, obj):
        return obj.raw_course.certificate_badge_url if obj.raw_course else "—"
    raw_certificate_badge_url.short_description = "Badge URL (RAW)"

    def raw_feature_image_url(self, obj):
        return obj.raw_course.feature_image_url if obj.raw_course else "—"
    raw_feature_image_url.short_description = "Feature Image URL (RAW)"

    def raw_lms_id(self, obj):
        return obj.raw_course.lms_course_id if obj.raw_course else "—"
    raw_lms_id.short_description = "LMS ID (RAW)"

    # -----------------------
    # List Display Helpers - FIXED for None values
    # -----------------------
    def raw_course_link(self, obj):
        if not obj.raw_course:
            return "—"
        return format_html(
            '<a href="/admin/aicerts_courses/aicertscourse/{}/change/" '
            'title="View raw course" style="color:#447e9b;">📚</a>',
            obj.raw_course.id,
        )
    raw_course_link.short_description = "RAW"

    def is_offered_badge(self, obj):
        if obj.is_offered:
            return format_html(
                '<span style="background:#28a745;color:white;padding:4px 10px;'
                'border-radius:12px;font-weight:bold;">✓ Offered</span>'
            )
        return format_html(
            '<span style="background:#dc3545;color:white;padding:4px 10px;'
            'border-radius:12px;font-weight:bold;">✗ Hidden</span>'
        )
    is_offered_badge.short_description = "Status"

    def duration_display(self, obj):
        return obj.duration_display or "—"
    duration_display.short_description = "Duration"

    def offering_period_display(self, obj):
        return obj.offering_period_display or "—"
    offering_period_display.short_description = "Offering Period"

    def our_price_display(self, obj):
        return obj.our_price_display or "—"
    our_price_display.short_description = "Our Price"

    def location_display(self, obj):
        return obj.location_display or "—"
    location_display.short_description = "Location"

    def raw_badge_preview(self, obj):
        if obj.raw_course and obj.raw_course.certificate_badge_url:
            return format_html(
                '<img src="{}" style="max-height:60px; border-radius:4px;" />',
                obj.raw_course.certificate_badge_url,
            )
        return "—"
    raw_badge_preview.short_description = "Badge"

    # -----------------------
    # Bulk Actions
    # -----------------------
    actions = ["mark_as_offered", "mark_as_not_offered", "mark_as_active", "mark_as_inactive"]

    def mark_as_offered(self, request, queryset):
        updated = queryset.update(is_offered=True)
        self.message_user(request, f"{updated} courses marked as Offered.")

    def mark_as_not_offered(self, request, queryset):
        updated = queryset.update(is_offered=False)
        self.message_user(request, f"{updated} courses marked as Hidden.")
    
    def mark_as_active(self, request, queryset):
        updated = queryset.update(active=True)
        self.message_user(request, f"{updated} courses marked as Active.")

    def mark_as_inactive(self, request, queryset):
        updated = queryset.update(active=False)
        self.message_user(request, f"{updated} courses marked as Inactive.")
    
    # -----------------------
    # Improve raw course selection
    # -----------------------
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "raw_course":
            kwargs["queryset"] = RawCourse.objects.all().order_by('title')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


# =====================================================
# Offering Admin (UNCHANGED - keeps CourseInline for multi-select)
# =====================================================
@admin.register(Offering)
class OfferingAdmin(admin.ModelAdmin):
    list_display = ["name", "industry", "price_usd", "course_count", "updated_at"]
    search_fields = ["name", "description", "industry__name"]
    list_filter = ["industry"]
    inlines = [CourseInline]  # This handles multiple course selection
    list_per_page = 25

    def course_count(self, obj):
        return obj.courses.count()
    course_count.short_description = "Courses"