# apps/facilitators/models.py

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
import uuid


# Helper functions for default values (Django can serialize these)
def generate_facilitator_id():
    return f"FAC-{uuid.uuid4().hex[:8].upper()}"

def generate_assignment_id():
    return f"ASSIGN-{uuid.uuid4().hex[:8].upper()}"

def generate_appraisal_id():
    return f"APPRAISAL-{uuid.uuid4().hex[:8].upper()}"


class FacilitatorProfile(models.Model):
    """
    Extended profile for facilitators/trainers with performance tracking.
    Linked to the User model for authentication.
    """
    FACILITATOR_TYPES = [
        ('facilitator', _('Facilitator')),
        ('trainer', _('Trainer')),
        ('assessor', _('Assessor')),
        ('moderator', _('Moderator')),
        ('coach', _('Coach')),
        ('mentor', _('Mentor')),
    ]
    
    PERFORMANCE_RATINGS = [
        ('excellent', _('Excellent (90-100%)')),
        ('good', _('Good (75-89%)')),
        ('satisfactory', _('Satisfactory (60-74%)')),
        ('needs_improvement', _('Needs Improvement (40-59%)')),
        ('poor', _('Poor (<40%)')),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='facilitator_profile',
        verbose_name=_("User Account"),
    )
    
    facilitator_id = models.CharField(
        max_length=50,
        unique=True,
        default=generate_facilitator_id,  # Fixed: Using function instead of lambda
        verbose_name=_("Facilitator ID")
    )
    
    facilitator_type = models.CharField(
        max_length=20,
        choices=FACILITATOR_TYPES,
        default='facilitator',
        verbose_name=_("Facilitator Type")
    )
    
    # Provider & Pathway Alignment
    primary_provider = models.ForeignKey(
        'courses.CourseProvider',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='aligned_facilitators',
        verbose_name=_("Primary Course Provider"),
        help_text=_("The main training provider this facilitator is aligned with")
    )

    is_learnership_instructor = models.BooleanField(
        default=False, 
        verbose_name=_("Instructs Learnerships")
    )
    is_masterclass_instructor = models.BooleanField(
        default=False, 
        verbose_name=_("Instructs Masterclasses")
    )
    is_aicerts_instructor = models.BooleanField(
        default=False, 
        verbose_name=_("Instructs AI Certs")
    )
    is_corporate_instructor = models.BooleanField(
        default=False, 
        verbose_name=_("Instructs Corporate Training")
    )
    
    # Professional Information
    employee_number = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name=_("Employee/Staff Number")
    )
    
    department = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name=_("Department")
    )
    
    specialization = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Area of Specialization"),
        help_text=_("Subject areas or skills this facilitator specializes in")
    )
    
    qualifications = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Qualifications"),
        help_text=_("Educational and professional qualifications")
    )

    cv = models.FileField(
        upload_to='facilitators/cvs/',
        blank=True,
        null=True,
        verbose_name=_("Curriculum Vitae")
    )
    
    certificates = models.FileField(
        upload_to='facilitators/certificates/',
        blank=True,
        null=True,
        verbose_name=_("Certificates/Documents")
    )
    
    years_experience = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Years of Experience")
    )
    
    # Contact Information (Professional)
    work_phone = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name=_("Work Phone")
    )
    
    work_email = models.EmailField(
        blank=True,
        null=True,
        verbose_name=_("Work Email")
    )
    
    office_location = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name=_("Office/Location")
    )
    
    # Availability
    is_available = models.BooleanField(
        default=True,
        verbose_name=_("Available for Assignments"),
        help_text=_("Indicates if facilitator is currently available for new course assignments")
    )
    
    max_courses = models.PositiveIntegerField(
        default=5,
        verbose_name=_("Maximum Concurrent Courses"),
        help_text=_("Maximum number of courses this facilitator can handle simultaneously")
    )
    
    availability_notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Availability Notes"),
        help_text=_("Notes about availability, preferences, or constraints")
    )
    
    # Performance Metrics
    overall_rating = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        verbose_name=_("Overall Performance Rating")
    )
    
    performance_band = models.CharField(
        max_length=30,
        choices=PERFORMANCE_RATINGS,
        blank=True,
        null=True,
        verbose_name=_("Performance Band")
    )
    
    total_courses_taught = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Total Courses Taught")
    )
    
    total_students_taught = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Total Students Taught")
    )
    
    average_student_rating = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)],
        verbose_name=_("Average Student Rating")
    )
    
    completion_rate = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        verbose_name=_("Average Course Completion Rate")
    )
    
    last_performance_review = models.DateField(
        blank=True,
        null=True,
        verbose_name=_("Last Performance Review")
    )
    
    # Administrative
    date_hired = models.DateField(
        blank=True,
        null=True,
        verbose_name=_("Date Hired/Appointed")
    )
    
    contract_expiry = models.DateField(
        blank=True,
        null=True,
        verbose_name=_("Contract Expiry Date")
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_("Active Facilitator")
    )

    is_suspended = models.BooleanField(
        default=False,
        verbose_name=_("Suspended")
    )
    
    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Administrative Notes")
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'facilitator_profiles'
        verbose_name = _("Facilitator Profile")
        verbose_name_plural = _("Facilitator Profiles")
        ordering = ['user__name', 'facilitator_id']

    def __str__(self):
        return f"{self.user.name or self.user.username} ({self.facilitator_id})"

    @property
    def current_course_count(self):
        """Number of currently assigned active courses."""
        return self.course_assignments.filter(
            status__in=['assigned', 'ongoing']
        ).count()

    @property
    def utilization_rate(self):
        """Percentage of capacity being utilized."""
        if self.max_courses == 0:
            return 0
        return (self.current_course_count / self.max_courses) * 100
    
    def get_status_display(self):
        """Get a human-readable status."""
        if not self.is_active:
            return _("Inactive")
        if not self.is_available:
            return _("Unavailable")
        return _("Active & Available")


class CourseAssignment(models.Model):
    """
    Assignment of facilitators to courses.
    """
    ASSIGNMENT_STATUS = [
        ('pending', _('Pending')),
        ('assigned', _('Assigned')),
        ('ongoing', _('Ongoing')),
        ('completed', _('Completed')),
        ('cancelled', _('Cancelled')),
    ]
    
    assignment_id = models.CharField(
        max_length=50,
        unique=True,
        default=generate_assignment_id,  # Fixed: Using function instead of lambda
        verbose_name=_("Assignment ID")
    )
    
    facilitator = models.ForeignKey(
        FacilitatorProfile,
        on_delete=models.CASCADE,
        related_name='course_assignments',
        verbose_name=_("Facilitator")
    )
    
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='facilitator_assignments',
        verbose_name=_("Course"),
        null=True,
        blank=True
    )

    # Generic Link to any training (Learnership, Masterclass, etc.)
    content_type = models.ForeignKey(
        ContentType, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        limit_choices_to=models.Q(app_label='learnerships', model='learnershipprogramme') | 
                          models.Q(app_label='masterclasses', model='masterclass') |
                          models.Q(app_label='courses', model='course')
    )
    object_id = models.CharField(max_length=255, null=True, blank=True)
    training_item = GenericForeignKey('content_type', 'object_id')
    
    status = models.CharField(
        default='pending',
        verbose_name=_("Assignment Status")
    )

    accrued_hours = models.FloatField(
        default=0.0,
        verbose_name=_("Accrued Hours")
    )
    is_accrued = models.BooleanField(
        default=False,
        verbose_name=_("Accrual Processed")
    )
    
    # Assignment details
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='assignments_made',
        verbose_name=_("Assigned By"),
    )
    
    assigned_date = models.DateField(
        default=timezone.now,
        verbose_name=_("Date Assigned")
    )
    
    start_date = models.DateField(
        verbose_name=_("Start Date")
    )
    
    expected_end_date = models.DateField(
        verbose_name=_("Expected End Date")
    )
    
    actual_end_date = models.DateField(
        blank=True,
        null=True,
        verbose_name=_("Actual End Date")
    )
    
    assignment_notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Assignment Notes"),
        help_text=_("Notes about this specific assignment")
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'course_assignments'
        verbose_name = _("Course Assignment")
        verbose_name_plural = _("Course Assignments")
        ordering = ['-assigned_date']

    def __str__(self):
        training_title = "Unknown Training"
        if self.course:
            training_title = self.course.title
        elif self.training_item:
            training_title = str(self.training_item)
        return f"{self.facilitator} - {training_title}"
    
    def get_status_display(self):
        """Override to get translated status."""
        return dict(self.ASSIGNMENT_STATUS).get(self.status, self.status)

    def calculate_accrual(self):
        """
        Calculate and process accrual for this assignment.
        Rule: Masterclass = 8 hours per day.
        Others = Duration based on activity logs or manual input (default duration).
        """
        if self.is_accrued or self.status != 'completed':
            return False

        hours = 0.0
        # If it's a Masterclass
        if self.content_type and self.content_type.model == 'masterclass':
            # 8 hours per day
            days = (self.actual_end_date - self.start_date).days + 1 if self.actual_end_date else (self.expected_end_date - self.start_date).days + 1
            hours = days * 8.0
        else:
            # Fallback for other courses: use duration in days or specific activity log sum
            days = (self.actual_end_date - self.start_date).days + 1 if self.actual_end_date else (self.expected_end_date - self.start_date).days + 1
            # For now assume 4 hours per day for others if not specified
            hours = days * 4.0
        
        self.accrued_hours = hours
        
        # Accrue earning to user balance
        rate = self.facilitator.user.hourly_rate or 0
        earning = float(rate) * hours
        
        # Create Accrual Record
        EarningsAccrual.objects.get_or_create(
            facilitator=self.facilitator,
            assignment=self,
            defaults={
                'hours': hours,
                'hourly_rate': rate,
                'total_amount': earning,
                'status': 'accrued'
            }
        )
        
        # Update User Balance
        user = self.facilitator.user
        user.balance = (user.balance or 0.0) + earning
        user.save()
        
        self.is_accrued = True
        self.save()
        return True


class FacilitatorRating(models.Model):
    """
    Ratings and reviews for facilitators by students.
    """
    facilitator = models.ForeignKey(
        FacilitatorProfile,
        on_delete=models.CASCADE,
        related_name='ratings',
        verbose_name=_("Facilitator")
    )
    
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='facilitator_ratings',
        verbose_name=_("Course")
    )
    
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='facilitator_ratings_given',
        verbose_name=_("Student"),
    )
    
    rating = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)],
        verbose_name=_("Rating (0-5)")
    )
    
    review = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Review/Comment")
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'facilitator_ratings'
        verbose_name = _("Facilitator Rating")
        verbose_name_plural = _("Facilitator Ratings")
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.name or self.student.username}: {self.rating}/5 for {self.facilitator}"


class FacilitatorActivityLog(models.Model):
    """
    Log of activities performed by facilitators (teaching, content creation, etc.)
    """
    ACTIVITY_TYPES = [
        ('course_creation', _('Course Created')),
        ('content_upload', _('Content Uploaded')),
        ('assessment_created', _('Assessment Created')),
        ('live_session', _('Live Session Conducted')),
        ('student_feedback', _('Student Feedback Provided')),
        ('grading', _('Grading Completed')),
        ('forum_participation', _('Forum Participation')),
        ('announcement', _('Announcement Posted')),
        ('resource_shared', _('Resource Shared')),
        ('meeting_attended', _('Meeting Attended')),
        ('training_completed', _('Training Completed')),
        ('other', _('Other Activity')),
    ]
    
    facilitator = models.ForeignKey(
        FacilitatorProfile,
        on_delete=models.CASCADE,
        related_name='activities',
        verbose_name=_("Facilitator")
    )
    
    activity_type = models.CharField(
        max_length=50,
        choices=ACTIVITY_TYPES,
        verbose_name=_("Activity Type")
    )
    
    description = models.TextField(
        verbose_name=_("Activity Description")
    )
    
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='facilitator_activities',
        verbose_name=_("Course (if applicable)")
    )
    
    activity_date = models.DateTimeField(
        default=timezone.now,
        verbose_name=_("Activity Date/Time")
    )
    
    duration_minutes = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Duration (minutes)")
    )
    
    is_verified = models.BooleanField(
        default=False,
        verbose_name=_("Verified Activity")
    )
    
    verification_notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Verification Notes")
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'facilitator_activity_logs'
        verbose_name = _("Facilitator Activity Log")
        verbose_name_plural = _("Facilitator Activity Logs")
        ordering = ['-activity_date']

    def __str__(self):
        return f"{self.facilitator} - {self.get_activity_type_display()} - {self.activity_date}"


class PerformanceAppraisal(models.Model):
    """
    Performance appraisal records for facilitators.
    """
    APPRAISAL_TYPES = [
        ('quarterly', _('Quarterly Review')),
        ('mid_year', _('Mid-Year Review')),
        ('annual', _('Annual Review')),
        ('probation', _('Probation Review')),
        ('promotion', _('Promotion Review')),
        ('special', _('Special Review')),
    ]
    
    APPRAISAL_STATUS = [
        ('draft', _('Draft')),
        ('scheduled', _('Scheduled')),
        ('in_progress', _('In Progress')),
        ('completed', _('Completed')),
        ('archived', _('Archived')),
    ]
    
    appraisal_id = models.CharField(
        max_length=50,
        unique=True,
        default=generate_appraisal_id,  # Fixed: Using function instead of lambda
        verbose_name=_("Appraisal ID")
    )
    
    facilitator = models.ForeignKey(
        FacilitatorProfile,
        on_delete=models.CASCADE,
        related_name='appraisals',
        verbose_name=_("Facilitator")
    )
    
    appraisal_type = models.CharField(
        max_length=20,
        choices=APPRAISAL_TYPES,
        verbose_name=_("Appraisal Type")
    )
    
    status = models.CharField(
        max_length=20,
        choices=APPRAISAL_STATUS,
        default='draft',
        verbose_name=_("Status")
    )
    
    appraisal_period_start = models.DateField(
        verbose_name=_("Appraisal Period Start")
    )
    
    appraisal_period_end = models.DateField(
        verbose_name=_("Appraisal Period End")
    )
    
    scheduled_date = models.DateField(
        verbose_name=_("Scheduled Date")
    )
    
    # Appraisal metrics
    overall_score = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        verbose_name=_("Overall Score")
    )
    
    knowledge_expertise = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        verbose_name=_("Knowledge & Expertise")
    )
    
    teaching_effectiveness = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        verbose_name=_("Teaching Effectiveness")
    )
    
    student_engagement = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        verbose_name=_("Student Engagement")
    )
    
    communication_skills = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        verbose_name=_("Communication Skills")
    )
    
    professionalism = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        verbose_name=_("Professionalism")
    )
    
    # Qualitative feedback
    strengths = models.TextField(
        verbose_name=_("Strengths"),
        help_text=_("Key strengths demonstrated during the appraisal period")
    )
    
    areas_for_improvement = models.TextField(
        verbose_name=_("Areas for Improvement"),
        help_text=_("Areas where improvement is needed")
    )
    
    development_plan = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Development Plan"),
        help_text=_("Specific development plan for the next period")
    )
    
    # Reviewers
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='facilitator_appraisals_conducted',
        verbose_name=_("Reviewed By"),
    )
    
    review_date = models.DateField(
        blank=True,
        null=True,
        verbose_name=_("Review Date")
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'performance_appraisals'
        verbose_name = _("Performance Appraisal")
        verbose_name_plural = _("Performance Appraisals")
        ordering = ['-scheduled_date']

    def __str__(self):
        return f"{self.facilitator} - {self.get_appraisal_type_display()} - {self.appraisal_period_start}"


class FacilitatorAnalytics(models.Model):
    """
    Analytics data for facilitators (aggregated periodically).
    """
    facilitator = models.ForeignKey(
        FacilitatorProfile,
        on_delete=models.CASCADE,
        related_name='analytics',
        verbose_name=_("Facilitator")
    )
    
    period_start = models.DateField(
        verbose_name=_("Period Start")
    )
    
    period_end = models.DateField(
        verbose_name=_("Period End")
    )
    
    # Analytics metrics
    courses_completed = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Courses Completed")
    )
    
    courses_ongoing = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Courses Ongoing")
    )
    
    total_students = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Total Students")
    )
    
    average_rating = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)],
        verbose_name=_("Average Rating")
    )
    
    completion_rate = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        verbose_name=_("Completion Rate")
    )
    
    student_retention = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        verbose_name=_("Student Retention Rate")
    )
    
    activity_hours = models.FloatField(
        default=0.0,
        verbose_name=_("Total Activity Hours")
    )
    
    content_created = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Content Items Created")
    )
    
    assessments_created = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Assessments Created")
    )
    
    # Flags
    is_current = models.BooleanField(
        default=False,
        verbose_name=_("Current Period Analytics")
    )
    
    # Metadata
    calculated_at = models.DateTimeField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'facilitator_analytics'
        verbose_name = _("Facilitator Analytics")
        verbose_name_plural = _("Facilitator Analytics")
        ordering = ['-period_end']
        unique_together = ['facilitator', 'period_start', 'period_end']

    def __str__(self):
        return f"{self.facilitator} Analytics ({self.period_start} to {self.period_end})"

class OvertimeRequest(models.Model):
    """
    Overtime registration by instructors for HR approval.
    """
    STATUS_CHOICES = [
        ('pending', _('Pending Approval')),
        ('approved', _('Approved')),
        ('rejected', _('Rejected')),
    ]
    
    facilitator = models.ForeignKey(
        'FacilitatorProfile',
        on_delete=models.CASCADE,
        related_name='overtime_requests',
        verbose_name=_("Facilitator")
    )
    assignment = models.ForeignKey(
        'CourseAssignment',
        on_delete=models.CASCADE,
        related_name='overtime_logs',
        verbose_name=_("Assignment")
    )
    date = models.DateField(default=timezone.now)
    hours = models.FloatField(verbose_name=_("Overtime Hours"))
    reason = models.TextField(verbose_name=_("Reason for Overtime"))
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_("Approved By")
    )
    approval_date = models.DateTimeField(null=True, blank=True)
    admin_notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'facilitator_overtime_requests'
        verbose_name = _("Overtime Request")
        verbose_name_plural = _("Overtime Requests")

    def __str__(self):
        return f"{self.facilitator} - {self.hours}h for {self.assignment}"

    def approve(self, user, notes=None):
        if self.status != 'pending':
            return False
        
        self.status = 'approved'
        self.approved_by = user
        self.approval_date = timezone.now()
        self.admin_notes = notes
        self.save()
        
        # Accrue hours to user balance
        rate = self.facilitator.user.hourly_rate or 0
        earning = float(rate) * self.hours
        
        EarningsAccrual.objects.create(
            facilitator=self.facilitator,
            overtime_request=self,
            hours=self.hours,
            hourly_rate=rate,
            total_amount=earning,
            status='accrued'
        )
        
        target_user = self.facilitator.user
        target_user.balance = (target_user.balance or 0.0) + earning
        target_user.save()
        return True


class EarningsAccrual(models.Model):
    """
    Detailed log of earnings accrued by facilitators.
    """
    STATUS_CHOICES = [
        ('accrued', _('Accrued')),
        ('paid', _('Paid Out')),
        ('cancelled', _('Cancelled')),
    ]
    
    facilitator = models.ForeignKey(
        'FacilitatorProfile',
        on_delete=models.CASCADE,
        related_name='earnings',
        verbose_name=_("Facilitator")
    )
    assignment = models.ForeignKey(
        'CourseAssignment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='accruals'
    )
    overtime_request = models.OneToOneField(
        'OvertimeRequest',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='accrual'
    )
    
    hours = models.FloatField()
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='accrued'
    )
    
    accrued_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'facilitator_earnings_accruals'
        verbose_name = _("Earnings Accrual")
        verbose_name_plural = _("Earnings Accruals")

    def __str__(self):
        return f"{self.facilitator} - {self.total_amount} ({self.status})"

class AssignmentDailySchedule(models.Model):
    """
    Specific hours scheduled for each day of a CourseAssignment.
    Used for capping accruals.
    """
    assignment = models.ForeignKey(
        'CourseAssignment',
        on_delete=models.CASCADE,
        related_name='daily_schedules'
    )
    date = models.DateField()
    scheduled_hours = models.FloatField(default=8.0)
    topic = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = 'facilitator_assignment_schedules'
        unique_together = ['assignment', 'date']
        verbose_name = _("Daily Schedule")
        verbose_name_plural = _("Daily Schedules")

    def __str__(self):
        return f"{self.date}: {self.scheduled_hours}h"

class FacilitatorAttendance(models.Model):
    """
    Real-time attendance logs for both On-site and Online training.
    """
    ATTENDANCE_TYPE = [
        ('onsite', _('On-site Training')),
        ('online', _('BigBlueButton Session')),
    ]
    
    facilitator = models.ForeignKey(
        'FacilitatorProfile',
        on_delete=models.CASCADE,
        related_name='attendance_logs'
    )
    assignment = models.ForeignKey(
        'CourseAssignment',
        on_delete=models.CASCADE,
        related_name='attendance_logs'
    )
    type = models.CharField(max_length=20, choices=ATTENDANCE_TYPE, default='onsite')
    
    clock_in = models.DateTimeField(default=timezone.now)
    clock_out = models.DateTimeField(null=True, blank=True)
    
    # Hours calculation
    actual_duration = models.FloatField(default=0.0, help_text=_("Total hours clocked"))
    accrued_hours = models.FloatField(default=0.0, help_text=_("Hours allowed by system based on schedule"))
    overtime_hours = models.FloatField(default=0.0, help_text=_("Hours above 8h limit"))
    
    justification = models.TextField(
        blank=True, 
        null=True,
        help_text=_("Required if duration > 8 hours")
    )
    
    status = models.CharField(
        max_length=20,
        choices=[('active', 'Clocked In'), ('completed', 'Completed'), ('processed', 'Accrued to Balance')],
        default='active'
    )
    
    # Coordinates for onsite validation
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    class Meta:
        db_table = 'facilitator_attendance'
        verbose_name = _("Facilitator Attendance")
        verbose_name_plural = _("Facilitator Attendance")

    def __str__(self):
        return f"{self.facilitator} @ {self.clock_in}"

    def process_clock_out(self, justification=None):
        if not self.clock_out:
            self.clock_out = timezone.now()
        
        delta = self.clock_out - self.clock_in
        self.actual_duration = round(delta.total_seconds() / 3600, 2)
        
        # Get scheduled hours for this day
        try:
            schedule = AssignmentDailySchedule.objects.get(
                assignment=self.assignment, 
                date=self.clock_in.date()
            )
            scheduled_limit = schedule.scheduled_hours
        except AssignmentDailySchedule.DoesNotExist:
            # Fallback to 8 if not defined
            scheduled_limit = 8.0
            
        # RULE: Max hours accrued are capped by scheduled hours
        self.accrued_hours = min(self.actual_duration, scheduled_limit)
        
        # RULE: More than 8 hours = Overtime
        if self.actual_duration > 8.0:
            self.overtime_hours = max(0.0, self.actual_duration - 8.0)
            self.justification = justification
            
            # Create Overtime Request automatically
            OvertimeRequest.objects.create(
                facilitator=self.facilitator,
                assignment=self.assignment,
                date=self.clock_in.date(),
                hours=self.overtime_hours,
                reason=justification or f"Auto-detected overtime from clock-out: {self.actual_duration}h",
                status='pending'
            )
            
        self.status = 'completed'
        self.save()
        
        # Finally, accrue standard earnings (capped by 8 or scheduled)
        # We only accrue the 'safe' portion now.
        final_billable = min(self.accrued_hours, 8.0)
        if final_billable > 0:
            rate = self.facilitator.user.hourly_rate or 0
            earning = float(rate) * final_billable
            
            # Lazy import to avoid circular dependencies
            from .models import EarningsAccrual
            
            EarningsAccrual.objects.create(
                facilitator=self.facilitator,
                assignment=self.assignment,
                hours=final_billable,
                hourly_rate=rate,
                total_amount=earning,
                status='accrued'
            )
            
            target_user = self.facilitator.user
            target_user.balance = (target_user.balance or 0.0) + earning
            target_user.save()
            self.status = 'processed'
            self.save()