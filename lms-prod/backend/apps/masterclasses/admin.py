# apps/masterclasses/admin.py
from django.contrib import admin
from django import forms
from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Count, Sum, Q, Avg
from django.urls import path
from django.shortcuts import render
from datetime import datetime, timedelta
from .models import Masterclass, AFRICAN_COUNTRIES
from apps.aicerts_courses.models import AiCertsCourse  # ← UNCOMMENTED - safe

# ==================== CUSTOM FORM ====================

class MasterclassAdminForm(forms.ModelForm):
    class Meta:
        model = Masterclass
        fields = '__all__'
        widgets = {
            'provider_courses': forms.SelectMultiple(attrs={'size': 10}),
            'description': forms.Textarea(attrs={'rows': 5}),
            'notes': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['provider_courses'].queryset = AiCertsCourse.objects.filter(
            is_offered=True
        ).order_by('fullname')

        if not self.instance.pk:
            self.initial.update({
                'status': 'scheduled',
                'currency': 'USD',
                'stream_type': 'professional',
                'tier': 'standard',
                'price_physical': 700.00,
                'price_online': 500.00,
            })

# ==================== CUSTOM FILTERS ====================

class ScheduleStatusFilter(admin.SimpleListFilter):
    title = 'Schedule Status'
    parameter_name = 'schedule_status'

    def lookups(self, request, model_admin):
        return (
            ('future', 'Future / Scheduled'),
            ('current', 'Currently Ongoing'),
            ('past', 'Past / Completed'),
        )

    def queryset(self, request, queryset):
        today = timezone.now().date()
        if self.value() == 'future':
            return queryset.filter(start_date__gt=today, status='scheduled')
        if self.value() == 'current':
            return queryset.filter(
                Q(start_date__lte=today) & Q(end_date__gte=today),
                status__in=['scheduled', 'ongoing']
            )
        if self.value() == 'past':
            return queryset.filter(
                Q(end_date__lt=today) | Q(status__in=['completed', 'cancelled'])
            )
        return queryset

class StreamTypeFilter(admin.SimpleListFilter):
    title = 'Stream Type'
    parameter_name = 'stream_type'

    def lookups(self, request, model_admin):
        return Masterclass.STREAM_TYPE_CHOICES

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(stream_type=self.value())
        return queryset

class TierFilter(admin.SimpleListFilter):
    title = 'Tier'
    parameter_name = 'tier'

    def lookups(self, request, model_admin):
        return Masterclass.TIER_CHOICES

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(tier=self.value())
        return queryset

class CountryFilter(admin.SimpleListFilter):
    title = 'Country'
    parameter_name = 'country_code'

    def lookups(self, request, model_admin):
        countries = Masterclass.objects.exclude(
            country_code__isnull=True
        ).values_list(
            'country_code', 'country_name'
        ).distinct().order_by('country_name')
        
        return [(code, name) for code, name in countries if code and name]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(country_code=self.value())
        return queryset

# ==================== MAIN ADMIN ====================

@admin.register(Masterclass)
class MasterclassAdmin(admin.ModelAdmin):
    form = MasterclassAdminForm
    
    list_display = [
        'title_link',
        'status_badge',
        'stream_type_badge',
        'tier_badge',
        'date_range',
        'location_display',
        'courses_count_badge',
        'category_badge',
        'focus_area_short',
        'price_display',
        'online_price_display',
        'participants_progress',
        'duration_display',
        'is_featured_icon',
    ]
    
    list_filter = [
        'status',
        ScheduleStatusFilter,
        StreamTypeFilter,
        TierFilter,
        CountryFilter,
        'is_featured',
        'start_date',
    ]
    
    search_fields = [
        'title',
        'slug',
        'description',
        'category',
        'focus_area',
        'city',
        'venue',
        'country_name',
        'provider_courses__fullname',
    ]
    
    date_hierarchy = 'start_date'
    list_per_page = 25
    list_select_related = True
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'description', 'category'),
        }),
        ('Frontend Filtering', {
            'fields': ('stream_type', 'tier', 'focus_area'),
            'description': 'Fields used for frontend filtering and categorization'
        }),
        ('Location Information', {
            'fields': ('country_code', 'country_name', 'city', 'venue'),
            'description': 'Specific location details for the masterclass'
        }),
        ('Linked AiCerts Courses', {
            'fields': ('provider_courses',),
            'description': 'Select one or more offered AiCerts courses. Category will auto-update on save.'
        }),
        ('Schedule & Status', {
            'fields': ('start_date', 'end_date', 'status', 'is_featured'),
        }),
        ('Pricing & Capacity', {
            'fields': ('price', 'currency', 'max_participants', 'current_participants'),
        }),
        ('Additional Information', {
            'fields': ('notes', 'locations'),
            'description': 'Notes and legacy locations field (auto-populated)',
            'classes': ('collapse',),
        }),
        ('Timestamps (Read-only)', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'category')
    
    # ==================== ALL DISPLAY METHODS ====================
    def title_link(self, obj):
        url = f"/admin/masterclasses/masterclass/{obj.pk}/change/"
        return format_html('<a href="{}">{}</a>', url, obj.title[:50] + '...' if len(obj.title) > 50 else obj.title)
    title_link.short_description = "Title"

    def status_badge(self, obj):
        colors = {
            'scheduled': '#007bff',
            'ongoing': '#28a745',
            'completed': '#6c757d',
            'cancelled': '#dc3545',
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color:{}; color:white; padding:4px 10px; border-radius:12px; font-weight:bold; font-size:11px;">{}</span>',
            color, obj.get_status_display()[:3].upper()
        )
    status_badge.short_description = "Status"

    def stream_type_badge(self, obj):
        colors = {
            'professional': '#4e73df',
            'technical': '#1cc88a',
        }
        color = colors.get(obj.stream_type, '#6c757d')
        return format_html(
            '<span style="background-color:{}; color:white; padding:4px 8px; border-radius:12px; font-size:11px;">{}</span>',
            color, obj.get_stream_type_display()[:3].upper()
        )
    stream_type_badge.short_description = "Stream"

    def tier_badge(self, obj):
        colors = {
            'basic': '#858796',
            'standard': '#36b9cc',
            'premium': '#f6c23e',
        }
        color = colors.get(obj.tier or 'standard', '#6c757d')
        return format_html(
            '<span style="background-color:{}; color:{}; padding:4px 8px; border-radius:12px; font-size:11px;">{}</span>',
            color, '#000' if obj.tier == 'premium' else 'white', 
            obj.get_tier_display() if obj.tier else '—'
        )
    tier_badge.short_description = "Tier"

    def date_range(self, obj):
        if obj.start_date and obj.end_date:
            return f"{obj.start_date.strftime('%d %b')} → {obj.end_date.strftime('%d %b %Y')}"
        return "—"
    date_range.short_description = "Dates"

    def location_display(self, obj):
        if obj.city and obj.country_name:
            return f"{obj.city}, {obj.country_name}"
        elif obj.country_name:
            return obj.country_name
        return "—"
    location_display.short_description = "Location"

    def courses_count_badge(self, obj):
        count = obj.provider_courses.count()
        if count == 0:
            return format_html('<span style="color:#dc3545; font-size:11px;">None</span>')
        return format_html(
            '<span style="background:#6f42c1; color:white; padding:3px 6px; border-radius:12px; font-size:11px;">{}</span>',
            count
        )
    courses_count_badge.short_description = "Courses"

    def category_badge(self, obj):
        if not obj.category:
            return "—"
        return format_html(
            '<span style="background:#17a2b8; color:white; padding:3px 6px; border-radius:12px; font-size:11px;">{}</span>',
            obj.category[:20] + '...' if len(obj.category) > 20 else obj.category
        )
    category_badge.short_description = "Category"

    def focus_area_short(self, obj):
        if not obj.focus_area:
            return "—"
        return obj.focus_area[:25] + '...' if len(obj.focus_area) > 25 else obj.focus_area
    focus_area_short.short_description = "Focus Area"

    def price_display(self, obj):
        return f"{obj.currency} {obj.price_physical:,.0f}" if obj.price_physical else "—"
    price_display.short_description = "Physical Price"

    def online_price_display(self, obj):
        return f"{obj.currency} {obj.price_online:,.0f}" if obj.price_online else "—"
    online_price_display.short_description = "Online Price"

    def participants_progress(self, obj):
        if obj.max_participants == 0:
            return "—"
        percent = int((obj.current_participants / obj.max_participants) * 100)
        color = '#dc3545' if percent >= 100 else '#28a745'
        return format_html(
            '<span style="color:{}; font-size:11px;">{}/{} ({}%)</span>',
            color, obj.current_participants, obj.max_participants, percent
        )
    participants_progress.short_description = "Participants"

    def duration_display(self, obj):
        days = obj.duration_days
        if days is None:
            return "—"
        return f"{days}d"
    duration_display.short_description = "Dur"

    def is_featured_icon(self, obj):
        return format_html('⭐') if obj.is_featured else ''
    is_featured_icon.short_description = "⭐"

    # Custom save to handle country_name auto-population
    def save_model(self, request, obj, form, change):
        if obj.country_code and not obj.country_name:
            country_dict = dict(AFRICAN_COUNTRIES)
            obj.country_name = country_dict.get(obj.country_code, obj.country_code)
        super().save_model(request, obj, form, change)

# ==================== COMPLETED MASTERCLASSES ADMIN ====================

class CompletedMasterclassAdmin(MasterclassAdmin):
    def get_queryset(self, request):
        return super().get_queryset(request).filter(status='completed')

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    # Explicitly alias ALL display methods from parent (this fixes ALL admin.E108 errors)
    title_link = MasterclassAdmin.title_link
    status_badge = MasterclassAdmin.status_badge
    stream_type_badge = MasterclassAdmin.stream_type_badge
    tier_badge = MasterclassAdmin.tier_badge
    date_range = MasterclassAdmin.date_range
    location_display = MasterclassAdmin.location_display
    courses_count_badge = MasterclassAdmin.courses_count_badge
    category_badge = MasterclassAdmin.category_badge
    focus_area_short = MasterclassAdmin.focus_area_short
    price_display = MasterclassAdmin.price_display
    participants_progress = MasterclassAdmin.participants_progress
    duration_display = MasterclassAdmin.duration_display
    is_featured_icon = MasterclassAdmin.is_featured_icon

# ==================== ANALYTICS ADMIN SITE ====================

class MasterclassAnalyticsAdmin(admin.AdminSite):
    site_header = "Masterclasses Analytics Dashboard"
    site_title = "Masterclasses Analytics"
    index_title = "Analytics Overview"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('', self.admin_view(self.analytics_view), name='analytics'),
        ]
        return custom_urls + urls

    def analytics_view(self, request):
        today = timezone.now().date()

        total_masterclasses = Masterclass.objects.count()
        scheduled_masterclasses = Masterclass.objects.filter(status='scheduled', start_date__gt=today).count()
        ongoing_masterclasses = Masterclass.objects.filter(
            Q(start_date__lte=today) & Q(end_date__gte=today),
            status__in=['scheduled', 'ongoing']
        ).count()
        completed_masterclasses = Masterclass.objects.filter(status='completed').count()
        
        stream_type_counts = Masterclass.objects.values('stream_type').annotate(
            count=Count('id')
        ).order_by('-count')
        
        tier_counts = Masterclass.objects.values('tier').annotate(
            count=Count('id')
        ).order_by('-count')
        
        country_counts = Masterclass.objects.exclude(country_code__isnull=True).values(
            'country_name'
        ).annotate(
            count=Count('id')
        ).order_by('-count')[:10]
        
        focus_area_counts = Masterclass.objects.exclude(focus_area__isnull=True).values(
            'focus_area'
        ).annotate(
            count=Count('id')
        ).order_by('-count')[:10]

        total_revenue = Masterclass.objects.aggregate(
            total=Sum('price' * 'current_participants')
        )['total'] or 0

        avg_price = Masterclass.objects.aggregate(avg=Avg('price'))['avg'] or 0
        avg_participation = Masterclass.objects.aggregate(avg=Avg('current_participants'))['avg'] or 0

        twelve_months_ago = today - timedelta(days=365)
        monthly_data = Masterclass.objects.filter(
            created_at__gte=twelve_months_ago
        ).extra({
            'month': "date_trunc('month', created_at)"
        }).values('month').annotate(
            count=Count('id'),
            participants=Sum('current_participants'),
            revenue=Sum('price' * 'current_participants')
        ).order_by('month')

        top_masterclasses = Masterclass.objects.order_by('-current_participants')[:10]

        context = {
            'total_masterclasses': total_masterclasses,
            'scheduled_masterclasses': scheduled_masterclasses,
            'ongoing_masterclasses': ongoing_masterclasses,
            'completed_masterclasses': completed_masterclasses,
            'stream_type_counts': list(stream_type_counts),
            'tier_counts': list(tier_counts),
            'country_counts': list(country_counts),
            'focus_area_counts': list(focus_area_counts),
            'total_revenue': total_revenue,
            'avg_price': avg_price,
            'avg_participation': avg_participation,
            'monthly_data': list(monthly_data),
            'top_masterclasses': list(top_masterclasses.values('title', 'current_participants', 'stream_type', 'tier')),
            'today': today,
        }

        return render(request, 'admin/masterclasses/analytics.html', context)

# Create analytics site instance
analytics_site = MasterclassAnalyticsAdmin(name='masterclasses_analytics')

# ==================== COMPLETED SITE ====================

completed_site = admin.AdminSite(name='completed_masterclasses')
completed_site.site_header = "Completed Masterclasses"
completed_site.site_title = "Completed Masterclasses"
completed_site.index_title = "Historical Masterclasses"
completed_site.register(Masterclass, CompletedMasterclassAdmin)

# ==================== EXPORT FOR urls.py ====================
__all__ = ['analytics_site', 'completed_site']