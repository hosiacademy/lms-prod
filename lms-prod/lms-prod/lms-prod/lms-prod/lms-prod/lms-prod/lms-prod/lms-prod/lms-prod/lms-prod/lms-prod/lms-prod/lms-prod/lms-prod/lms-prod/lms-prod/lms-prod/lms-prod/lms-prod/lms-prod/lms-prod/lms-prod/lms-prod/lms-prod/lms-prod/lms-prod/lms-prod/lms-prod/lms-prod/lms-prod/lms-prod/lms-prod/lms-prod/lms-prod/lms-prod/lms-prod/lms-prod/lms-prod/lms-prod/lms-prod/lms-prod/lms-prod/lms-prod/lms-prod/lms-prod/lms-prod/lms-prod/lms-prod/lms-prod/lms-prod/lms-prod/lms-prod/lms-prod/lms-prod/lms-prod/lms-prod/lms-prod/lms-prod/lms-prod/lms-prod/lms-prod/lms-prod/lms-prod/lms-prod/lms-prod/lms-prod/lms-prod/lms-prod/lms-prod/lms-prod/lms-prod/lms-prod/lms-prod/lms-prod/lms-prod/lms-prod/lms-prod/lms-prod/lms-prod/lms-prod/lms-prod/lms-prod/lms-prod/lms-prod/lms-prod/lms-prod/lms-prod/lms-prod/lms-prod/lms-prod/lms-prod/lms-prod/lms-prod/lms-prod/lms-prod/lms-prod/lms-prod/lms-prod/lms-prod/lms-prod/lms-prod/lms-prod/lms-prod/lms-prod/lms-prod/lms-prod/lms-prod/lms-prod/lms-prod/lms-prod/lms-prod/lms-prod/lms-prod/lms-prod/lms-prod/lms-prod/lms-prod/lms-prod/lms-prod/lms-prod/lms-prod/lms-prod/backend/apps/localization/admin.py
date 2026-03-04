# apps/localization/admin.py

from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _

from .models import (
    Language, Translation, Country, State, City, CountryOverride,
    AfricanCountryProfile, PublicHoliday, LocalizedGreeting, HolidayMessage,
    LocalizedPromotion, LocalizedAnnouncement
)
from apps.frontend_manage.models import AppAppearance  # For theme override preview


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    """
    Truly Afrocentric Language Admin — Country-Level Accuracy.
    Reflects the reality: African languages are spoken across multiple nations.
    Prioritizes official, national, and widely used languages in education and AI training.
    """
    list_display = (
        'name', 'native', 'code',
        'official_countries',
        'speakers_millions',
        'status_display', 'json_exist_display'
    )
    list_filter = ('status', 'rtl', 'json_exist')
    search_fields = ('name', 'native', 'code')
    ordering = ('name',)
    readonly_fields = ('countries_preview',)

    fieldsets = (
        ("Language Identity", {
            'fields': ('name', 'native', 'code'),
        }),
        ("African Context (Country-Level)", {
            'fields': ('countries_preview',),
            'description': mark_safe(
                "<strong>Pan-African Reality:</strong> One language → Many countries. "
                "Swahili is official in Tanzania, Kenya, Uganda, DRC, and lingua franca across East Africa. "
                "Hausa spans Nigeria, Niger, Ghana. Arabic across North Africa. "
                "This LMS celebrates cross-border African knowledge and unity. 🌍"
            )
        }),
        ("Technical", {
            'fields': ('rtl', 'status', 'json_exist')
        }),
        ("Timestamps", {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    def official_countries(self, obj):
        """
        Returns full names of African countries where this language has official or national status.
        No vague fallbacks — only real countries.
        """
        official_map = {
            'sw': 'Tanzania, Kenya, Uganda, Democratic Republic of the Congo, Rwanda',
            'ha': 'Niger, Nigeria',
            'yo': 'Benin, Nigeria',
            'ig': 'Nigeria',
            'am': 'Ethiopia',
            'om': 'Ethiopia',
            'ti': 'Eritrea, Ethiopia',
            'zu': 'South Africa',
            'xh': 'South Africa',
            'af': 'South Africa, Namibia',
            'ar': 'Algeria, Egypt, Libya, Mauritania, Morocco, Sudan, Tunisia',
            'fr': 'Benin, Burkina Faso, Cameroon, Central African Republic, Chad, Comoros, Democratic Republic of the Congo, Republic of the Congo, Cote d\'Ivoire, Djibouti, Gabon, Guinea, Madagascar, Mali, Mauritania, Niger, Senegal, Togo',
            'pt': 'Angola, Cape Verde, Guinea-Bissau, Mozambique, Sao Tome and Principe',
            'rw': 'Rwanda',
            'ln': 'Democratic Republic of the Congo, Republic of the Congo',
            'ak': 'Ghana',
            'sn': 'Zimbabwe',
            'so': 'Somalia, Djibouti',
            'en': 'Botswana, Gambia, Ghana, Kenya, Lesotho, Liberia, Malawi, Mauritius, Namibia, Nigeria, Rwanda, Seychelles, Sierra Leone, South Africa, South Sudan, Eswatini, Tanzania, Uganda, Zambia, Zimbabwe',
        }
        countries = official_map.get(obj.code.lower()[:2], None)
        return countries if countries else "No official status listed in African countries"
    official_countries.short_description = "Official In"

    def speakers_millions(self, obj):
        speakers_map = {
            'sw': '150–200M (L1+L2)', 'ha': '80–100M', 'yo': '45–50M',
            'ig': '30–40M', 'am': '35M+', 'om': '35M+', 'ar': '300M+ (Africa: 200M+)',
            'fr': '140M+ in Africa', 'en': '400M+ in Africa (L2)', 'pt': '40M+ in Africa',
            'ln': '70M+ (L2)', 'zu': '12M', 'rw': '12M',
            'sn': '15M+', 'so': '20M+', 'ak': '11M+', 'mg': '25M+',
            'ny': '8M+', 'bm': '14M+', 'ff': '40M+', 'wo': '12M+',
            'kr': '1M+', 'men': '2M+', 'din': '3M+', 'nus': '1M+',
            'kmb': '3M+', 'umb': '4M+', 'fon': '2M+', 'sg': '2M+',
            'tn': '6M+', 'ss': '1M+', 'st': '5M+', 've': '1M+',
            'ts': '2M+', 'nr': '1M+', 'af': '7M+',
            'ti': '7M+',
        }
        return speakers_map.get(obj.code.lower()[:2], "—")
    speakers_millions.short_description = "Speakers (Africa)"

    def countries_preview(self, obj):
        countries = self.official_countries(obj)
        speakers = self.speakers_millions(obj)

        return mark_safe(f"""
            <div style="background: #f8f9fa; padding: 15px; border-radius: 8px; border-left: 5px solid #27ae60;">
                <p><strong>Official African Countries:</strong> {countries}</p>
                <p><strong>Speakers in Africa:</strong> {speakers}</p>
            </div>
        """)
    countries_preview.short_description = "African Presence"

    def status_display(self, obj):
        color = "#27ae60" if obj.status else "#95a5a6"
        status = "Active" if obj.status else "Disabled"
        return format_html('<strong style="color: {};">{}</strong>', color, status)
    status_display.short_description = "Status"

    def json_exist_display(self, obj):
        color = "#27ae60" if obj.json_exist else "#e67e22"
        text = "Complete" if obj.json_exist else "Missing"
        return format_html('<strong style="color: {};">{}</strong>', color, text)
    json_exist_display.short_description = "Translations"

    class Media:
        css = {
            'all': ('admin/css/afrocentric_localization.css',)
        }


@admin.register(Translation)
class TranslationAdmin(admin.ModelAdmin):
    list_display = ('key', 'language', 'value_preview', 'description_short')
    list_filter = ('language',)
    search_fields = ('key', 'value', 'description')

    fieldsets = (
        ("Translation Details", {
            'fields': ('key', 'language', 'value', 'description'),
        }),
    )

    def value_preview(self, obj):
        return obj.value[:80] + ('...' if len(obj.value) > 80 else "")
    value_preview.short_description = "Value"

    def description_short(self, obj):
        return obj.description[:80] + ('...' if len(obj.description) > 80 else "") if obj.description else "—"
    description_short.short_description = "Description"


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'is_active')
    search_fields = ('code', 'name')
    list_filter = ('is_active',)


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    """Admin for states/regions within countries"""
    list_display = ('name', 'country', 'code', 'is_active')
    search_fields = ('name', 'code', 'country__name')
    list_filter = ('is_active', 'country')
    autocomplete_fields = ('country',)


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    """Admin for cities within states"""
    list_display = ('name', 'state', 'country', 'population', 'is_active')
    search_fields = ('name', 'state__name', 'country__name')
    list_filter = ('is_active', 'country', 'state')
    autocomplete_fields = ('country', 'state')


@admin.register(CountryOverride)
class CountryOverrideAdmin(admin.ModelAdmin):
    """
    Manage country-specific customizations for a truly "country sensitive" LMS.
    Examples: ZA → Sawubona! greeting, Youth Day banner (June 16), green/gold/red theme tweak.
    """
    list_display = (
        'country', 'is_default_display', 'greeting_preview',
        'holiday_date', 'default_language', 'theme_preview', 'updated_at'
    )
    list_filter = ('is_default', 'country')
    search_fields = ('country__name', 'greeting_message', 'cultural_note')
    readonly_fields = ('created_at', 'updated_at', 'full_preview')

    fieldsets = (
        ("Country Scope", {
            'fields': ('country', 'is_default', 'default_language'),
            'description': mark_safe(
                "<strong>Tip:</strong> Set one country as default for fallback when no user country is detected."
            )
        }),
        ("Cultural & Greeting Elements", {
            'fields': ('greeting_message', 'cultural_note'),
        }),
        ("Holidays & Visuals", {
            'fields': ('holiday_date', 'holiday_banner_url'),
        }),
        ("Theme Override (Colors & Mode)", {
            'fields': ('appearance',),
            'classes': ('collapse',),
        }),
        ("Preview", {
            'fields': ('full_preview',),
            'classes': ('collapse',),
        }),
        ("Timestamps", {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    def is_default_display(self, obj):
        return obj.is_default

    is_default_display.boolean = True
    is_default_display.short_description = "Default"

    def greeting_preview(self, obj):
        return obj.greeting_message[:60] + ('...' if len(obj.greeting_message) > 60 else "") if obj.greeting_message else "—"
    greeting_preview.short_description = "Greeting"

    def theme_preview(self, obj):
        if not obj.appearance:
            return "—"
        return format_html(
            '<div style="display: inline-block; vertical-align: middle;">'
            '<div style="width: 24px; height: 24px; background-color: {}; border: 1px solid #ccc; border-radius: 4px;"></div> '
            '<div style="width: 24px; height: 24px; background-color: {}; border: 1px solid #ccc; border-radius: 4px;"></div> '
            '<div style="width: 24px; height: 24px; background-color: {}; border: 1px solid #ccc; border-radius: 4px;"></div>'
            '</div>',
            obj.appearance.primary_color or '#000',
            obj.appearance.secondary_color or '#000',
            obj.appearance.background_color or '#fff'
        )
    theme_preview.short_description = "Theme"

    def full_preview(self, obj):
        html = '<div style="background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 5px solid #27ae60;">'
        
        if obj.greeting_message:
            html += f'<p><strong>Greeting:</strong> {obj.greeting_message}</p>'
        
        if obj.cultural_note:
            html += f'<p><strong>Cultural Note:</strong> {obj.cultural_note}</p>'
        
        if obj.holiday_date and obj.holiday_banner_url:
            html += f'<p><strong>Holiday:</strong> {obj.holiday_date} — <a href="{obj.holiday_banner_url}" target="_blank">Banner</a></p>'
        
        if obj.appearance:
            html += f'<p><strong>Theme Override:</strong> Primary {obj.appearance.primary_color}</p>'
        
        html += '</div>'
        return mark_safe(html)
    full_preview.short_description = "Full Country Preview"

    actions = ['make_default_override']

    def make_default_override(self, request, queryset):
        count = queryset.update(is_default=True)
        CountryOverride.objects.filter(is_default=True).exclude(id__in=queryset.values_list('id')).update(is_default=False)
        self.message_user(request, f'{count} country override(s) set as default.')
    make_default_override.short_description = "Set selected as default override"

# ============================================================================
# ADMIN FOR ENHANCED AFRICAN LOCALIZATION MODELS
# ============================================================================


@admin.register(AfricanCountryProfile)
class AfricanCountryProfileAdmin(admin.ModelAdmin):
    """
    Admin for African country profiles with cultural and linguistic data.
    """
    list_display = ('country', 'region', 'timezone', 'native_langs_preview', 'colonial_lang_display', 'is_active')
    list_filter = ('region', 'is_active', 'colonial_language')
    search_fields = ('country__name', 'country__code', 'cultural_values')
    filter_horizontal = ('native_languages',)
    
    fieldsets = (
        ("Country", {
            'fields': ('country', 'region', 'timezone', 'is_active'),
        }),
        ("Languages", {
            'fields': ('native_languages', 'colonial_language'),
            'description': mark_safe(
                "<strong>Native Languages:</strong> Indigenous pre-colonial languages.<br>"
                "<strong>Colonial Language:</strong> English, French, Portuguese, or Spanish."
            )
        }),
        ("Cultural Context", {
            'fields': ('cultural_values', 'dominant_religions'),
            'description': mark_safe(
                "<strong>Cultural Values:</strong> Ubuntu, Harambee, Sankofa, etc.<br>"
                "<strong>Religions:</strong> JSON list, e.g., [\"Christianity\", \"Islam\", \"Traditional\"]"
            )
        }),
        ("Metadata", {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def native_langs_preview(self, obj):
        langs = obj.native_languages.all()[:3]
        names = [lang.native for lang in langs]
        more = f" +{obj.native_languages.count() - 3}" if obj.native_languages.count() > 3 else ""
        return ", ".join(names) + more if names else "—"
    native_langs_preview.short_description = "Native Languages"
    
    def colonial_lang_display(self, obj):
        return obj.colonial_language.name if obj.colonial_language else "—"
    colonial_lang_display.short_description = "Colonial Language"


@admin.register(PublicHoliday)
class PublicHolidayAdmin(admin.ModelAdmin):
    """
    Admin for public holidays (national, religious, cultural).
    Localization admins use this to add country-specific holidays.
    """
    list_display = (
        'country', 'name', 'holiday_type', 'date_display',
        'duration_days', 'is_public_holiday', 'is_active', 'is_today_badge'
    )
    list_filter = ('country', 'holiday_type', 'is_public_holiday', 'is_active', 'month')
    search_fields = ('name', 'native_name', 'description', 'country__name')
    
    fieldsets = (
        ("Holiday Information", {
            'fields': ('country', 'name', 'native_name', 'holiday_type', 'description'),
        }),
        ("Date Configuration", {
            'fields': ('is_fixed_date', 'month', 'day', 'year_dates', 'duration_days'),
            'description': mark_safe(
                "<strong>Fixed Date:</strong> Use month/day (e.g., Jan 1).<br>"
                "<strong>Variable Date:</strong> Uncheck and provide year_dates JSON: "
                "{\"2024\": \"2024-04-10\", \"2025\": \"2025-03-30\", ...}"
            )
        }),
        ("Settings", {
            'fields': ('is_public_holiday', 'is_active'),
        }),
        ("Metadata", {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def date_display(self, obj):
        if obj.is_fixed_date and obj.month and obj.day:
            from datetime import date
            try:
                d = date(2024, obj.month, obj.day)
                return d.strftime("%B %d")
            except:
                return f"{obj.month}/{obj.day}"
        else:
            return "Variable (see year_dates)"
    date_display.short_description = "Date"
    
    def is_today_badge(self, obj):
        if obj.is_today():
            return format_html('<span style="background: #4CAF50; color: white; padding: 3px 8px; border-radius: 3px; font-weight: bold;">TODAY</span>')
        return "—"
    is_today_badge.short_description = "Status"
    
    actions = ['activate_holidays', 'deactivate_holidays']
    
    def activate_holidays(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} holiday(s) activated.')
    activate_holidays.short_description = "Activate selected holidays"
    
    def deactivate_holidays(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} holiday(s) deactivated.')
    deactivate_holidays.short_description = "Deactivate selected holidays"


@admin.register(LocalizedGreeting)
class LocalizedGreetingAdmin(admin.ModelAdmin):
    """
    Admin for localized greetings (splash screen).
    Combines native + international language greetings.
    """
    list_display = (
        'country', 'native_greeting', 'native_language', 'international_greeting',
        'time_of_day', 'holiday_link', 'priority', 'is_active', 'applicable_now'
    )
    list_filter = ('country', 'time_of_day', 'holiday', 'is_active', 'native_language')
    search_fields = ('native_greeting', 'international_greeting', 'welcome_message', 'country__name')
    
    fieldsets = (
        ("Country & Context", {
            'fields': ('country', 'time_of_day', 'holiday'),
        }),
        ("Native Language Greeting", {
            'fields': ('native_greeting', 'native_language'),
            'description': mark_safe(
                "<strong>Example:</strong> 'Jambo' (Swahili), 'Sawubona' (Zulu), 'Bawo ni' (Yoruba)"
            )
        }),
        ("International Language Greeting", {
            'fields': ('international_greeting', 'international_language'),
            'description': mark_safe(
                "<strong>Example:</strong> 'Hello' (English), 'Bonjour' (French), 'Olá' (Portuguese)"
            )
        }),
        ("Full Welcome Message", {
            'fields': ('welcome_message',),
            'description': mark_safe(
                "<strong>Example:</strong> 'Jambo! Hello and welcome to Hosi Academy!'"
            )
        }),
        ("Display Settings", {
            'fields': ('priority', 'is_active'),
            'description': mark_safe(
                "<strong>Priority:</strong> Higher = shown first. Holiday greetings should have high priority (e.g., 100)."
            )
        }),
        ("Metadata", {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def holiday_link(self, obj):
        if obj.holiday:
            return format_html('<a href="/admin/localization/publicholiday/{}/change/">{}</a>', obj.holiday.id, obj.holiday.name)
        return "—"
    holiday_link.short_description = "Holiday"
    
    def applicable_now(self, obj):
        if obj.is_applicable_now():
            return format_html('<span style="background: #4CAF50; color: white; padding: 3px 8px; border-radius: 3px;">✓ ACTIVE NOW</span>')
        return "—"
    applicable_now.short_description = "Active"
    
    actions = ['duplicate_greeting', 'set_high_priority']
    
    def duplicate_greeting(self, request, queryset):
        for greeting in queryset:
            greeting.pk = None
            greeting.save()
        self.message_user(request, f'{queryset.count()} greeting(s) duplicated.')
    duplicate_greeting.short_description = "Duplicate selected greetings"
    
    def set_high_priority(self, request, queryset):
        count = queryset.update(priority=100)
        self.message_user(request, f'{count} greeting(s) set to high priority.')
    set_high_priority.short_description = "Set to high priority (100)"


@admin.register(HolidayMessage)
class HolidayMessageAdmin(admin.ModelAdmin):
    """
    Admin for holiday messages (banners, alerts).
    Shown before, during, and after holidays.
    """
    list_display = (
        'holiday', 'message_preview', 'show_banner', 'banner_color_preview',
        'timing_display', 'is_active', 'active_now_badge', 'created_by'
    )
    list_filter = ('holiday__country', 'show_banner', 'is_active', 'holiday__holiday_type')
    search_fields = ('message', 'native_language_message', 'holiday__name')
    
    fieldsets = (
        ("Holiday", {
            'fields': ('holiday',),
        }),
        ("Message Content", {
            'fields': ('message', 'native_language_message'),
            'description': mark_safe(
                "<strong>Message:</strong> Can include HTML.<br>"
                "<strong>Native Message:</strong> Optional translation in native language."
            )
        }),
        ("Display Settings", {
            'fields': ('show_banner', 'banner_color', 'banner_icon'),
        }),
        ("Timing", {
            'fields': ('show_days_before', 'show_days_after'),
            'description': mark_safe(
                "<strong>Before:</strong> Start showing X days before holiday.<br>"
                "<strong>After:</strong> Continue showing X days after holiday."
            )
        }),
        ("Status", {
            'fields': ('is_active', 'created_by'),
        }),
        ("Metadata", {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    
    readonly_fields = ('created_by', 'created_at', 'updated_at')
    
    def save_model(self, request, obj, form, change):
        if not obj.created_by:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    def message_preview(self, obj):
        return obj.message[:80] + ('...' if len(obj.message) > 80 else "")
    message_preview.short_description = "Message"
    
    def banner_color_preview(self, obj):
        if obj.show_banner:
            return format_html(
                '<div style="display: inline-block; width: 30px; height: 20px; background-color: {}; border: 1px solid #ccc; border-radius: 3px;"></div>',
                obj.banner_color
            )
        return "—"
    banner_color_preview.short_description = "Color"
    
    def timing_display(self, obj):
        return f"{obj.show_days_before} days before, {obj.show_days_after} days after"
    timing_display.short_description = "Display Window"
    
    def active_now_badge(self, obj):
        if obj.is_active_now():
            return format_html('<span style="background: #4CAF50; color: white; padding: 3px 8px; border-radius: 3px; font-weight: bold;">SHOWING NOW</span>')
        return "—"
    active_now_badge.short_description = "Status"


# ============================================================================
# PROMOTIONS & ANNOUNCEMENTS ADMIN
# ============================================================================

@admin.register(LocalizedPromotion)
class LocalizedPromotionAdmin(admin.ModelAdmin):
    """
    Admin for country-specific promotions.
    Allows setting discounts, offers, campaigns targeting specific countries.
    """
    list_display = (
        'title', 'promotion_type', 'countries_display', 'date_range',
        'priority', 'active_badge', 'days_left', 'show_locations'
    )
    list_filter = ('promotion_type', 'is_active', 'start_date', 'end_date', 'countries')
    search_fields = ('title', 'native_title', 'description')
    filter_horizontal = ('countries',)

    fieldsets = (
        ("Targeting", {
            'fields': ('countries', 'priority'),
            'description': mark_safe(
                "<strong>Select countries</strong> where this promotion should appear. "
                "Higher priority promotions show first."
            )
        }),
        ("Content", {
            'fields': (
                ('title', 'native_title'),
                ('description', 'native_description'),
                'promotion_type'
            ),
        }),
        ("Visual Design", {
            'fields': (
                'image',
                'image_url',
                ('background_color', 'text_color'),
                'icon'
            ),
            'description': mark_safe(
                "<strong>Image:</strong> Upload an image OR provide a URL. "
                "<strong>Colors:</strong> Use hex codes like #FF5722. "
                "<strong>Icon:</strong> Use emoji like 🎉, 💰, 🎓"
            )
        }),
        ("Call to Action", {
            'fields': ('cta_text', 'cta_url'),
        }),
        ("Scheduling", {
            'fields': ('start_date', 'end_date'),
            'description': mark_safe(
                "<strong>Promotion will only show between these dates</strong>"
            )
        }),
        ("Display Settings", {
            'fields': ('show_on_splash', 'show_on_onboarding', 'show_on_home'),
        }),
        ("Metadata", {
            'fields': ('is_active', 'created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('created_by', 'created_at', 'updated_at')

    def save_model(self, request, obj, form, change):
        if not obj.created_by:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def countries_display(self, obj):
        countries = obj.countries.all()
        if countries.count() == 0:
            return "—"
        elif countries.count() <= 3:
            return ", ".join([c.code for c in countries])
        else:
            first_three = ", ".join([c.code for c in countries[:3]])
            return f"{first_three} (+{countries.count() - 3} more)"
    countries_display.short_description = "Countries"

    def date_range(self, obj):
        return f"{obj.start_date} to {obj.end_date}"
    date_range.short_description = "Date Range"

    def active_badge(self, obj):
        if obj.is_active_now():
            return format_html(
                '<span style="background: #4CAF50; color: white; padding: 3px 8px; border-radius: 3px; font-weight: bold;">ACTIVE NOW</span>'
            )
        elif not obj.is_active:
            return format_html(
                '<span style="background: #F44336; color: white; padding: 3px 8px; border-radius: 3px;">DISABLED</span>'
            )
        else:
            from datetime import date
            today = date.today()
            if today < obj.start_date:
                return format_html(
                    '<span style="background: #FFC107; color: black; padding: 3px 8px; border-radius: 3px;">SCHEDULED</span>'
                )
            else:
                return format_html(
                    '<span style="background: #9E9E9E; color: white; padding: 3px 8px; border-radius: 3px;">ENDED</span>'
                )
    active_badge.short_description = "Status"

    def days_left(self, obj):
        if obj.is_active_now():
            days = obj.days_remaining()
            if days == 0:
                return "Last day!"
            elif days == 1:
                return "1 day left"
            else:
                return f"{days} days left"
        return "—"
    days_left.short_description = "Time Left"

    def show_locations(self, obj):
        locations = []
        if obj.show_on_splash:
            locations.append("Splash")
        if obj.show_on_onboarding:
            locations.append("Onboarding")
        if obj.show_on_home:
            locations.append("Home")
        return ", ".join(locations) if locations else "—"
    show_locations.short_description = "Show On"

    actions = ['activate_promotions', 'deactivate_promotions']

    def activate_promotions(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} promotion(s) activated.')
    activate_promotions.short_description = "Activate selected promotions"

    def deactivate_promotions(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} promotion(s) deactivated.')
    deactivate_promotions.short_description = "Deactivate selected promotions"


@admin.register(LocalizedAnnouncement)
class LocalizedAnnouncementAdmin(admin.ModelAdmin):
    """
    Admin for country-specific announcements.
    Allows creating pop-up announcements for onboarding and other pages.
    """
    list_display = (
        'title', 'announcement_type', 'countries_display', 'date_range',
        'priority', 'active_badge', 'show_locations', 'dismissible_badge'
    )
    list_filter = ('announcement_type', 'is_active', 'start_date', 'countries', 'is_dismissible')
    search_fields = ('title', 'native_title', 'message')
    filter_horizontal = ('countries',)

    fieldsets = (
        ("Targeting", {
            'fields': ('countries', 'priority'),
            'description': mark_safe(
                "<strong>Leave countries empty</strong> to show to all countries. "
                "Higher priority announcements show first."
            )
        }),
        ("Content", {
            'fields': (
                ('title', 'native_title'),
                ('message', 'native_message'),
                'announcement_type'
            ),
        }),
        ("Visual Design", {
            'fields': (
                'image',
                'icon',
                ('background_color', 'text_color')
            ),
            'description': mark_safe(
                "<strong>Image:</strong> Upload an announcement banner image. "
                "<strong>Icon:</strong> Use emoji like ℹ️, ⚠️, ✅, 📢. "
                "<strong>Colors:</strong> Use hex codes like #2196F3"
            )
        }),
        ("Action Button (Optional)", {
            'fields': ('action_text', 'action_url'),
            'description': mark_safe(
                "<strong>Optional:</strong> Add a button for users to take action"
            )
        }),
        ("Scheduling", {
            'fields': ('start_date', 'end_date'),
            'description': mark_safe(
                "<strong>Leave end date empty</strong> for indefinite display"
            )
        }),
        ("Display Settings", {
            'fields': (
                'show_on_splash',
                'show_on_onboarding',
                'show_on_home',
                'is_dismissible',
                'require_acknowledgment'
            ),
        }),
        ("Metadata", {
            'fields': ('is_active', 'created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('created_by', 'created_at', 'updated_at')

    def save_model(self, request, obj, form, change):
        if not obj.created_by:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def countries_display(self, obj):
        if obj.is_global():
            return format_html('<strong>All Countries</strong>')

        countries = obj.countries.all()
        if countries.count() <= 3:
            return ", ".join([c.code for c in countries])
        else:
            first_three = ", ".join([c.code for c in countries[:3]])
            return f"{first_three} (+{countries.count() - 3} more)"
    countries_display.short_description = "Countries"

    def date_range(self, obj):
        if obj.end_date:
            return f"{obj.start_date} to {obj.end_date}"
        else:
            return f"{obj.start_date} onwards (indefinite)"
    date_range.short_description = "Date Range"

    def active_badge(self, obj):
        if obj.is_active_now():
            return format_html(
                '<span style="background: #4CAF50; color: white; padding: 3px 8px; border-radius: 3px; font-weight: bold;">SHOWING NOW</span>'
            )
        elif not obj.is_active:
            return format_html(
                '<span style="background: #F44336; color: white; padding: 3px 8px; border-radius: 3px;">DISABLED</span>'
            )
        else:
            from datetime import date
            today = date.today()
            if today < obj.start_date:
                return format_html(
                    '<span style="background: #FFC107; color: black; padding: 3px 8px; border-radius: 3px;">SCHEDULED</span>'
                )
            else:
                return format_html(
                    '<span style="background: #9E9E9E; color: white; padding: 3px 8px; border-radius: 3px;">ENDED</span>'
                )
    active_badge.short_description = "Status"

    def show_locations(self, obj):
        locations = []
        if obj.show_on_splash:
            locations.append("Splash")
        if obj.show_on_onboarding:
            locations.append("Onboarding")
        if obj.show_on_home:
            locations.append("Home")
        return ", ".join(locations) if locations else "—"
    show_locations.short_description = "Show On"

    def dismissible_badge(self, obj):
        if obj.require_acknowledgment:
            return format_html(
                '<span style="background: #FF5722; color: white; padding: 3px 8px; border-radius: 3px;">MUST ACK</span>'
            )
        elif obj.is_dismissible:
            return format_html(
                '<span style="background: #4CAF50; color: white; padding: 3px 8px; border-radius: 3px;">DISMISSIBLE</span>'
            )
        else:
            return format_html(
                '<span style="background: #F44336; color: white; padding: 3px 8px; border-radius: 3px;">STICKY</span>'
            )
    dismissible_badge.short_description = "User Action"

    actions = ['activate_announcements', 'deactivate_announcements']

    def activate_announcements(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} announcement(s) activated.')
    activate_announcements.short_description = "Activate selected announcements"

    def deactivate_announcements(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} announcement(s) deactivated.')
    deactivate_announcements.short_description = "Deactivate selected announcements"
