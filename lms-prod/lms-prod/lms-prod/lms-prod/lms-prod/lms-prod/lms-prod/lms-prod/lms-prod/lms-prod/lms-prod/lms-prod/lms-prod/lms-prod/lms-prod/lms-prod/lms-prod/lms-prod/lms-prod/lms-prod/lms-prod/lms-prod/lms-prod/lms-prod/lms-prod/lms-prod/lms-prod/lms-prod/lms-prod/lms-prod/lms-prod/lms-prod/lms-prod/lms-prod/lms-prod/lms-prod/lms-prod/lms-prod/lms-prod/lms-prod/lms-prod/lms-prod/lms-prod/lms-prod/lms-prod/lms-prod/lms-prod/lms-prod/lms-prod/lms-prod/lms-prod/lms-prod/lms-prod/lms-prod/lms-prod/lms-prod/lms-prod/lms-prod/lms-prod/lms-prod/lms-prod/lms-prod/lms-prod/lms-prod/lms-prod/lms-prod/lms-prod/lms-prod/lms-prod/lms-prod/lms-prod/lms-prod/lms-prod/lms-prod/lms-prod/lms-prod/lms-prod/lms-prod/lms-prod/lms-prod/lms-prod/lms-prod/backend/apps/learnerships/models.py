# apps/learnerships/models.py
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from apps.users.models import User


# 10 Technical AI Roles
# choices moved into LearnershipProgramme class


# -----------------------------------
# Learnership Programme (All-in-One)
# -----------------------------------
class LearnershipProgramme(models.Model):
    ROLE_CHOICES = [
        ('ai_developer_ml_engineer', 'AI Developer / Machine Learning Engineer'),
        ('ai_engineer_deep_learning_specialist', 'AI Engineer / Deep Learning Specialist'),
        ('cloud_ai_engineer_mlops_specialist', 'Cloud AI Engineer / MLOps Specialist'),
        ('data_scientist_ai_data_engineer', 'Data Scientist / AI Data Engineer'),
        ('ai_security_engineer_ethical_hacker', 'AI Security Engineer / Ethical Hacker'),
        ('robotics_ai_engineer', 'Robotics AI Engineer'),
        ('computer_vision_engineer', 'Computer Vision Engineer'),
        ('nlp_engineer', 'Natural Language Processing (NLP) Engineer'),
        ('blockchain_ai_developer', 'Blockchain AI Developer'),
        ('ai_qa_testing_engineer', 'AI Quality Assurance / Testing Engineer'),
    ]

    PHASE_LEVEL_CHOICES = [
        ('foundation', 'Level 1: Foundation (Months 1-2)'),
        ('vendor_specialization', 'Level 2: Vendor Specialization (Months 3-4)'),
        ('practical_application', 'Level 3: Practical Application (Months 5-6)'),
        ('professional_readiness', 'Level 4: Professional Readiness (Months 7-9)'),
    ]

    INTAKE_FREQUENCY_CHOICES = [
        ('quarterly', 'Quarterly Intake'),
        ('monthly', 'Monthly Intake'),
        ('six_month', '6-Month Intake'),
        ('annual', 'Annual Intake'),
    ]

    title = models.CharField(
        max_length=255,
        help_text="Specific programme title (e.g., 'AI Developer / Machine Learning Engineer Learnership Programme')"
    )
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, unique=True)
    focus = models.TextField(blank=True, help_text="Brief description of the role focus")
    prerequisites = models.JSONField(default=list, blank=True, help_text="List of selected prerequisite IDs/names")
    duration_weeks = models.PositiveIntegerField(help_text="Total duration in weeks (e.g., 36-48 weeks)")
    duration_months = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Duration (Months)",
        help_text="Auto-calculated from duration_weeks (approx. weeks / 4.33)"
    )
    intake_frequency = models.CharField(
        max_length=20,
        choices=INTAKE_FREQUENCY_CHOICES,
        blank=True,
        null=True,
        help_text="How often this learnership programme takes new intakes"
    )
    cost_usd = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        verbose_name="Cost (USD)",
        help_text="Base programme cost in USD. Converted to local currency in admin."
    )
    active = models.BooleanField(default=True, help_text="Set to Yes to advertise this programme")
    countries = models.ManyToManyField('AfricanCountry', blank=True, related_name='programmes', help_text="Countries where this programme is available")
    cities = models.ManyToManyField('AfricanCity', blank=True, related_name='programmes', help_text="Cities where this programme is available")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Learnership Programme"
        verbose_name_plural = "Learnership Programmes"
        ordering = ['title']

    def __str__(self):
        return f"{self.title} ({self.get_role_display()})"

    def save(self, *args, **kwargs):
        if self.duration_weeks:
            # Approximate months (4.33 weeks/month average)
            self.duration_months = round(self.duration_weeks / 4.33)

        # Auto-generate specific title from role if not set
        if not self.title or self.title == "Hosi Academy Learnership":
            self.title = f"{self.get_role_display()} Learnership Programme"

        super().save(*args, **kwargs)


# -----------------------------------
# Phase (Inline inside Programme)
# -----------------------------------
class ProgrammePhase(models.Model):
    programme = models.ForeignKey(LearnershipProgramme, on_delete=models.CASCADE, related_name='phases')
    name = models.CharField(max_length=100, choices=LearnershipProgramme.PHASE_LEVEL_CHOICES)
    order = models.PositiveIntegerField(default=1)
    start_date = models.DateField()
    end_date = models.DateField()
    duration_weeks = models.PositiveIntegerField(help_text="Duration of this phase in weeks")
    description = models.TextField(blank=True, help_text="Detailed description of the phase (e.g., certifications, projects)")
    course_provider = models.ForeignKey('CourseProvider', on_delete=models.SET_NULL, null=True, blank=True, related_name='phases')
    courses = models.ManyToManyField('Course', blank=True, related_name='phases')

    class Meta:
        db_table = 'learnerships_learnershipphase'
        ordering = ['programme', 'order']
        verbose_name = "Programme Phase"
        verbose_name_plural = "Programme Phases"
        unique_together = ('programme', 'name')

    def __str__(self):
        return f"{self.programme.title} - {self.get_name_display()}"

    def save(self, *args, **kwargs):
        if self.start_date and self.end_date:
            if self.end_date < self.start_date:
                raise ValidationError("End date cannot be before start date.")
            days = (self.end_date - self.start_date).days + 1
            self.duration_weeks = (days + 6) // 7

        if self.order > 1:
            prev_phase = ProgrammePhase.objects.filter(
                programme=self.programme,
                order=self.order - 1
            ).first()
            if prev_phase and prev_phase.end_date:
                self.start_date = prev_phase.end_date + timezone.timedelta(days=1)
                if self.duration_weeks:
                    self.end_date = self.start_date + timezone.timedelta(weeks=self.duration_weeks)

        super().save(*args, **kwargs)


# -----------------------------------
# Course Providers & Courses (Certifications)
# -----------------------------------
class CourseProvider(models.Model):
    """
    Unified course provider model for all certification/course providers.
    Links to AuthenticationProvider for SSO integration.
    """
    code = models.CharField(
        max_length=50,
        unique=True,
        default='unknown',
        help_text=_("Unique provider code (e.g., 'aicerts', 'comptia', 'aws')")
    )
    name = models.CharField(max_length=255)
    website = models.URLField(blank=True)

    # API configuration
    api_base_url = models.URLField(
        blank=True,
        help_text=_("Base URL for provider API")
    )
    api_config = models.JSONField(
        default=dict,
        blank=True,
        help_text=_("Provider-specific API configuration (wstoken, secret, endpoints, etc.)")
    )

    # Link to authentication provider
    auth_provider = models.OneToOneField(
        'users.AuthenticationProvider',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='course_provider',
        help_text=_("Associated authentication provider for SSO")
    )

    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = _("Course Provider")
        verbose_name_plural = _("Course Providers")

    def __str__(self):
        return self.name


class Course(models.Model):
    provider = models.ForeignKey(CourseProvider, on_delete=models.CASCADE, related_name="courses")
    external_id = models.CharField(max_length=255, blank=True, null=True)
    title = models.CharField(max_length=255)
    shortname = models.CharField(max_length=100, blank=True)
    summary = models.TextField(blank=True)
    description = models.TextField(blank=True)
    category_name = models.CharField(max_length=255, blank=True)
    certificate_badge_url = models.URLField(blank=True, null=True)
    feature_image_url = models.URLField(blank=True, null=True)
    last_synced = models.DateTimeField(default=timezone.now)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} ({self.provider.name})"


# -----------------------------------
# African Countries & Cities (for location selection)
# -----------------------------------
class AfricanCountry(models.Model):
    code = models.CharField(max_length=2, unique=True)
    name = models.CharField(max_length=100)
    phone_code = models.CharField(max_length=10, blank=True, null=True, help_text="Country phone calling code (e.g., +27)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "African Countries"
        ordering = ['name']

    def __str__(self):
        return self.name


class AfricanCity(models.Model):
    country = models.ForeignKey(AfricanCountry, on_delete=models.CASCADE, related_name='cities')
    name = models.CharField(max_length=150)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "African Cities"
        ordering = ['name']
        unique_together = ('country', 'name')

    def __str__(self):
        return self.name  # Only city name (no ", country")


# -----------------------------------
# Learnership Enrollment
# -----------------------------------
class LearnershipEnrollment(models.Model):
    """
    Tracks user enrollment in learnership programmes with provisional/confirmed status.
    Supports both individual and company/corporate enrollments.
    Provisional enrollments require prerequisite evidence before confirmation.
    """
    STATUS_CHOICES = [
        ('provisional', 'Provisional - Pending Evidence'),
        ('under_review', 'Under Review - Evidence Submitted'),
        ('confirmed', 'Confirmed - Evidence Approved'),
        ('rejected', 'Rejected - Evidence Not Sufficient'),
        ('withdrawn', 'Withdrawn by Student'),
        ('cancelled', 'Cancelled by Admin'),
    ]

    ENROLLMENT_TYPE_CHOICES = [
        ('individual', 'Individual Enrollment'),
        ('company', 'Company/Corporate Enrollment'),
    ]

    # Enrollment type
    enrollment_type = models.CharField(
        max_length=20,
        choices=ENROLLMENT_TYPE_CHOICES,
        default='individual',
        help_text="Type of enrollment: individual or company"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='learnership_enrollments',
        help_text="Student enrolled in the learnership (or company contact person)"
    )
    programme = models.ForeignKey(
        LearnershipProgramme,
        on_delete=models.CASCADE,
        related_name='enrollments',
        help_text="The learnership programme"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='provisional',
        help_text="Current enrollment status"
    )
    enrollment_date = models.DateTimeField(
        default=timezone.now,
        help_text="When the student initially enrolled"
    )
    confirmed_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the enrollment was confirmed (evidence approved)"
    )
    expiry_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Provisional enrollment expiry (e.g., +7 working days)"
    )
    rejection_reason = models.TextField(
        blank=True,
        help_text="Reason for rejection if status is 'rejected'"
    )
    admin_notes = models.TextField(
        blank=True,
        help_text="Internal notes from admin reviewing evidence"
    )

    # Company/Corporate enrollment fields (only for enrollment_type='company')
    company_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Name of the company (for corporate enrollments)"
    )
    company_contact_person = models.CharField(
        max_length=255,
        blank=True,
        help_text="Contact person name at the company"
    )
    company_email = models.EmailField(
        blank=True,
        help_text="Company contact email"
    )
    company_phone = models.CharField(
        max_length=50,
        blank=True,
        help_text="Company contact phone number"
    )
    number_of_learners = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Number of learners for company enrollment (leave empty for individual)"
    )

    # Selected location for this enrollment
    selected_country = models.ForeignKey(
        AfricanCountry,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Country where student will take the learnership"
    )
    selected_city = models.ForeignKey(
        AfricanCity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="City where student will take the learnership"
    )

    # Metadata and bulk learner details
    learner_details = models.JSONField(
        default=list,
        blank=True,
        null=True,
        help_text="Stored list of learners for company enrollments [{'name':..., 'email':..., 'phone':...}]"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Learnership Enrollment"
        verbose_name_plural = "Learnership Enrollments"
        ordering = ['-enrollment_date']
        # Note: No unique_together constraint to allow companies to enroll multiple times
        # Uniqueness is enforced only for individual enrollments in clean() method

    def __str__(self):
        if self.enrollment_type == 'company' and self.company_name:
            return f"{self.company_name} - {self.programme.title} ({self.number_of_learners or 0} learners) ({self.get_status_display()})"
        return f"{self.user.get_full_name() or self.user.email} - {self.programme.title} ({self.get_status_display()})"

    def clean(self):
        """Validate enrollment data"""
        from django.core.exceptions import ValidationError

        # For company enrollments, require company fields
        if self.enrollment_type == 'company':
            if not self.company_name:
                raise ValidationError({'company_name': 'Company name is required for company enrollments'})
            if not self.company_contact_person:
                raise ValidationError({'company_contact_person': 'Contact person is required for company enrollments'})
            if not self.company_email:
                raise ValidationError({'company_email': 'Company email is required for company enrollments'})
            if not self.number_of_learners or self.number_of_learners < 1:
                raise ValidationError({'number_of_learners': 'Number of learners must be at least 1 for company enrollments'})

        # For individual enrollments, prevent duplicate enrollments in same programme
        if self.enrollment_type == 'individual':
            existing = LearnershipEnrollment.objects.filter(
                user=self.user,
                programme=self.programme,
                enrollment_type='individual'
            ).exclude(pk=self.pk if self.pk else None)

            if existing.exists():
                raise ValidationError(
                    f'You are already enrolled in {self.programme.title} as an individual. '
                    'Please check your existing enrollment.'
                )

    def save(self, *args, **kwargs):
        """Call full_clean before saving to trigger validation"""
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def has_all_evidence_submitted(self):
        """Check if all required prerequisites have evidence submitted"""
        if not self.programme.prerequisites:
            return True  # No prerequisites required

        submitted_prerequisites = set(
            self.prerequisite_evidences.values_list('prerequisite_key', flat=True)
        )
        required_prerequisites = set(self.programme.prerequisites)
        return required_prerequisites.issubset(submitted_prerequisites)

    @property
    def has_all_evidence_approved(self):
        """Check if all prerequisite evidence is approved"""
        if not self.programme.prerequisites:
            return True  # No prerequisites required

        total_required = len(self.programme.prerequisites)
        approved_count = self.prerequisite_evidences.filter(
            status='approved'
        ).count()
        return approved_count == total_required

    def auto_update_status(self):
        """Automatically update enrollment status based on evidence"""
        if self.status == 'provisional' and self.has_all_evidence_submitted:
            self.status = 'under_review'
            self.save(update_fields=['status', 'updated_at'])
        elif self.status == 'under_review' and self.has_all_evidence_approved:
            self.status = 'confirmed'
            self.confirmed_date = timezone.now()
            self.save(update_fields=['status', 'confirmed_date', 'updated_at'])


# -----------------------------------
# Prerequisite Evidence
# -----------------------------------
class PrerequisiteEvidence(models.Model):
    """
    Stores evidence/proof documents for each prerequisite.
    Each prerequisite requires evidence that must be validated before enrollment confirmation.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected - Resubmission Required'),
    ]

    enrollment = models.ForeignKey(
        LearnershipEnrollment,
        on_delete=models.CASCADE,
        related_name='prerequisite_evidences',
        help_text="Associated enrollment"
    )
    prerequisite_key = models.CharField(
        max_length=100,
        help_text="Key of the prerequisite (e.g., 'high_school_math')"
    )
    prerequisite_name = models.CharField(
        max_length=255,
        help_text="Display name of the prerequisite"
    )

    # Evidence files/documents
    evidence_file = models.FileField(
        upload_to='learnership_evidence/%Y/%m/',
        help_text="Upload certificate, transcript, or proof document (PDF, JPG, PNG)"
    )
    evidence_description = models.TextField(
        blank=True,
        help_text="Student's description of the evidence provided"
    )

    # Review fields
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        help_text="Review status of this evidence"
    )
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_evidences',
        help_text="Admin who reviewed this evidence"
    )
    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the evidence was reviewed"
    )
    reviewer_notes = models.TextField(
        blank=True,
        help_text="Admin's notes on the evidence (reasons for approval/rejection)"
    )

    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Prerequisite Evidence"
        verbose_name_plural = "Prerequisite Evidence"
        ordering = ['-submitted_at']
        unique_together = ('enrollment', 'prerequisite_key')

    def __str__(self):
        return f"{self.prerequisite_name} - {self.enrollment.user.email} ({self.get_status_display()})"

    def approve(self, reviewer, notes=''):
        """Approve this evidence"""
        self.status = 'approved'
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        self.reviewer_notes = notes
        self.save()

        # Auto-update enrollment status
        self.enrollment.auto_update_status()

    def reject(self, reviewer, notes):
        """Reject this evidence with reason"""
        self.status = 'rejected'
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        self.reviewer_notes = notes
        self.save()

        # Update enrollment status to rejected
        self.enrollment.status = 'rejected'
        self.enrollment.rejection_reason = f"Prerequisite '{self.prerequisite_name}' evidence rejected: {notes}"
        self.enrollment.save(update_fields=['status', 'rejection_reason', 'updated_at'])


# -----------------------------------
# Enrollment Status History (Audit Trail)
# -----------------------------------
class EnrollmentStatusHistory(models.Model):
    """
    Tracks all status changes for enrollment (audit trail).
    Useful for compliance and understanding the enrollment lifecycle.
    """
    enrollment = models.ForeignKey(
        LearnershipEnrollment,
        on_delete=models.CASCADE,
        related_name='status_history',
        help_text="Associated enrollment"
    )
    from_status = models.CharField(
        max_length=20,
        blank=True,
        help_text="Previous status (blank if initial enrollment)"
    )
    to_status = models.CharField(
        max_length=20,
        help_text="New status"
    )
    changed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='enrollment_status_changes',
        help_text="User who made the change (admin or system)"
    )
    reason = models.TextField(
        blank=True,
        help_text="Reason for status change"
    )
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Enrollment Status History"
        verbose_name_plural = "Enrollment Status Histories"
        ordering = ['-changed_at']

    def __str__(self):
        return f"{self.enrollment.user.email} - {self.from_status or 'Initial'} → {self.to_status}"