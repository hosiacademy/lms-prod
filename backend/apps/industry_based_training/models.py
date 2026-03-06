# apps/industry_based_training/models.py
from django.db import models
from django.utils import timezone

class Industry(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Industries"

class AiCertsCourse(models.Model):
    # Link to raw course (optional)
    raw_course = models.ForeignKey(
        'aicerts_courses.AiCertsCourse',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='industry_versions'
    )
    
    # Course identification
    course_id = models.CharField(max_length=50, unique=True)  # API ID
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    categories = models.CharField(max_length=500, blank=True)
    certificate_badge_url = models.URLField(blank=True)
    feature_image_url = models.URLField(blank=True)
    
    # CHANGED: Made nullable
    lms_id = models.CharField(max_length=100, blank=True, null=True)  # Moodle LMS ID - can be NULL
    
    # Pricing (set manually in admin or via sync)
    price_usd = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True,
        help_text="Course price in USD"
    )

    # Industry bucketing
    industry = models.ForeignKey(
        Industry,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='industry_courses'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_synced = models.DateTimeField(default=timezone.now)
    
    @property
    def price(self):
        """Return price_usd if set, then fall back to raw_course.price_individual."""
        if self.price_usd is not None:
            return self.price_usd
        if self.raw_course_id and self.raw_course and self.raw_course.price_individual:
            return self.raw_course.price_individual
        return None

    def __str__(self):
        return f"{self.title} ({self.industry.name if self.industry else 'No Industry'})"
    
    class Meta:
        db_table = 'industry_based_training_aicertscourse'
        ordering = ['-last_synced']

class Offering(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    industry = models.ForeignKey(Industry, on_delete=models.CASCADE, related_name='offerings')
    courses = models.ManyToManyField(AiCertsCourse, related_name='offerings')
    price_usd = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - ${self.price_usd}"