# apps/learnerships/admin.py
from django.contrib import admin
from django import forms

from .models import (
    LearnershipProgramme,
    LearnershipPhase,
    LearnershipEnrollment,
    LearnershipSchedule,
    CourseProvider,
    Course,
    PhaseCourse,
)

# =====================================================
# COURSE PROVIDERS & COURSES (AiCerts + others)
# =====================================================

@admin.register(CourseProvider)
class CourseProviderAdmin(admin.ModelAdmin):
    list_display = ("name", "active")
    list_filter = ("active",)
    search_fields = ("name",)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "provider", "category_name", "active", "last_synced")
    list_filter = ("provider", "active")
    search_fields = ("title", "shortname", "summary", "category_name")
    ordering = ("provider", "title")


# =====================================================
# PHASE ↔ COURSE LINK (BESPOKE PATHWAYS)
# =====================================================

class PhaseCourseInline(admin.TabularInline):
    model = PhaseCourse
    extra = 1
    fields = ("course", "order")
    ordering = ("order",)

    def formfield_for_foreignkey(self, db_field, request=None, **kwargs):
        if db_field.name == "course":
            kwargs["queryset"] = Course.objects.filter(active=True).select_related("provider")
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


# =====================================================
# LEARNERSHIP PHASE
# =====================================================

@admin.register(LearnershipPhase)
class LearnershipPhaseAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "programme",
        "order",
        "start_date",
        "end_date",
        "duration_weeks",
    )
    list_filter = ("programme",)
    search_fields = ("name", "programme__title")
    ordering = ("programme", "order")
    inlines = [PhaseCourseInline]


# =====================================================
# LEARNERSHIP PROGRAMME
# =====================================================

class LearnershipPhaseInline(admin.TabularInline):
    model = LearnershipPhase
    extra = 1
    fields = (
        "name",
        "order",
        "start_date",
        "end_date",
        "duration_weeks",
        "description",
    )
    show_change_link = True


@admin.register(LearnershipProgramme)
class LearnershipProgrammeAdmin(admin.ModelAdmin):
    list_display = ("title", "duration_weeks", "active", "created_at")
    list_filter = ("active",)
    search_fields = ("title", "focus", "prerequisites")
    ordering = ("title",)
    inlines = [LearnershipPhaseInline]


# =====================================================
# LEARNERSHIP SCHEDULE
# =====================================================

class LearnershipScheduleInline(admin.TabularInline):
    model = LearnershipSchedule
    extra = 1
    fields = (
        "phase",
        "start_date",
        "end_date",
        "country",
        "location",
        "venue",
        "max_participants",
        "current_participants",
        "notes",
    )
    show_change_link = True

    def formfield_for_foreignkey(self, db_field, request=None, **kwargs):
        if db_field.name == "phase" and hasattr(request, "_programme_id"):
            kwargs["queryset"] = LearnershipPhase.objects.filter(
                programme_id=request._programme_id
            )
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


# =====================================================
# LEARNERSHIP ENROLLMENT
# =====================================================

class LearnershipEnrollmentAdminForm(forms.ModelForm):
    class Meta:
        model = LearnershipEnrollment
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.request_programme_id = self.instance.programme_id


@admin.register(LearnershipEnrollment)
class LearnershipEnrollmentAdmin(admin.ModelAdmin):
    form = LearnershipEnrollmentAdminForm
    list_display = (
        "user",
        "programme",
        "active",
        "enrolled_at",
        "display_schedules",
    )
    list_filter = ("active", "programme")
    search_fields = (
        "user__username",
        "user__email",
        "programme__title",
    )
    ordering = ("programme", "enrolled_at")
    inlines = [LearnershipScheduleInline]

    def get_form(self, request, obj=None, **kwargs):
        if obj:
            request._programme_id = obj.programme_id
        return super().get_form(request, obj, **kwargs)

    def display_schedules(self, obj):
        schedules = obj.schedules.select_related("phase").all()
        if not schedules.exists():
            return "-"
        return " | ".join(
            f"{s.phase.name}: {s.start_date} → {s.end_date} ({s.location}, {s.country})"
            for s in schedules
        )

    display_schedules.short_description = "Schedules"


# =====================================================
# LEARNERSHIP SCHEDULE (STANDALONE)
# =====================================================

@admin.register(LearnershipSchedule)
class LearnershipScheduleAdmin(admin.ModelAdmin):
    list_display = (
        "enrollment",
        "phase",
        "start_date",
        "end_date",
        "country",
        "location",
        "venue",
        "current_participants",
        "max_participants",
    )
    list_filter = ("country", "phase", "venue")
    search_fields = (
        "enrollment__user__username",
        "enrollment__user__email",
        "enrollment__programme__title",
        "phase__name",
        "venue",
        "location",
    )
    ordering = ("start_date",)
