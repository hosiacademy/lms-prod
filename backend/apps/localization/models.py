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

    class Meta:
        db_table = 'localization_countries'
        verbose_name = _("Country")
        verbose_name_plural = _("Countries")
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class State(models.Model):
    """
    States/Provinces/Regions within countries.
    Enables cascading location selection: Country → State → City
    """
    country = models.ForeignKey(
        Country,
        on_delete=models.CASCADE,
        related_name='states',
        help_text=_("Country this state belongs to")
    )
    name = models.CharField(
        max_length=100,
        help_text=_("State/Province/Region name")
    )
    code = models.CharField(
        max_length=10,
        blank=True,
        help_text=_("Optional state code (e.g., 'GP' for Gauteng)")
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'localization_states'
        verbose_name = _("State")
        verbose_name_plural = _("States")
        ordering = ['country', 'name']
        unique_together = ('country', 'name')

    def __str__(self):
        return f"{self.name}, {self.country.code}"


class City(models.Model):
    """
    Cities/Towns within states.
    Enables full cascading: Country → State → City
    """
    state = models.ForeignKey(
        State,
        on_delete=models.CASCADE,
        related_name='cities',
        null=True,
        blank=True,
        help_text=_("State this city belongs to")
    )
    name = models.CharField(
        max_length=100,
        help_text=_("City/Town name")
    )
    is_active = models.BooleanField(default=True)
    population = models.IntegerField(
        null=True,
        blank=True,
        help_text=_("Approximate population (for sorting/prioritization)")
    )

    class Meta:
        db_table = 'localization_cities'
        verbose_name = _("City")
        verbose_name_plural = _("Cities")
        ordering = ['state', '-population', 'name']
        unique_together = ('state', 'name')

    def __str__(self):
        return f"{self.name}, {self.state.name}"

    @property
    def country(self):
        """Helper to get country directly from city"""
        return self.state.country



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