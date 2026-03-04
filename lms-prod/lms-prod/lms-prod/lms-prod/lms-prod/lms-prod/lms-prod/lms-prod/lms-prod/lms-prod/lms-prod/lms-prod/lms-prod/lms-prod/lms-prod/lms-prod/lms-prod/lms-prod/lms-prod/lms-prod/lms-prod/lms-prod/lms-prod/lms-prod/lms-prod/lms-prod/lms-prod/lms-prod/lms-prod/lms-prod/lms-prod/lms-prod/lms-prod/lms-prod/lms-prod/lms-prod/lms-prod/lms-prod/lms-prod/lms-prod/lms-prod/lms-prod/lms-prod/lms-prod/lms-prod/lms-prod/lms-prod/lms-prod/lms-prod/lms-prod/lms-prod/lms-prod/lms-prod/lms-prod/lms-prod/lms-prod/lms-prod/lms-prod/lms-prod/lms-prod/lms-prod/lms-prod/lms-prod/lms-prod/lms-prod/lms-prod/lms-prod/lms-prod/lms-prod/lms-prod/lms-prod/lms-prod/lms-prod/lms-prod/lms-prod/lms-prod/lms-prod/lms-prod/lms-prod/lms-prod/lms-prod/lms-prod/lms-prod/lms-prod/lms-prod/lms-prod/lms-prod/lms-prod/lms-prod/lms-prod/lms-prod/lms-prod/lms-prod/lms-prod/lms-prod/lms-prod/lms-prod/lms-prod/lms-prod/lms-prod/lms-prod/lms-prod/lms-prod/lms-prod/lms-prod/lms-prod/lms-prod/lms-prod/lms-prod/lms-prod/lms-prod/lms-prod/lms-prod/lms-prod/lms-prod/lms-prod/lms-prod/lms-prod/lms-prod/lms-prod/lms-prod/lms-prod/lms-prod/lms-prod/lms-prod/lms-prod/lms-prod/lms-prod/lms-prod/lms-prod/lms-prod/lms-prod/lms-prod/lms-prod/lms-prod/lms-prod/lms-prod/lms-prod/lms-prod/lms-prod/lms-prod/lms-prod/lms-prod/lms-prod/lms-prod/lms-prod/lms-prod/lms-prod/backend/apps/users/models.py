# apps/users/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Custom User model mapped directly to the existing 'users' table in hosiacademylms.
    Replaces Django's default auth_user table.
    Full compatibility with existing Infix LMS data + optional AiCerts/Moodle sync fields.
    """

    # === Core Infix LMS Fields (exact match to existing table) ===
    role_id = models.IntegerField(
        default=3,
        help_text=_("1=Admin, 2=Instructor, 3=Student")
    )
    name = models.CharField(
        max_length=191,
        blank=True,
        null=True,
        verbose_name=_("Full Name")
    )
    photo = models.CharField(max_length=191, blank=True, null=True)
    image = models.CharField(max_length=191, blank=True, null=True, verbose_name=_("Profile Image"))
    avatar = models.CharField(max_length=191, blank=True, null=True)

    mobile_verified_at = models.DateTimeField(blank=True, null=True)
    email_verified_at = models.DateTimeField(blank=True, null=True)

    notification_preference = models.CharField(max_length=191, default='mail')
    email_verify = models.CharField(max_length=191, default='0')  # '0'=unverified, '1'=verified

    # Email Verification Enhancement (Issue #5)
    email_verification_token = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text=_("Token for email verification")
    )
    email_verification_token_created_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text=_("When verification token was generated")
    )

    headline = models.CharField(max_length=191, blank=True, null=True)
    phone = models.CharField(max_length=100, blank=True, null=True)
    address = models.CharField(max_length=191, blank=True, null=True)

    # Location fields (simple text fields for LMS)
    city = models.CharField(max_length=191, blank=True, null=True)
    country = models.CharField(max_length=191, blank=True, null=True)
    zip = models.CharField(max_length=191, blank=True, null=True)
    dob = models.CharField(max_length=191, blank=True, null=True, help_text=_("Date of birth as string"))

    about = models.TextField(blank=True, null=True, verbose_name=_("About Me"))
    short_details = models.TextField(blank=True, null=True)

    # Profile Enhancement Fields
    gender = models.CharField(
        max_length=20,
        choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')],
        blank=True,
        null=True,
        help_text=_("Gender for default profile picture selection")
    )

    # Social Links
    facebook = models.CharField(max_length=191, blank=True, null=True)
    twitter = models.CharField(max_length=191, blank=True, null=True)
    linkedin = models.CharField(max_length=191, blank=True, null=True)
    instagram = models.CharField(max_length=191, blank=True, null=True)
    youtube = models.CharField(max_length=191, blank=True, null=True)

    subscribe = models.IntegerField(default=0)
    provider = models.CharField(max_length=191, blank=True, null=True, help_text=_("OAuth provider: google, facebook, etc."))
    provider_id = models.CharField(max_length=191, blank=True, null=True)

    # Language (from Infix)
    language_id = models.CharField(max_length=191, default='19')
    language_code = models.CharField(max_length=191, default='en')
    language_name = models.CharField(max_length=191, default='English')

    # Financial / Instructor
    balance = models.FloatField(default=0.0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name=_("Hourly Rate"))
    currency_id = models.IntegerField(default=112)
    special_commission = models.IntegerField(default=1)

    payout = models.CharField(max_length=191, default='PayPal')
    payout_icon = models.CharField(max_length=191, default='public/uploads/payout/pay_1.png')
    payout_email = models.CharField(max_length=191, default='demo@paypal.com')

    # Zoom
    zoom_api_key_of_user = models.CharField(max_length=191, blank=True, null=True)
    zoom_api_serect_of_user = models.CharField(max_length=191, blank=True, null=True)  # typo preserved

    remember_token = models.CharField(max_length=100, blank=True, null=True)

    # Bank Details (Instructor Payouts)
    bank_name = models.CharField(max_length=191, blank=True, null=True)
    branch_name = models.CharField(max_length=191, blank=True, null=True)
    bank_account_number = models.CharField(max_length=191, blank=True, null=True)
    account_holder_name = models.CharField(max_length=191, blank=True, null=True)
    bank_type = models.CharField(max_length=191, blank=True, null=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    # === Optional: AiCerts / Moodle Sync Fields ===
    # These are preserved for future or ongoing sync with AiCerts (Moodle-based)
    fullname = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("Full Name (AiCerts)"))
    phone1 = models.CharField(max_length=20, blank=True, null=True, verbose_name=_("Phone 1"))
    phone2 = models.CharField(max_length=20, blank=True, null=True, verbose_name=_("Phone 2"))
    department = models.CharField(max_length=255, blank=True, null=True)
    institution = models.CharField(max_length=255, blank=True, null=True)
    idnumber = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("ID Number"))
    interests = models.TextField(blank=True, null=True)
    firstaccess = models.PositiveIntegerField(blank=True, null=True, help_text=_("Unix timestamp"))
    lastaccess = models.PositiveIntegerField(blank=True, null=True, help_text=_("Unix timestamp"))
    auth = models.CharField(max_length=255, default='manual')
    suspended = models.BooleanField(default=False)
    confirmed = models.BooleanField(default=True)
    lang = models.CharField(max_length=30, default='en')
    theme = models.CharField(max_length=50, blank=True, null=True)
    timezone = models.CharField(max_length=100, default='UTC')
    mailformat = models.PositiveSmallIntegerField(default=1)
    description = models.TextField(blank=True, null=True)
    descriptionformat = models.PositiveSmallIntegerField(default=1)
    profileimageurlsmall = models.URLField(max_length=255, blank=True, null=True)
    profileimageurl = models.URLField(max_length=255, blank=True, null=True)
    partner_id = models.PositiveIntegerField(blank=True, null=True)
    source = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("Source: sso, aicerts, etc."))

    # === AICERTs Partnership Integration Fields ===
    aicerts_user_id = models.PositiveIntegerField(
        blank=True,
        null=True,
        unique=True,
        help_text=_("User ID on AICERTs LMS (learn.aicerts.io)")
    )
    aicerts_synced_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text=_("Last time user data was synced with AICERTs")
    )
    is_aicerts_instructor = models.BooleanField(
        default=False,
        help_text=_("Is this user a registered AICERTs instructor?")
    )
    aicerts_instructor_courses = models.ManyToManyField(
        'aicerts_courses.AiCertsCourse',
        blank=True,
        related_name='designated_instructors',
        help_text=_("Courses this instructor is designated to teach on AICERTs")
    )

    class Meta:
        db_table = 'users'
        verbose_name = _("User")
        verbose_name_plural = _("Users")
        ordering = ['-date_joined']

    def __str__(self):
        return self.name or self.get_full_name() or self.username or self.email

    def get_full_name(self):
        return self.name.strip() if self.name else super().get_full_name()

    # Helper properties for common use
    @property
    def display_name(self):
        return self.name or self.username or self.email

    @property
    def is_instructor(self):
        return self.role_id == 2

    @property
    def is_student(self):
        return self.role_id == 3

    @property
    def is_admin(self):
        return self.role_id == 1 or self.is_superuser

    @property
    def location_string(self):
        """Returns formatted location string for display"""
        parts = []
        if self.city:
            parts.append(self.city)
        if self.country:
            parts.append(self.country)
        return ", ".join(parts) if parts else None

    def generate_verification_token(self):
        """Generate and store email verification token"""
        import secrets
        from django.utils import timezone

        self.email_verification_token = secrets.token_urlsafe(32)
        self.email_verification_token_created_at = timezone.now()
        self.email_verify = '0'
        self.save(update_fields=['email_verification_token', 'email_verification_token_created_at', 'email_verify'])
        return self.email_verification_token

    def verify_email(self):
        """Mark email as verified"""
        from django.utils import timezone

        self.email_verified_at = timezone.now()
        self.email_verify = '1'
        self.email_verification_token = None
        self.email_verification_token_created_at = None
        self.save(update_fields=['email_verified_at', 'email_verify', 'email_verification_token', 'email_verification_token_created_at'])

    def is_verification_token_valid(self):
        """Check if verification token is still valid (within expiry time)"""
        from django.utils import timezone
        from datetime import timedelta
        from django.conf import settings

        if not self.email_verification_token_created_at:
            return False

        expiry_hours = settings.EMAIL_VERIFICATION_TOKEN_EXPIRY_HOURS
        expiry_time = self.email_verification_token_created_at + timedelta(hours=expiry_hours)
        return timezone.now() < expiry_time

    def is_synced_with_aicerts(self):
        """Check if user has been synced with AICERTs LMS"""
        return self.aicerts_user_id is not None

    def can_instruct_aicerts_course(self, course):
        """
        Check if this user can instruct a specific AICERTs course.

        Args:
            course: AiCertsCourse instance

        Returns:
            bool: True if user is authorized to instruct this course
        """
        if not self.is_aicerts_instructor:
            return False
        return self.aicerts_instructor_courses.filter(id=course.id).exists()

    def get_profile_picture_url(self, request=None):
        """
        Get profile picture URL with fallback to default based on gender.
        Priority: image > photo > avatar > profileimageurl > default
        Returns ABSOLUTE URL for frontend consumption
        """
        import random
        from django.conf import settings

        # Helper to build absolute URL
        def build_absolute_url(path):
            if path.startswith('http'):
                return path
            # Build absolute URL with protocol and domain
            if request:
                return request.build_absolute_uri(f"{settings.MEDIA_URL}{path}")
            # Fallback for when request is not available
            return f"http://localhost:8000{settings.MEDIA_URL}{path}"

        # Check for uploaded/assigned images
        if self.image:
            # If already a full URL
            if self.image.startswith('http'):
                return self.image
            # Build absolute URL
            return build_absolute_url(self.image)

        if self.photo:
            if self.photo.startswith('http'):
                return self.photo
            return build_absolute_url(self.photo)

        if self.avatar:
            if self.avatar.startswith('http'):
                return self.avatar
            return build_absolute_url(self.avatar)

        if self.profileimageurl:
            if self.profileimageurl.startswith('http'):
                return self.profileimageurl
            return build_absolute_url(self.profileimageurl)

        # Fallback to gender-based default
        default_path = None
        if self.gender == 'female':
            # Random female default (sl1-sl6)
            img_num = random.randint(1, 6)
            default_path = f"profiles/defaults/sl{img_num}.jpeg"
        elif self.gender == 'male':
            # Random male default (sm1-sm4)
            img_num = random.randint(1, 4)
            default_path = f"profiles/defaults/sm{img_num}.jpeg"
        else:
            # Random any default
            gender_choice = random.choice(['sl', 'sm'])
            if gender_choice == 'sl':
                img_num = random.randint(1, 6)
            else:
                img_num = random.randint(1, 4)
            default_path = f"profiles/defaults/{gender_choice}{img_num}.jpeg"

        return build_absolute_url(default_path) if default_path else None


# ===========================
# Provider-Agnostic Authentication Models
# ===========================

class AuthenticationProvider(models.Model):
    """
    Provider-agnostic authentication configuration.
    Supports multiple authentication methods: SAML, OAuth, LDAP, local, AICerts SSO, etc.
    """
    PROVIDER_TYPE_CHOICES = [
        ('saml', 'SAML'),
        ('oauth', 'OAuth'),
        ('ldap', 'LDAP'),
        ('local', 'Local Authentication'),
        ('aicerts_sso', 'AICerts SSO'),
        ('moodle_sso', 'Moodle SSO'),
        ('custom', 'Custom'),
    ]

    provider_type = models.CharField(
        max_length=50,
        choices=PROVIDER_TYPE_CHOICES,
        help_text=_("Authentication method type")
    )
    provider_name = models.CharField(
        max_length=255,
        help_text=_("Display name (e.g., 'AICerts', 'CompTIA', 'AWS')")
    )
    config = models.JSONField(
        default=dict,
        blank=True,
        help_text=_("Provider-specific configuration (wstoken, secret, endpoints, etc.)")
    )
    is_default = models.BooleanField(
        default=False,
        help_text=_("Set as default authentication provider")
    )
    auto_provision = models.BooleanField(
        default=True,
        help_text=_("Enable Just-In-Time (JIT) user provisioning")
    )
    position = models.IntegerField(
        default=0,
        help_text=_("Display order in login UI")
    )
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['position', 'provider_name']
        verbose_name = _("Authentication Provider")
        verbose_name_plural = _("Authentication Providers")
        indexes = [
            models.Index(fields=['provider_type', 'active']),
        ]

    def __str__(self):
        return f"{self.provider_name} ({self.get_provider_type_display()})"





class UserIdentity(models.Model):
    """
    Links users to authentication providers.
    One user can authenticate via multiple providers (e.g., AICerts SSO + Google OAuth).
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='identities'
    )
    provider = models.ForeignKey(
        AuthenticationProvider,
        on_delete=models.CASCADE,
        related_name='user_identities'
    )
    external_user_id = models.CharField(
        max_length=255,
        help_text=_("User ID from the external provider")
    )
    login_identifier = models.CharField(
        max_length=255,
        help_text=_("Email or username used for authentication")
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text=_("Provider-specific user metadata")
    )
    last_authenticated_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_("Last successful authentication via this provider")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [('provider', 'external_user_id')]
        verbose_name = _("User Identity")
        verbose_name_plural = _("User Identities")
        indexes = [
            models.Index(fields=['user', 'provider']),
            models.Index(fields=['login_identifier']),
            models.Index(fields=['external_user_id']),
        ]

    def __str__(self):
        return f"{self.user.username} via {self.provider.provider_name}"


# ===========================
# Enrollment & Profile Enhancement Models
# ===========================

class CourseProviderEnrollment(models.Model):
    """
    Tracks enrollments in specific courses or programmes offered by providers.
    Links local users to external course/programme IDs.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='course_provider_enrollments'
    )
    provider = models.ForeignKey(
        'learnerships.CourseProvider',
        on_delete=models.CASCADE,
        related_name='provider_enrollments'
    )
    learnership_programme = models.ForeignKey(
        'learnerships.LearnershipProgramme',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='programme_enrollments'
    )
    course = models.ForeignKey(
        'learnerships.Course',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='course_enrollments'
    )
    status = models.CharField(
        max_length=50,
        default='pending',
        help_text=_("Enrollment status (pending, active, completed, cancelled)")
    )
    programme_type = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text=_("e.g., 'learnership', 'masterclass', 'short_course'")
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'course_provider_enrollments'
        verbose_name = _("Course Provider Enrollment")
        verbose_name_plural = _("Course Provider Enrollments")
        ordering = ['-enrolled_at']

    def __str__(self):
        target = self.course or self.learnership_programme
        return f"{self.user.username} - {target.title if target else 'No target'}"


class CustomProfileField(models.Model):
    """
    Defines custom fields that can be associated with a user or provider.
    Used for partner-specific enrollment data (e.g., ID number for CompTIA).
    """
    provider = models.ForeignKey(
        'learnerships.CourseProvider',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='custom_fields'
    )
    field_label = models.CharField(max_length=255)
    field_name = models.CharField(max_length=100, help_text=_("Slug-style name (e.g., 'id_number')"))
    field_type = models.CharField(
        max_length=50,
        default='text',
        help_text=_("text, number, date, select")
    )
    is_required = models.BooleanField(default=False)
    display_order = models.IntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        db_table = 'custom_profile_fields'
        verbose_name = _("Custom Profile Field")
        verbose_name_plural = _("Custom Profile Fields")
        ordering = ['display_order', 'field_label']

    def __str__(self):
        return f"{self.field_label} ({self.provider.name if self.provider else 'Global'})"


class UserCustomProfileValue(models.Model):
    """
    Stores the actual value of a custom profile field for a specific user.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='custom_profile_values'
    )
    field = models.ForeignKey(
        CustomProfileField,
        on_delete=models.CASCADE,
        related_name='user_values'
    )
    field_value = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_custom_profile_values'
        verbose_name = _("User Custom Profile Value")
        verbose_name_plural = _("User Custom Profile Values")
        unique_together = ['user', 'field']

    def __str__(self):
        return f"{self.user.username} - {self.field.field_label}: {self.field_value}"