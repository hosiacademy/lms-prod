from django.db import models
from django.utils import timezone
from apps.aicerts_courses.models import AiCertsCourse as RawCourse


class Industry(models.Model):
    """
    Industry vertical (e.g. Banking, Healthcare, Mining).
    Used to group AICERTS courses for frontend filtering.
    """
    name = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = "Industries"

    def __str__(self):
        return self.name


class AiCertsCourse(models.Model):
    """
    Hosi Academy managed course, backed by a synced AICERTS raw course.
    Only courses marked is_offered=True are visible publicly.
    """

    # --------------------
    # Relations
    # --------------------
    industry = models.ForeignKey(
        Industry,
        on_delete=models.CASCADE,
        related_name='courses'
    )

    raw_course = models.ForeignKey(
        RawCourse,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='hosi_courses',
        help_text="Linked AICERTS raw synced course"
    )

    # --------------------
    # Core course data (copied from raw course)
    # --------------------
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    categories = models.CharField(max_length=255, blank=True)

    course_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="External AICERTS course ID"
    )
    lms_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="AICERTS LMS course ID"
    )

    certificate_badge_url = models.URLField(blank=True)
    feature_image_url = models.URLField(blank=True)

    # --------------------
    # Hosi Academy controls
    # --------------------
    is_offered = models.BooleanField(
        default=False,
        help_text="If unchecked, course is hidden from frontend & API"
    )

    active = models.BooleanField(
        default=True,
        help_text="If checked, training is currently running and available for enrollment"
    )

    duration_days = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Duration in days"
    )

    offering_start = models.DateField(null=True, blank=True)
    offering_end = models.DateField(null=True, blank=True)

    our_price_usd = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    # --------------------
    # Location (Admin dropdowns via GeoNames)
    # --------------------
    country = models.CharField(
        max_length=2,
        blank=True,
        help_text="ISO country code (e.g. ZA, US)"
    )
    city = models.CharField(max_length=100, blank=True)
    venue = models.CharField(max_length=255, blank=True)

    # --------------------
    # Sync & audit
    # --------------------
    last_synced = models.DateTimeField(
        default=timezone.now,
        help_text="Last time data was synced from raw AICERTS course"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['title']
        verbose_name = "AICERTS Course (Hosi Managed)"

    def __str__(self):
        return self.title

    # --------------------
    # Display helpers (used by admin & serializers)
    # --------------------
    @property
    def duration_display(self):
        return f"{self.duration_days} days" if self.duration_days else None

    @property
    def offering_period_display(self):
        if self.offering_start and self.offering_end:
            return f"{self.offering_start} → {self.offering_end}"
        return None

    @property
    def our_price_display(self):
        return f"USD {self.our_price_usd:,.2f}" if self.our_price_usd else None

    @property
    def location_display(self):
        parts = [p for p in [self.city, self.country] if p]
        if self.venue:
            parts.append(f"({self.venue})")
        return ", ".join(parts) if parts else None


class Offering(models.Model):
    """
    Commercial offering/package that groups multiple courses.
    """
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    industry = models.ForeignKey(
        Industry,
        on_delete=models.CASCADE,
        related_name='offerings'
    )

    courses = models.ManyToManyField(
        AiCertsCourse,
        related_name='offerings',
        blank=True
    )

    price_usd = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
