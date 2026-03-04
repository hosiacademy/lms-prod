# apps/localization/models.py
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model

User = get_user_model()


class Language(models.Model):
    """
    Language model mapped to the existing 'languages' table in hosiacademylms database.
    Enhanced with Afrocentric context in mind — supporting Africa's rich linguistic diversity.
    """

    code = models.CharField(
        max_length=191,
        unique=True,
        help_text=_("ISO 639-1 or 639-2 language code (e.g., 'sw' for Swahili, 'yo' for Yorùbá)")
    )
    name = models.CharField(
        max_length=191,
        help_text=_("English name of the language")
    )
    native = models.CharField(
        max_length=191,
        help_text=_("Name in the native language (e.g., 'Kiswahili', 'Èdè Yorùbá')")
    )
    rtl = models.SmallIntegerField(
        default=0,
        choices=((0, 'Left-to-Right'), (1, 'Right-to-Left')),
        help_text=_("1 = Right-to-Left (e.g., Arabic, Geʽez for Amharic/Tigrinya)")
    )
    status = models.SmallIntegerField(
        default=1,
        choices=((0, 'Disabled'), (1, 'Active')),
        help_text=_("Is this language available in the LMS?")
    )
    json_exist = models.SmallIntegerField(
        default=0,
        choices=((0, 'Missing'), (1, 'Translation files present')),
        help_text=_("Do translation JSON files exist for this language?")
    )

    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        db_table = 'languages'  # Maps directly to existing Infix LMS table
        verbose_name = _("Language")
        verbose_name_plural = _("Languages")
        ordering = ['name']

    def __str__(self):
        return f"{self.native or self.name} ({self.code.upper()})"

    # Afrocentric helper properties (used in admin & API)
    def is_african_origin(self):
        """Quick flag for African indigenous/original languages"""
        african_codes = ['sw', 'yo', 'ig', 'ha', 'zu', 'xh', 'am', 'om', 'ti', 'rw', 'ln', 'ak', 'sn', 'so']
        return self.code.lower()[:2] in african_codes

    def get_script_name(self):
        scripts = {
            'am': 'Geʽez (ግዕዝ)',
            'ti': 'Geʽez',
            'ar': 'Arabic script (عربي)',
            'ha': 'Latin + Ajami (عجمي)',
            'yo': 'Latin with diacritics',
            'sw': 'Latin',
            'zu': 'Latin',
            'rw': 'Latin',
        }
        return scripts.get(self.code.lower()[:2], 'Latin')

    def get_primary_countries(self):
        """Returns list of country codes where this is official/widely used"""
        countries = {
            'sw': ['TZ', 'KE', 'UG', 'CD', 'RW'],
            'ha': ['NG', 'NE', 'GH'],
            'yo': ['NG', 'BJ'],
            'ig': ['NG'],
            'am': ['ET'],
            'om': ['ET'],
            'ti': ['ER', 'ET'],
            'zu': ['ZA'],
            'xh': ['ZA'],
            'af': ['ZA', 'NA'],
            'ar': ['EG', 'MA', 'DZ', 'TN', 'SD', 'LY'],
            'fr': ['SN', 'CI', 'CM', 'BF', 'ML', 'NE', 'TG'],
            'pt': ['AO', 'MZ', 'GW', 'CV', 'ST'],
            'rw': ['RW'],
            'ln': ['CD', 'CG'],
            'ak': ['GH'],
            'sn': ['ZW', 'ZA'],
            'so': ['SO', 'ET'],
            'en': ['NG', 'KE', 'ZA', 'GH', 'UG', 'ZW', 'RW'],
        }
        return countries.get(self.code.lower()[:2], [])


class Country(models.Model):
    """
    Countries with Afro-centric focus (e.g., South Africa, Nigeria, Kenya).
    Used for country-sensitive LMS customizations.
    """
    code = models.CharField(
        max_length=2,
        unique=True,
        help_text=_("ISO 3166-1 alpha-2 code, e.g., 'ZA', 'NG', 'KE'")
    )
    name = models.CharField(max_length=100, help_text=_("Full country name"))
    is_active = models.BooleanField(default=True)
    phone_code = models.CharField(
        max_length=10,
        blank=True,
        null=True,
        help_text=_("Country phone calling code (e.g., '+27')")
    )

    class Meta:
        db_table = 'localization_countries'
        verbose_name = _("Country")
        verbose_name_plural = _("Countries")
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class State(models.Model):
    """
    States/Regions/Provinces within countries.
    Used for cascading location selection (Country -> State -> City).
    """
    country = models.ForeignKey(
        Country,
        on_delete=models.CASCADE,
        related_name='states',
        help_text=_("Country this state belongs to")
    )
    name = models.CharField(
        max_length=100,
        help_text=_("State/Region/Province name (e.g., 'Gauteng', 'Lagos State', 'Nairobi County')")
    )
    code = models.CharField(
        max_length=10,
        blank=True,
        help_text=_("State code if applicable (e.g., 'GT', 'LA')")
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'localization_states'
        verbose_name = _("State/Region")
        verbose_name_plural = _("States/Regions")
        ordering = ['country', 'name']
        unique_together = ['country', 'name']

    def __str__(self):
        return f"{self.name}, {self.country.name}"


class City(models.Model):
    """
    Cities within states/countries.
    Used for granular location selection (Country -> State -> City).
    """
    state = models.ForeignKey(
        State,
        on_delete=models.CASCADE,
        related_name='cities',
        help_text=_("State this city belongs to")
    )
    country = models.ForeignKey(
        Country,
        on_delete=models.CASCADE,
        related_name='cities',
        help_text=_("Country this city belongs to (denormalized for quick access)")
    )
    name = models.CharField(
        max_length=100,
        help_text=_("City name (e.g., 'Johannesburg', 'Lagos', 'Nairobi')")
    )
    is_active = models.BooleanField(default=True)
    population = models.IntegerField(
        null=True,
        blank=True,
        help_text=_("City population (optional, for sorting)")
    )

    class Meta:
        db_table = 'localization_cities'
        verbose_name = _("City")
        verbose_name_plural = _("Cities")
        ordering = ['country', 'state', 'name']
        unique_together = ['state', 'name']

    def __str__(self):
        return f"{self.name}, {self.state.name}, {self.country.name}"


class CountryOverride(models.Model):
    """
    Country-specific nuances for "country sensitive" LMS.
    Examples:
    - ZA: 'Sawubona!' greeting, Youth Day (16 June) banner, green/gold/red colors
    - NG: Yoruba/Igbo/Hausa greetings, Independence Day theme
    - KE: Swahili greeting, Jamhuri Day banner
    Overrides appearance/themes from frontend_manage.
    """
    country = models.OneToOneField(
        Country,
        on_delete=models.CASCADE,
        related_name='override',
        help_text=_("One override per country")
    )

    # Link to appearance override (colors, mode, etc.)
    appearance = models.ForeignKey(
        'frontend_manage.AppAppearance',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text=_("Optional color/mode override for this country")
    )

    # Cultural & Country-Specific Elements
    greeting_message = models.CharField(
        max_length=200,
        blank=True,
        help_text=_("Country-specific greeting (e.g., 'Sawubona!' for ZA)")
    )
    holiday_banner_url = models.URLField(
        blank=True,
        help_text=_("Banner for national holidays (e.g., Youth Day image for ZA)")
    )
    holiday_date = models.DateField(
        blank=True,
        null=True,
        help_text=_("Primary national holiday date (e.g., 16 June for ZA)")
    )
    cultural_note = models.TextField(
        blank=True,
        help_text=_("Brief note on cultural elements (e.g., 'Celebrate African Unity!')")
    )

    # Language tie-in
    default_language = models.ForeignKey(
        Language,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text=_("Recommended default language for this country")
    )

    is_default = models.BooleanField(
        default=False,
        help_text=_("Use this as fallback when no country is detected")
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'localization_country_overrides'
        verbose_name = _("Country Override")
        verbose_name_plural = _("Country Overrides")

    def __str__(self):
        return f"Override for {self.country.name}"

    def save(self, *args, **kwargs):
        if self.is_default:
            CountryOverride.objects.filter(is_default=True).exclude(id=self.id).update(is_default=False)
        super().save(*args, **kwargs)

    @classmethod
    def get_current(cls, country_code):
        """Helper: Get override for given country code (fallback to default)"""
        country = Country.objects.filter(code=country_code.upper()).first()
        if country:
            override = cls.objects.filter(country=country).first()
            if override:
                return override

        # Fallback to default override (if any)
        return cls.objects.filter(is_default=True).first()


class Translation(models.Model):
    """
    Key-value translations for strings, per language.
    e.g., key: 'welcome_message' → value: 'Sawubona!' (Zulu)
    """
    key = models.CharField(max_length=191, help_text=_("Unique key, e.g., 'welcome_message'"))
    language = models.ForeignKey(Language, on_delete=models.CASCADE, related_name='translations')
    value = models.TextField(help_text=_("Translated text, supports placeholders"))
    description = models.TextField(blank=True, help_text=_("Context for translators"))

    class Meta:
        db_table = 'localization_translations'
        verbose_name = _("Translation")
        verbose_name_plural = _("Translations")
        unique_together = ('key', 'language')

    def __str__(self):
        return f"{self.key} ({self.language.code})"


# ============================================================================
# ENHANCED MODELS FOR AFRICAN LOCALIZATION & HOLIDAY AWARENESS
# ============================================================================


class AfricanCountryProfile(models.Model):
    """
    Extended profile for African countries with cultural and linguistic data.

    Includes:
    - Native languages (pre-colonial)
    - Colonial languages
    - Time zones
    - Cultural notes
    """

    country = models.OneToOneField(
        Country,
        on_delete=models.CASCADE,
        related_name='african_profile',
        help_text=_("Link to country")
    )

    # Languages
    native_languages = models.ManyToManyField(
        Language,
        related_name='native_countries',
        help_text=_("Indigenous/pre-colonial languages (e.g., Swahili, Yoruba, Zulu)")
    )
    colonial_language = models.ForeignKey(
        Language,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='colonial_countries',
        help_text=_("Primary colonial/international language (English, French, Portuguese, etc.)")
    )

    # Geographic & Cultural Info
    region = models.CharField(
        max_length=50,
        choices=[
            ('north', 'North Africa'),
            ('west', 'West Africa'),
            ('east', 'East Africa'),
            ('central', 'Central Africa'),
            ('southern', 'Southern Africa'),
        ],
        help_text=_("African region")
    )
    timezone = models.CharField(
        max_length=50,
        default='Africa/Johannesburg',
        help_text=_("Primary timezone (e.g., 'Africa/Nairobi', 'Africa/Lagos')")
    )

    # Cultural Notes
    cultural_values = models.TextField(
        blank=True,
        help_text=_("Key cultural values (e.g., 'Ubuntu', 'Harambee', 'Sankofa')")
    )

    # Dominant Religions
    dominant_religions = models.JSONField(
        default=list,
        blank=True,
        help_text=_("List of major religions (e.g., ['Christianity', 'Islam', 'Traditional'])")
    )

    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'african_country_profiles'
        verbose_name = _("African Country Profile")
        verbose_name_plural = _("African Country Profiles")
        ordering = ['country__name']

    def __str__(self):
        return f"{self.country.name} Profile"


class PublicHoliday(models.Model):
    """
    Public holidays for African countries (national, religious, cultural).

    Supports:
    - Fixed date holidays (e.g., Independence Day)
    - Variable date holidays (e.g., Easter, Eid)
    - Multi-day holidays
    """

    HOLIDAY_TYPE_CHOICES = [
        ('national', 'National Holiday'),
        ('religious_christian', 'Christian Holiday'),
        ('religious_muslim', 'Muslim Holiday'),
        ('religious_jewish', 'Jewish Holiday'),
        ('religious_traditional', 'Traditional African Religion'),
        ('cultural', 'Cultural Celebration'),
        ('historical', 'Historical Commemoration'),
        ('seasonal', 'Seasonal Festival'),
    ]

    country = models.ForeignKey(
        Country,
        on_delete=models.CASCADE,
        related_name='holidays',
        help_text=_("Country this holiday belongs to")
    )

    name = models.CharField(
        max_length=200,
        help_text=_("Holiday name in English (e.g., 'Eid al-Fitr', 'Christmas Day')")
    )
    native_name = models.CharField(
        max_length=200,
        blank=True,
        help_text=_("Holiday name in native language")
    )

    holiday_type = models.CharField(
        max_length=50,
        choices=HOLIDAY_TYPE_CHOICES,
        help_text=_("Type of holiday")
    )

    # Date Information
    is_fixed_date = models.BooleanField(
        default=True,
        help_text=_("True for fixed dates (e.g., Jan 1), False for lunar/variable dates (e.g., Eid)")
    )
    month = models.IntegerField(
        null=True,
        blank=True,
        choices=[(i, i) for i in range(1, 13)],
        help_text=_("Month (1-12) for fixed date holidays")
    )
    day = models.IntegerField(
        null=True,
        blank=True,
        choices=[(i, i) for i in range(1, 32)],
        help_text=_("Day (1-31) for fixed date holidays")
    )

    # For variable date holidays (lunar, moveable feasts)
    year_dates = models.JSONField(
        default=dict,
        blank=True,
        help_text=_("Variable dates by year: {'2024': '2024-04-10', '2025': '2025-03-30', ...}")
    )

    # Multi-day holidays
    duration_days = models.IntegerField(
        default=1,
        help_text=_("Number of days for this holiday (e.g., 2 for Eid)")
    )

    # Metadata
    description = models.TextField(
        blank=True,
        help_text=_("Description and significance of this holiday")
    )
    is_public_holiday = models.BooleanField(
        default=True,
        help_text=_("Is this an official public holiday (banks/schools closed)?")
    )
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'public_holidays'
        verbose_name = _("Public Holiday")
        verbose_name_plural = _("Public Holidays")
        ordering = ['country__name', 'month', 'day']
        indexes = [
            models.Index(fields=['country', 'month', 'day']),
            models.Index(fields=['country', 'holiday_type']),
        ]

    def __str__(self):
        return f"{self.country.code}: {self.name}"

    def get_date_for_year(self, year):
        """Get the actual date for this holiday in a given year"""
        from datetime import date

        if self.is_fixed_date and self.month and self.day:
            try:
                return date(year, self.month, self.day)
            except ValueError:
                return None
        else:
            # Variable date - check year_dates JSON
            date_str = self.year_dates.get(str(year))
            if date_str:
                from datetime import datetime
                return datetime.strptime(date_str, '%Y-%m-%d').date()

        return None

    def is_today(self):
        """Check if this holiday is today"""
        from datetime import date
        today = date.today()
        holiday_date = self.get_date_for_year(today.year)

        if not holiday_date:
            return False

        # Check if today falls within the holiday duration
        from datetime import timedelta
        for day_offset in range(self.duration_days):
            if holiday_date + timedelta(days=day_offset) == today:
                return True

        return False


class LocalizedGreeting(models.Model):
    """
    Culturally appropriate greetings for splash screen.

    Includes:
    - Native language greeting
    - International language greeting
    - Time-of-day variations (morning, afternoon, evening)
    - Holiday-specific greetings
    """

    TIME_OF_DAY_CHOICES = [
        ('morning', 'Morning (00:00 - 11:59)'),
        ('afternoon', 'Afternoon (12:00 - 17:59)'),
        ('evening', 'Evening (18:00 - 23:59)'),
        ('any', 'Any time of day'),
    ]

    country = models.ForeignKey(
        Country,
        on_delete=models.CASCADE,
        related_name='greetings',
        help_text=_("Country this greeting is for")
    )

    # Greeting Text
    native_greeting = models.CharField(
        max_length=200,
        help_text=_("Greeting in native/indigenous language (e.g., 'Jambo', 'Sawubona', 'Snnuu')")
    )
    native_language = models.ForeignKey(
        Language,
        on_delete=models.SET_NULL,
        null=True,
        related_name='native_greetings',
        help_text=_("Which native language this greeting is in")
    )

    international_greeting = models.CharField(
        max_length=200,
        help_text=_("Greeting in international language (e.g., 'Hello', 'Bonjour', 'Olá')")
    )
    international_language = models.ForeignKey(
        Language,
        on_delete=models.SET_NULL,
        null=True,
        related_name='international_greetings',
        help_text=_("International language (English, French, Portuguese, etc.)")
    )

    # Welcome Message
    welcome_message = models.TextField(
        help_text=_("Full welcome message combining both languages")
    )

    # Context
    time_of_day = models.CharField(
        max_length=20,
        choices=TIME_OF_DAY_CHOICES,
        default='any',
        help_text=_("When to show this greeting")
    )

    # Holiday Association
    holiday = models.ForeignKey(
        PublicHoliday,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='greetings',
        help_text=_("Link to specific holiday (leave blank for general greeting)")
    )

    # Priority
    priority = models.IntegerField(
        default=0,
        help_text=_("Higher priority greetings are shown first (holiday greetings should have high priority)")
    )

    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'localized_greetings'
        verbose_name = _("Localized Greeting")
        verbose_name_plural = _("Localized Greetings")
        ordering = ['-priority', 'country__name']
        indexes = [
            models.Index(fields=['country', 'time_of_day']),
            models.Index(fields=['country', 'holiday']),
            models.Index(fields=['country', '-priority']),
        ]

    def __str__(self):
        holiday_suffix = f" - {self.holiday.name}" if self.holiday else ""
        return f"{self.country.code}: {self.native_greeting}{holiday_suffix}"

    def is_applicable_now(self):
        """Check if this greeting should be shown right now"""
        from datetime import datetime
        import pytz

        # Check if active
        if not self.is_active:
            return False

        # Check time of day
        if self.time_of_day != 'any':
            # Get country timezone
            try:
                profile = self.country.african_profile
                tz = pytz.timezone(profile.timezone)
                current_time = datetime.now(tz)
                current_hour = current_time.hour

                if self.time_of_day == 'morning' and not (0 <= current_hour < 12):
                    return False
                elif self.time_of_day == 'afternoon' and not (12 <= current_hour < 18):
                    return False
                elif self.time_of_day == 'evening' and not (18 <= current_hour < 24):
                    return False
            except:
                pass  # If timezone fails, ignore time check

        # Check holiday
        if self.holiday:
            return self.holiday.is_today()

        return True


class HolidayMessage(models.Model):
    """
    Special messages for holidays (congratulations, reflections, etc.).

    Used in addition to greetings to show contextual information.
    """

    holiday = models.ForeignKey(
        PublicHoliday,
        on_delete=models.CASCADE,
        related_name='messages',
        help_text=_("Holiday this message is for")
    )

    message = models.TextField(
        help_text=_("Message to display (can include HTML)")
    )
    native_language_message = models.TextField(
        blank=True,
        help_text=_("Message in native language (optional)")
    )

    # Display Settings
    show_banner = models.BooleanField(
        default=True,
        help_text=_("Show as banner/alert?")
    )
    banner_color = models.CharField(
        max_length=7,
        default='#4CAF50',
        help_text=_("Banner background color (hex code)")
    )
    banner_icon = models.CharField(
        max_length=50,
        blank=True,
        help_text=_("Icon name (e.g., 'celebration', 'mosque', 'church')")
    )

    # Timing
    show_days_before = models.IntegerField(
        default=0,
        help_text=_("Start showing this many days before the holiday")
    )
    show_days_after = models.IntegerField(
        default=0,
        help_text=_("Keep showing this many days after the holiday")
    )

    # Metadata
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_holiday_messages',
        help_text=_("Localization admin who created this")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'holiday_messages'
        verbose_name = _("Holiday Message")
        verbose_name_plural = _("Holiday Messages")
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.holiday.name} - Message"

    def is_active_now(self):
        """Check if this message should be shown right now"""
        from datetime import date, timedelta

        if not self.is_active:
            return False

        today = date.today()
        holiday_date = self.holiday.get_date_for_year(today.year)

        if not holiday_date:
            return False

        # Check if within display window
        start_date = holiday_date - timedelta(days=self.show_days_before)
        end_date = holiday_date + timedelta(days=self.holiday.duration_days - 1 + self.show_days_after)

        return start_date <= today <= end_date


# ============================================================================
# LOCALIZED PROMOTIONS & ANNOUNCEMENTS
# ============================================================================


class LocalizedPromotion(models.Model):
    """
    Country-specific promotions (e.g., discounts, offers, campaigns).

    Examples:
    - Kenya only: "50% off on AI courses this month!"
    - Nigeria only: "Free certification for first 100 students"
    - South Africa: "Ubuntu Learning Month - Special offers"
    """

    PROMOTION_TYPE_CHOICES = [
        ('discount', 'Discount/Sale'),
        ('free_course', 'Free Course'),
        ('bundle', 'Bundle Offer'),
        ('limited_time', 'Limited Time Offer'),
        ('seasonal', 'Seasonal Campaign'),
        ('partnership', 'Partnership Offer'),
        ('referral', 'Referral Program'),
        ('other', 'Other'),
    ]

    # Targeting
    countries = models.ManyToManyField(
        Country,
        related_name='promotions',
        help_text=_("Countries where this promotion is visible")
    )

    # Content
    title = models.CharField(
        max_length=200,
        help_text=_("Promotion title (e.g., '50% Off AI Courses')")
    )
    native_title = models.CharField(
        max_length=200,
        blank=True,
        help_text=_("Title in native language")
    )

    description = models.TextField(
        help_text=_("Promotion description and details")
    )
    native_description = models.TextField(
        blank=True,
        help_text=_("Description in native language")
    )

    promotion_type = models.CharField(
        max_length=50,
        choices=PROMOTION_TYPE_CHOICES,
        default='discount'
    )

    # Visual
    image = models.ImageField(
        upload_to='promotions/',
        blank=True,
        null=True,
        help_text=_("Upload promotion banner image")
    )
    image_url = models.URLField(
        blank=True,
        help_text=_("Or provide external image URL")
    )
    background_color = models.CharField(
        max_length=7,
        default='#FF5722',
        help_text=_("Banner background color (hex code)")
    )
    text_color = models.CharField(
        max_length=7,
        default='#FFFFFF',
        help_text=_("Text color (hex code)")
    )
    icon = models.CharField(
        max_length=50,
        blank=True,
        help_text=_("Icon/emoji for promotion (e.g., '🎉', '💰', '🎓')")
    )

    # Call to Action
    cta_text = models.CharField(
        max_length=100,
        default='Learn More',
        help_text=_("Call-to-action button text")
    )
    cta_url = models.URLField(
        blank=True,
        help_text=_("Link when user clicks the promotion")
    )

    # Scheduling
    start_date = models.DateField(
        help_text=_("Promotion starts on this date")
    )
    end_date = models.DateField(
        help_text=_("Promotion ends on this date")
    )

    # Display Settings
    priority = models.IntegerField(
        default=0,
        help_text=_("Higher priority promotions show first (0-100)")
    )
    show_on_splash = models.BooleanField(
        default=False,
        help_text=_("Show on splash screen")
    )
    show_on_home = models.BooleanField(
        default=True,
        help_text=_("Show on home page")
    )
    show_on_onboarding = models.BooleanField(
        default=True,
        help_text=_("Show during onboarding")
    )

    # Metadata
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_promotions'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'localized_promotions'
        verbose_name = _("Localized Promotion")
        verbose_name_plural = _("Localized Promotions")
        ordering = ['-priority', '-start_date']
        indexes = [
            models.Index(fields=['start_date', 'end_date']),
            models.Index(fields=['-priority']),
        ]

    def __str__(self):
        countries_str = ", ".join([c.code for c in self.countries.all()[:3]])
        if self.countries.count() > 3:
            countries_str += f" (+{self.countries.count() - 3})"
        return f"{self.title} ({countries_str})"

    def is_active_now(self):
        """Check if promotion should be shown right now"""
        from datetime import date

        if not self.is_active:
            return False

        today = date.today()
        return self.start_date <= today <= self.end_date

    def days_remaining(self):
        """Number of days until promotion ends"""
        from datetime import date

        if not self.is_active_now():
            return 0

        today = date.today()
        return (self.end_date - today).days


class LocalizedAnnouncement(models.Model):
    """
    Country-specific announcements (news, updates, alerts).

    Examples:
    - Kenya: "New Swahili courses now available!"
    - Nigeria: "Partnership with Nigerian universities announced"
    - All countries: "Platform maintenance scheduled"
    """

    ANNOUNCEMENT_TYPE_CHOICES = [
        ('info', 'Information'),
        ('warning', 'Warning'),
        ('success', 'Success/Good News'),
        ('update', 'Platform Update'),
        ('maintenance', 'Maintenance'),
        ('partnership', 'Partnership Announcement'),
        ('new_feature', 'New Feature'),
        ('event', 'Event Announcement'),
    ]

    # Targeting
    countries = models.ManyToManyField(
        Country,
        related_name='announcements',
        blank=True,
        help_text=_("Countries where visible (leave empty for all countries)")
    )

    # Content
    title = models.CharField(
        max_length=200,
        help_text=_("Announcement title")
    )
    native_title = models.CharField(
        max_length=200,
        blank=True,
        help_text=_("Title in native language")
    )

    message = models.TextField(
        help_text=_("Announcement message")
    )
    native_message = models.TextField(
        blank=True,
        help_text=_("Message in native language")
    )

    announcement_type = models.CharField(
        max_length=50,
        choices=ANNOUNCEMENT_TYPE_CHOICES,
        default='info'
    )

    # Visual
    image = models.ImageField(
        upload_to='announcements/',
        blank=True,
        null=True,
        help_text=_("Upload announcement banner image")
    )
    icon = models.CharField(
        max_length=50,
        blank=True,
        help_text=_("Icon/emoji (e.g., 'ℹ️', '⚠️', '✅', '📢')")
    )
    background_color = models.CharField(
        max_length=7,
        default='#2196F3',
        help_text=_("Background color (hex code)")
    )
    text_color = models.CharField(
        max_length=7,
        default='#FFFFFF',
        help_text=_("Text color (hex code)")
    )

    # Action
    action_text = models.CharField(
        max_length=100,
        blank=True,
        help_text=_("Optional action button text (e.g., 'Learn More', 'View Details')")
    )
    action_url = models.URLField(
        blank=True,
        help_text=_("Optional link for action button")
    )

    # Scheduling
    start_date = models.DateField(
        help_text=_("Show announcement starting from this date")
    )
    end_date = models.DateField(
        null=True,
        blank=True,
        help_text=_("Stop showing after this date (leave empty for indefinite)")
    )

    # Display Settings
    priority = models.IntegerField(
        default=0,
        help_text=_("Higher priority announcements show first (0-100)")
    )
    show_on_splash = models.BooleanField(
        default=False,
        help_text=_("Show on splash screen")
    )
    show_on_onboarding = models.BooleanField(
        default=True,
        help_text=_("Show during onboarding (pop-up)")
    )
    show_on_home = models.BooleanField(
        default=True,
        help_text=_("Show on home page")
    )
    is_dismissible = models.BooleanField(
        default=True,
        help_text=_("Can user dismiss this announcement?")
    )
    require_acknowledgment = models.BooleanField(
        default=False,
        help_text=_("Require user to acknowledge before dismissing")
    )

    # Metadata
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_announcements'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'localized_announcements'
        verbose_name = _("Localized Announcement")
        verbose_name_plural = _("Localized Announcements")
        ordering = ['-priority', '-start_date']
        indexes = [
            models.Index(fields=['start_date', 'end_date']),
            models.Index(fields=['-priority']),
        ]

    def __str__(self):
        if self.countries.count() == 0:
            countries_str = "All countries"
        else:
            countries_str = ", ".join([c.code for c in self.countries.all()[:3]])
            if self.countries.count() > 3:
                countries_str += f" (+{self.countries.count() - 3})"
        return f"{self.title} ({countries_str})"

    def is_active_now(self):
        """Check if announcement should be shown right now"""
        from datetime import date

        if not self.is_active:
            return False

        today = date.today()

        # Check start date
        if today < self.start_date:
            return False

        # Check end date (if set)
        if self.end_date and today > self.end_date:
            return False

        return True

    def is_global(self):
        """Check if this announcement is for all countries"""
        return self.countries.count() == 0