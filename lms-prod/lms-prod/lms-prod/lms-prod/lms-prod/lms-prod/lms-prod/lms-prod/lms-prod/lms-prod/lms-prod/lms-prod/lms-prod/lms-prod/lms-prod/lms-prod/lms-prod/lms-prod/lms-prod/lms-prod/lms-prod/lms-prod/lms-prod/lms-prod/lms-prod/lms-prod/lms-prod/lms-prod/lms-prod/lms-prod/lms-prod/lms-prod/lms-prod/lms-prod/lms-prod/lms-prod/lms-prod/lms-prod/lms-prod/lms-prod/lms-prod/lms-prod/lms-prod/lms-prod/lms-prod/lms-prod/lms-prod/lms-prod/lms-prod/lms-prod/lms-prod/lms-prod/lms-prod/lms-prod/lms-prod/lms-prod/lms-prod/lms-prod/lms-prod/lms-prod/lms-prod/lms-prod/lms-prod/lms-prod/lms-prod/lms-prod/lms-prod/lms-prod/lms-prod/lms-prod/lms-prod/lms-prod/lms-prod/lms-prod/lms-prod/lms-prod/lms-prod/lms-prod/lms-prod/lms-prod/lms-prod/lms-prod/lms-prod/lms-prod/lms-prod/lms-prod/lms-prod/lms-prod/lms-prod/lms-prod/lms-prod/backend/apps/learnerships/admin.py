# apps/learnerships/admin.py
from django.contrib import admin
from django import forms
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django.urls import reverse
from django.utils import timezone
from .models import (
    LearnershipProgramme,
    ProgrammePhase,
    CourseProvider,
    Course,
    AfricanCountry,
    AfricanCity,
    LearnershipEnrollment,
    PrerequisiteEvidence,
    EnrollmentStatusHistory,
)

# Free ExchangeRate-API key (sign up free: https://www.exchangerate-api.com/)
EXCHANGE_RATE_API_KEY = 'YOUR_FREE_API_KEY_HERE'  # Replace with your key

# Comprehensive African country → currency mapping
COUNTRY_TO_CURRENCY = {
    'ZA': 'ZAR', 'BW': 'BWP', 'KE': 'KES', 'NG': 'NGN', 'GH': 'GHS', 'UG': 'UGX',
    'TZ': 'TZS', 'MW': 'MWK', 'ZM': 'ZMW', 'ZW': 'ZWL', 'NA': 'NAD', 'LS': 'LSL',
    'SZ': 'SZL', 'AO': 'AOA', 'MZ': 'MZN', 'ET': 'ETB', 'RW': 'RWF', 'BI': 'BIF',
    'DJ': 'DJF', 'SO': 'SOS', 'SD': 'SDG', 'SS': 'SSP', 'ER': 'ERN', 'MA': 'MAD',
    'TN': 'TND', 'DZ': 'DZD', 'LY': 'LYD', 'EG': 'EGP', 'CM': 'XAF', 'CF': 'XAF',
    'TD': 'XAF', 'CG': 'XAF', 'GA': 'XAF', 'GQ': 'XAF', 'SN': 'XOF', 'CI': 'XOF',
    'BF': 'XOF', 'ML': 'XOF', 'NE': 'XOF', 'BJ': 'XOF', 'TG': 'XOF', 'GW': 'XOF',
}

# Currency symbols for nice display
CURRENCY_SYMBOLS = {
    'ZAR': 'R', 'BWP': 'P', 'KES': 'KSh', 'NGN': '₦', 'GHS': 'GH₵', 'UGX': 'USh',
    'TZS': 'TSh', 'MWK': 'MK', 'ZMW': 'ZK', 'ZWL': '$', 'NAD': '$', 'LSL': 'M',
    'SZL': 'E', 'AOA': 'Kz', 'MZN': 'MT', 'ETB': 'Br', 'RWF': 'FRw', 'BIF': 'FBu',
    'DJF': 'Fdj', 'SOS': 'Sh.So.', 'SDG': 'ج.س.', 'SSP': 'SS£', 'ERN': 'Nfk',
    'MAD': 'د.م.', 'TND': 'د.ت', 'DZD': 'د.ج', 'LYD': 'ل.د', 'EGP': 'ج.م',
    'XAF': 'FCFA', 'XOF': 'CFA',
}

# ─────────────────────────────────────────────────────
# Prerequisites Choices (checkbox multi-select)
# ─────────────────────────────────────────────────────

PREREQUISITE_CHOICES = [
    ('high_school_math', 'High school mathematics (algebra, statistics)'),
    ('cs_fundamentals', 'Computer science fundamentals'),
    ('programming_python', 'Programming basics (Python preferred)'),
    ('problem_solving', 'Problem-solving aptitude'),
    ('analytical_thinking', 'Analytical thinking'),
]

class LearnershipProgrammeForm(forms.ModelForm):
    prerequisites = forms.MultipleChoiceField(
        choices=PREREQUISITE_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Prerequisites"
    )

    class Meta:
        model = LearnershipProgramme
        fields = '__all__'
        widgets = {
            'focus': forms.Textarea(attrs={'rows': 4}),
            'description': forms.Textarea(attrs={'rows': 8}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.prerequisites:
            self.fields['prerequisites'].initial = self.instance.prerequisites

    def clean_prerequisites(self):
        return self.cleaned_data['prerequisites']


# ─────────────────────────────────────────────────────
# Inline Phases – Updated with your exact layout requests
# ─────────────────────────────────────────────────────

class ProgrammePhaseForm(forms.ModelForm):
    class Meta:
        model = ProgrammePhase
        fields = '__all__'
        widgets = {
            'name': forms.Select(  # ← Changed to dropdown using PHASE_LEVEL_CHOICES
                choices=[(key, value.split(':', 1)[1].strip()) for key, value in LearnershipProgramme.PHASE_LEVEL_CHOICES],  # Remove numbering like "Level 1:"
                attrs={
                    'style': 'width: 100%; min-width: 240px; padding: 8px; margin-right: 5px;',  # 5px gap to order
                }
            ),
            'order': forms.NumberInput(attrs={
                'style': 'width: 100px; text-align: center; padding: 8px;',  # Fixed narrow width
            }),
            'description': forms.Textarea(attrs={
                'rows': 12,
                'style': 'width: 200px; min-width: 200px; max-width: 200px; '  # Only ≈5 cm wide
                         'overflow-x: auto; overflow-y: auto; '
                         'resize: vertical; '  # Allow vertical resize only
                         'padding: 16px 12px; '  # Keep good vertical padding
                         'white-space: pre-wrap; word-wrap: break-word;',
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_date')
        end = cleaned_data.get('end_date')
        manual_duration = cleaned_data.get('duration_weeks')

        if start and end:
            if end < start:
                self.add_error('end_date', _("End date cannot be before start date."))
            else:
                days = (end - start).days + 1
                cleaned_data['duration_weeks'] = (days + 6) // 7
        elif manual_duration is None:
            self.add_error('duration_weeks', _("Duration weeks is required if dates are not provided."))

        return cleaned_data


class ProgrammePhaseInline(admin.TabularInline):
    model = ProgrammePhase
    form = ProgrammePhaseForm
    extra = 4
    fields = ('name', 'order', 'start_date', 'end_date', 'duration_weeks', 'description', 'course_provider', 'courses')
    ordering = ('order',)
    verbose_name = _("Phase")
    verbose_name_plural = _("Phases")
    filter_horizontal = ('courses',)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'course_provider':
            kwargs['queryset'] = CourseProvider.objects.filter(active=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    class Media:
        js = ('admin/js/learnerships_admin.js',)
        css = {"all": ("admin/css/custom_admin.css",)}


# ─────────────────────────────────────────────────────
# Learnership Programme Admin
# ─────────────────────────────────────────────────────

@admin.register(LearnershipProgramme)
class LearnershipProgrammeAdmin(admin.ModelAdmin):
    form = LearnershipProgrammeForm
    list_display = (
        'title',
        'role_display',
        'duration_weeks',
        'duration_months',
        'cost_usd',
        'intake_frequency',
        'active',
        'created_at',
    )
    list_filter = ('role', 'active', 'intake_frequency')
    search_fields = ('title', 'focus')
    ordering = ('title',)
    inlines = [ProgrammePhaseInline]
    readonly_fields = ('created_at', 'updated_at', 'title', 'duration_months')
    filter_horizontal = ('countries', 'cities')

    fieldsets = (
        ('Programme Information', {
            'fields': (
                'title',
                'role',
                'focus',
                'prerequisites',
                'duration_weeks',
                'duration_months',
                'intake_frequency',
                'cost_usd',
                'countries',
                'cities',
                'active',
            ),
        }),
        ('Timestamps (Read-only)', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    class Media:
        js = ('admin/js/learnerships_cost_conversion.js',)
        css = {"all": ("admin/css/custom_admin.css",)}

    def role_display(self, obj):
        return obj.get_role_display()
    role_display.short_description = "AI Role"
    role_display.admin_order_field = 'role'

    def duration_months(self, obj):
        return obj.duration_months or '-'
    duration_months.short_description = "Duration (Months)"

    def cost_usd(self, obj):
        return f"${obj.cost_usd:,.2f}"
    cost_usd.short_description = "Cost (USD)"


# ─────────────────────────────────────────────────────
# Supporting Models
# ─────────────────────────────────────────────────────

@admin.register(CourseProvider)
class CourseProviderAdmin(admin.ModelAdmin):
    list_display = ('name', 'website', 'active')
    search_fields = ('name',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'provider', 'category_name', 'active')
    list_filter = ('provider', 'active')
    search_fields = ('title', 'shortname', 'summary')


@admin.register(AfricanCountry)
class AfricanCountryAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')
    ordering = ('name',)


@admin.register(AfricanCity)
class AfricanCityAdmin(admin.ModelAdmin):
    list_display = ('name', 'country')
    list_filter = ('country',)
    search_fields = ('name', 'country__name')
    ordering = ('name',)


# ─────────────────────────────────────────────────────
# Prerequisite Evidence Management
# ─────────────────────────────────────────────────────

class PrerequisiteEvidenceInline(admin.TabularInline):
    """Inline display of prerequisite evidence for an enrollment"""
    model = PrerequisiteEvidence
    extra = 0
    readonly_fields = (
        'prerequisite_key',
        'prerequisite_name',
        'evidence_file_link',
        'evidence_description',
        'status',
        'reviewed_by',
        'reviewed_at',
        'reviewer_notes',
        'submitted_at'
    )
    fields = (
        'prerequisite_name',
        'evidence_file_link',
        'evidence_description',
        'status',
        'reviewed_by',
        'reviewed_at',
        'reviewer_notes'
    )
    can_delete = False

    def evidence_file_link(self, obj):
        if obj.evidence_file:
            return format_html(
                '<a href="{}" target="_blank">📄 View Evidence</a>',
                obj.evidence_file.url
            )
        return "-"
    evidence_file_link.short_description = "Evidence File"

    def has_add_permission(self, request, obj=None):
        return False  # Evidence is added by students, not admins


class EnrollmentStatusHistoryInline(admin.TabularInline):
    """Inline display of status change history"""
    model = EnrollmentStatusHistory
    extra = 0
    readonly_fields = ('from_status', 'to_status', 'changed_by', 'reason', 'changed_at')
    fields = ('from_status', 'to_status', 'changed_by', 'reason', 'changed_at')
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False  # History is auto-generated


@admin.register(LearnershipEnrollment)
class LearnershipEnrollmentAdmin(admin.ModelAdmin):
    list_display = (
        'enrollee_name',
        'enrollment_type_badge',
        'student_email',
        'programme_link',
        'status_badge',
        'evidence_progress',
        'enrollment_date',
        'confirmed_date',
        'location_display',
    )
    list_filter = (
        'enrollment_type',
        'status',
        'programme',
        'selected_country',
        'enrollment_date',
        'confirmed_date',
    )
    search_fields = (
        'user__email',
        'user__first_name',
        'user__last_name',
        'programme__title',
        'company_name',
        'company_contact_person',
        'company_email',
    )
    readonly_fields = (
        'user',
        'programme',
        'enrollment_date',
        'confirmed_date',
        'created_at',
        'updated_at',
        'evidence_summary',
    )
    fieldsets = (
        ('Enrollment Type', {
            'fields': ('enrollment_type',),
        }),
        ('Individual Enrollment', {
            'fields': (
                'user',
                'programme',
            ),
            'description': 'For individual enrollments',
        }),
        ('Company/Corporate Enrollment', {
            'fields': (
                'company_name',
                'company_contact_person',
                'company_email',
                'company_phone',
                'number_of_learners',
            ),
            'description': 'For company enrollments (fill these fields if enrollment_type is "company")',
            'classes': ('collapse',),
        }),
        ('Status & Dates', {
            'fields': (
                'status',
                'enrollment_date',
                'confirmed_date',
            ),
        }),
        ('Location', {
            'fields': (
                'selected_country',
                'selected_city',
            ),
        }),
        ('Evidence Progress', {
            'fields': ('evidence_summary',),
        }),
        ('Admin Review', {
            'fields': (
                'rejection_reason',
                'admin_notes',
            ),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    inlines = [PrerequisiteEvidenceInline, EnrollmentStatusHistoryInline]
    actions = ['mark_as_confirmed', 'mark_as_under_review', 'mark_as_rejected']

    def enrollee_name(self, obj):
        """Show company name for company enrollments, user name for individual"""
        if obj.enrollment_type == 'company' and obj.company_name:
            return f"{obj.company_name} ({obj.number_of_learners or 0} learners)"
        return obj.user.get_full_name() or obj.user.email
    enrollee_name.short_description = "Enrollee"
    enrollee_name.admin_order_field = 'user__last_name'

    def enrollment_type_badge(self, obj):
        """Display enrollment type with a badge"""
        colors = {
            'individual': '#4CAF50',  # Green
            'company': '#2196F3',  # Blue
        }
        color = colors.get(obj.enrollment_type, '#808080')
        icon = '👤' if obj.enrollment_type == 'individual' else '🏢'
        return format_html(
            '{} <span style="background-color: {}; color: white; padding: 2px 6px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            icon,
            color,
            obj.get_enrollment_type_display()
        )
    enrollment_type_badge.short_description = "Type"
    enrollment_type_badge.admin_order_field = 'enrollment_type'

    def student_email(self, obj):
        """Show company email for company enrollments, user email for individual"""
        if obj.enrollment_type == 'company' and obj.company_email:
            return obj.company_email
        return obj.user.email
    student_email.short_description = "Email"
    student_email.admin_order_field = 'user__email'

    def programme_link(self, obj):
        url = reverse('admin:learnerships_learnershipprogramme_change', args=[obj.programme.pk])
        return format_html('<a href="{}">{}</a>', url, obj.programme.title)
    programme_link.short_description = "Programme"
    programme_link.admin_order_field = 'programme__title'

    def status_badge(self, obj):
        colors = {
            'provisional': '#FFA500',  # Orange
            'under_review': '#0000FF',  # Blue
            'confirmed': '#008000',  # Green
            'rejected': '#FF0000',  # Red
            'withdrawn': '#808080',  # Gray
            'cancelled': '#000000',  # Black
        }
        color = colors.get(obj.status, '#000000')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 4px 8px; '
            'border-radius: 4px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = "Status"
    status_badge.admin_order_field = 'status'

    def evidence_progress(self, obj):
        if not obj.programme.prerequisites:
            return format_html('<span style="color: green;">✓ No Prerequisites Required</span>')

        total = len(obj.programme.prerequisites)
        submitted = obj.prerequisite_evidences.count()
        approved = obj.prerequisite_evidences.filter(status='approved').count()

        if approved == total:
            return format_html(
                '<span style="color: green;">✓ {}/{} Approved</span>',
                approved, total
            )
        elif submitted < total:
            return format_html(
                '<span style="color: orange;">⚠ {}/{} Submitted</span>',
                submitted, total
            )
        else:
            return format_html(
                '<span style="color: blue;">⏳ {}/{} Pending Review</span>',
                approved, total
            )
    evidence_progress.short_description = "Evidence Progress"

    def evidence_summary(self, obj):
        """Detailed evidence summary for the detail view"""
        if not obj.programme.prerequisites:
            return format_html('<p style="color: green; font-weight: bold;">No prerequisites required for this programme.</p>')

        html = '<table style="width: 100%; border-collapse: collapse;">'
        html += '<tr style="background-color: #f0f0f0;">'
        html += '<th style="padding: 8px; text-align: left; border: 1px solid #ddd;">Prerequisite</th>'
        html += '<th style="padding: 8px; text-align: left; border: 1px solid #ddd;">Status</th>'
        html += '<th style="padding: 8px; text-align: left; border: 1px solid #ddd;">Reviewer</th>'
        html += '</tr>'

        for prereq_key in obj.programme.prerequisites:
            evidence = obj.prerequisite_evidences.filter(prerequisite_key=prereq_key).first()
            if evidence:
                status_color = {
                    'pending': 'orange',
                    'approved': 'green',
                    'rejected': 'red',
                }.get(evidence.status, 'gray')
                html += f'<tr>'
                html += f'<td style="padding: 8px; border: 1px solid #ddd;">{evidence.prerequisite_name}</td>'
                html += f'<td style="padding: 8px; border: 1px solid #ddd; color: {status_color}; font-weight: bold;">{evidence.get_status_display()}</td>'
                html += f'<td style="padding: 8px; border: 1px solid #ddd;">{evidence.reviewed_by or "-"}</td>'
                html += f'</tr>'
            else:
                html += f'<tr>'
                html += f'<td style="padding: 8px; border: 1px solid #ddd;">{prereq_key}</td>'
                html += f'<td style="padding: 8px; border: 1px solid #ddd; color: red;">Not Submitted</td>'
                html += f'<td style="padding: 8px; border: 1px solid #ddd;">-</td>'
                html += f'</tr>'

        html += '</table>'
        return format_html(html)
    evidence_summary.short_description = "Evidence Summary"

    def location_display(self, obj):
        if obj.selected_city and obj.selected_country:
            return f"{obj.selected_city}, {obj.selected_country}"
        elif obj.selected_country:
            return str(obj.selected_country)
        return "-"
    location_display.short_description = "Location"

    # Admin actions
    def mark_as_confirmed(self, request, queryset):
        """Bulk action to confirm enrollments"""
        count = 0
        for enrollment in queryset:
            if enrollment.has_all_evidence_approved:
                enrollment.status = 'confirmed'
                enrollment.confirmed_date = timezone.now()
                enrollment._changed_by = request.user
                enrollment._change_reason = 'Bulk confirmed by admin'
                enrollment.save()
                count += 1

        self.message_user(
            request,
            f'{count} enrollment(s) confirmed. Note: Only enrollments with all evidence approved were confirmed.'
        )
    mark_as_confirmed.short_description = "Mark as Confirmed (only if all evidence approved)"

    def mark_as_under_review(self, request, queryset):
        """Bulk action to mark as under review"""
        updated = queryset.update(status='under_review')
        self.message_user(request, f'{updated} enrollment(s) marked as under review.')
    mark_as_under_review.short_description = "Mark as Under Review"

    def mark_as_rejected(self, request, queryset):
        """Bulk action to reject enrollments"""
        updated = queryset.update(
            status='rejected',
            rejection_reason='Rejected by admin via bulk action'
        )
        self.message_user(request, f'{updated} enrollment(s) rejected.')
    mark_as_rejected.short_description = "Mark as Rejected"


@admin.register(PrerequisiteEvidence)
class PrerequisiteEvidenceAdmin(admin.ModelAdmin):
    list_display = (
        'student_name',
        'programme_name',
        'prerequisite_name',
        'status_badge',
        'evidence_file_link',
        'submitted_at',
        'reviewed_by',
        'reviewed_at',
    )
    list_filter = (
        'status',
        'enrollment__programme',
        'submitted_at',
        'reviewed_at',
    )
    search_fields = (
        'enrollment__user__email',
        'enrollment__user__first_name',
        'enrollment__user__last_name',
        'prerequisite_name',
        'prerequisite_key',
    )
    readonly_fields = (
        'enrollment',
        'prerequisite_key',
        'prerequisite_name',
        'evidence_file',
        'evidence_description',
        'submitted_at',
        'updated_at',
        'evidence_file_preview',
    )
    fieldsets = (
        ('Evidence Information', {
            'fields': (
                'enrollment',
                'prerequisite_key',
                'prerequisite_name',
                'evidence_file',
                'evidence_file_preview',
                'evidence_description',
                'submitted_at',
            ),
        }),
        ('Review', {
            'fields': (
                'status',
                'reviewed_by',
                'reviewed_at',
                'reviewer_notes',
            ),
        }),
    )
    actions = ['approve_evidence', 'reject_evidence', 'reset_to_pending']

    def student_name(self, obj):
        return obj.enrollment.user.get_full_name() or obj.enrollment.user.email
    student_name.short_description = "Student"

    def programme_name(self, obj):
        return obj.enrollment.programme.title
    programme_name.short_description = "Programme"

    def status_badge(self, obj):
        colors = {
            'pending': '#FFA500',  # Orange
            'approved': '#008000',  # Green
            'rejected': '#FF0000',  # Red
        }
        color = colors.get(obj.status, '#000000')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 4px 8px; '
            'border-radius: 4px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = "Status"
    status_badge.admin_order_field = 'status'

    def evidence_file_link(self, obj):
        if obj.evidence_file:
            return format_html(
                '<a href="{}" target="_blank" style="color: blue;">📄 Download/View</a>',
                obj.evidence_file.url
            )
        return "-"
    evidence_file_link.short_description = "Evidence File"

    def evidence_file_preview(self, obj):
        """Show image preview or PDF link"""
        if not obj.evidence_file:
            return "-"

        file_url = obj.evidence_file.url
        file_name = obj.evidence_file.name.lower()

        if file_name.endswith(('.jpg', '.jpeg', '.png', '.gif')):
            return format_html(
                '<img src="{}" style="max-width: 400px; max-height: 300px; border: 1px solid #ddd;" />',
                file_url
            )
        elif file_name.endswith('.pdf'):
            return format_html(
                '<a href="{}" target="_blank" style="font-size: 16px;">📄 Open PDF in New Tab</a>',
                file_url
            )
        else:
            return format_html(
                '<a href="{}" target="_blank">Download File</a>',
                file_url
            )
    evidence_file_preview.short_description = "Evidence Preview"

    # Admin actions
    def approve_evidence(self, request, queryset):
        """Bulk approve evidence"""
        count = 0
        for evidence in queryset.filter(status='pending'):
            evidence.approve(reviewer=request.user, notes='Approved via bulk action')
            count += 1
        self.message_user(request, f'{count} evidence item(s) approved.')
    approve_evidence.short_description = "Approve Selected Evidence"

    def reject_evidence(self, request, queryset):
        """Bulk reject evidence"""
        count = 0
        for evidence in queryset.filter(status='pending'):
            evidence.reject(
                reviewer=request.user,
                notes='Rejected via bulk action - please resubmit with valid documentation'
            )
            count += 1
        self.message_user(request, f'{count} evidence item(s) rejected.')
    reject_evidence.short_description = "Reject Selected Evidence"

    def reset_to_pending(self, request, queryset):
        """Reset evidence to pending status"""
        updated = queryset.update(
            status='pending',
            reviewed_by=None,
            reviewed_at=None,
            reviewer_notes=''
        )
        self.message_user(request, f'{updated} evidence item(s) reset to pending.')
    reset_to_pending.short_description = "Reset to Pending Status"


@admin.register(EnrollmentStatusHistory)
class EnrollmentStatusHistoryAdmin(admin.ModelAdmin):
    list_display = (
        'enrollment_student',
        'enrollment_programme',
        'from_status',
        'to_status',
        'changed_by',
        'changed_at',
    )
    list_filter = (
        'to_status',
        'from_status',
        'changed_at',
    )
    search_fields = (
        'enrollment__user__email',
        'enrollment__user__first_name',
        'enrollment__user__last_name',
        'enrollment__programme__title',
    )
    readonly_fields = ('enrollment', 'from_status', 'to_status', 'changed_by', 'reason', 'changed_at')

    def enrollment_student(self, obj):
        return obj.enrollment.user.get_full_name() or obj.enrollment.user.email
    enrollment_student.short_description = "Student"

    def enrollment_programme(self, obj):
        return obj.enrollment.programme.title
    enrollment_programme.short_description = "Programme"

    def has_add_permission(self, request):
        return False  # History is auto-generated

    def has_delete_permission(self, request, obj=None):
        return False  # Preserve audit trail