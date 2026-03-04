# apps/learnerships/models.py
from django.db import models
from django.utils import timezone
from apps.users.models import User

# -----------------------------------
# Learnership Programme & Phases
# -----------------------------------

class LearnershipProgramme(models.Model):
    title = models.CharField(max_length=255)
    role = models.CharField(max_length=255, blank=True)
    slug = models.SlugField(unique=True, null=True, blank=True)
    specialization = models.CharField(max_length=255, blank=True)
    nqf_level = models.CharField(max_length=50, blank=True)
    duration_months = models.PositiveIntegerField(default=12)
    duration_weeks = models.PositiveIntegerField(blank=True, null=True)
    description = models.TextField(blank=True)
    focus = models.TextField(blank=True)
    prerequisites = models.TextField(blank=True)
    entry_requirements = models.TextField(blank=True)
    career_outcomes = models.TextField(blank=True)
    target_audience = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, default='open')
    max_participants = models.PositiveIntegerField(default=35)
    current_participants = models.PositiveIntegerField(default=0)
    enrollment_deadline = models.DateField(null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    provider = models.CharField(max_length=255, default='Hosi Academy')
    accreditation_body = models.CharField(max_length=255, blank=True)
    certificate = models.CharField(max_length=255, blank=True)
    delivery_mode = models.CharField(max_length=20, default='hybrid')
    location = models.CharField(max_length=255, blank=True)
    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    stipend_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default='ZAR')
    is_funded = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    active = models.BooleanField(default=True)
    image_url = models.URLField(blank=True, null=True)
    skills = models.JSONField(default=list, blank=True)
    modules = models.JSONField(default=list, blank=True)
    cost_usd = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    intake_frequency = models.CharField(max_length=50, blank=True)
    
    # Instructor assignment
    instructor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_learnerships',
        verbose_name="Assigned Instructor",
        help_text="The instructor assigned to teach this learnership programme"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Learnership Programme"
        verbose_name_plural = "Learnership Programmes"
        ordering = ['title']

    def __str__(self):
        return self.title


class LearnershipPhase(models.Model):
    programme = models.ForeignKey(LearnershipProgramme, on_delete=models.CASCADE, related_name='phases')
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=1)
    start_date = models.DateField()
    end_date = models.DateField()
    duration_weeks = models.PositiveIntegerField()
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['programme', 'order']
        verbose_name = "Learnership Phase"
        verbose_name_plural = "Learnership Phases"

    def __str__(self):
        return f"{self.programme.title} - {self.name}"


# -----------------------------------
# Generic Courses (can be AiCerts or other providers)
# -----------------------------------

class CourseProvider(models.Model):
    name = models.CharField(max_length=255)
    website = models.URLField(blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Course(models.Model):
    provider = models.ForeignKey(CourseProvider, on_delete=models.CASCADE, related_name="courses")
    external_id = models.CharField(max_length=255, blank=True, null=True)
    title = models.CharField(max_length=255)
    shortname = models.CharField(max_length=100, blank=True)
    summary = models.TextField(blank=True)
    category_name = models.CharField(max_length=255, blank=True)
    last_synced = models.DateTimeField(default=timezone.now)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} ({self.provider.name})"


# -----------------------------------
# Link courses to Learnership Phases
# -----------------------------------

class PhaseCourse(models.Model):
    phase = models.ForeignKey(LearnershipPhase, on_delete=models.CASCADE, related_name="courses")
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=1)  # order in the phase

    class Meta:
        unique_together = ('phase', 'course')
        ordering = ['phase', 'order']

    def __str__(self):
        return f"{self.phase.name} - {self.course.title}"


# -----------------------------------
# Enrollments
# -----------------------------------

class LearnershipEnrollment(models.Model):
    programme = models.ForeignKey(LearnershipProgramme, on_delete=models.PROTECT, related_name='enrollments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='learnership_enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('programme', 'user')

    def __str__(self):
        return f"{self.user.display_name} enrolled in {self.programme.title}"

    def get_enrolled_item(self):
        """Return the enrolled item (programme) for chat room setup"""
        return self.programme


class LearnershipSchedule(models.Model):
    enrollment = models.ForeignKey(LearnershipEnrollment, on_delete=models.CASCADE, related_name='schedules')
    phase = models.ForeignKey(LearnershipPhase, on_delete=models.PROTECT, related_name='schedules')
    start_date = models.DateField()
    end_date = models.DateField()
    country = models.ForeignKey('localization.Country', on_delete=models.SET_NULL, null=True, blank=True)
    state = models.ForeignKey('localization.State', on_delete=models.SET_NULL, null=True, blank=True)
    location = models.ForeignKey('localization.City', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="City/Location")
    venue = models.CharField(max_length=200, default='TBA')
    max_participants = models.PositiveIntegerField(default=35)
    current_participants = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['start_date']

    def __str__(self):
        return f"{self.enrollment.user.display_name} - {self.phase.name}"

    @property
    def seats_remaining(self):
        return max(0, self.max_participants - self.current_participants)

    @property
    def is_full(self):
        return self.current_participants >= self.max_participants

    @property
    def duration_days(self):
        return (self.end_date - self.start_date).days + 1
