# apps/analytics/models.py
from django.db import models
from django.conf import settings
from apps.learnerships.models import LearnershipProgramme


class PlatformAnalytics(models.Model):
    """Platform-wide analytics - Enhanced with critical KPIs"""
    date = models.DateField(unique=True)
    total_users = models.IntegerField(default=0)
    active_users = models.IntegerField(default=0)
    new_users = models.IntegerField(default=0)
    daily_active_users = models.IntegerField(default=0)
    page_views = models.IntegerField(default=0)
    avg_session_duration = models.FloatField(default=0.0, help_text="Average session duration in minutes")
    total_revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    new_enrollments = models.IntegerField(default=0)
    course_completions = models.IntegerField(default=0)
    certificates_issued = models.IntegerField(default=0)
    # Critical KPIs
    engagement_score = models.FloatField(default=0.0, help_text="Composite engagement score (0-100)")
    completion_rate = models.FloatField(default=0.0, help_text="Overall completion rate percentage")
    retention_rate = models.FloatField(default=0.0, help_text="User retention rate percentage")

    class Meta:
        verbose_name = "Platform Analytics"
        verbose_name_plural = "Platform Analytics"
        ordering = ['-date']

    def __str__(self):
        return f"Platform Analytics - {self.date}"


class CourseAnalytics(models.Model):
    """Analytics for AiCerts courses"""
    course = models.ForeignKey(
        'aicerts_courses.AiCertsCourse',
        on_delete=models.CASCADE,
        related_name='analytics'
    )
    date = models.DateField()
    views = models.IntegerField(default=0)
    enrollments = models.IntegerField(default=0)
    completions = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ['course', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.course.fullname} - {self.date}"


class LearnershipAnalytics(models.Model):
    """Analytics for learnership programmes"""
    programme = models.ForeignKey(
        LearnershipProgramme,
        on_delete=models.CASCADE,
        related_name='analytics'
    )
    date = models.DateField()
    views = models.IntegerField(default=0)
    enrollments = models.IntegerField(default=0)
    completions = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ['programme', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.programme.title} - {self.date}"


class UserProgress(models.Model):
    """Tracks user progress through courses and learnership programmes"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='progress')
    course = models.ForeignKey(
        'aicerts_courses.AiCertsCourse',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    programme = models.ForeignKey(
        LearnershipProgramme,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    progress_percentage = models.FloatField(default=0)
    last_accessed = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = [['user', 'course'], ['user', 'programme']]
    
    def __str__(self):
        if self.course:
            return f"{self.user.email} - {self.course.fullname} ({self.progress_percentage}%)"
        elif self.programme:
            return f"{self.user.email} - {self.programme.title} ({self.progress_percentage}%)"
        else:
            return f"{self.user.email} - No progress item"

    def save(self, *args, **kwargs):
        # Ensure either course OR programme is set, not both
        if self.course and self.programme:
            raise ValueError("Cannot have both course and programme set")
        super().save(*args, **kwargs)


class ActivityLog(models.Model):
    """Logs user activities"""
    ACTIVITY_TYPES = [
        ('course_view', 'Course View'),
        ('course_enroll', 'Course Enrollment'),
        ('course_complete', 'Course Completion'),
        ('programme_view', 'Programme View'),          # ← Updated
        ('programme_enroll', 'Programme Enrollment'),  # ← Updated
        ('programme_complete', 'Programme Completion'),# ← Updated
        ('login', 'User Login'),
        ('search', 'Search'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_TYPES)
    course = models.ForeignKey(
        'aicerts_courses.AiCertsCourse',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    programme = models.ForeignKey(
        LearnershipProgramme,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.get_activity_type_display()} - {self.timestamp}"


class MasterclassAnalytics(models.Model):
    """Analytics for Hosi Academy Masterclasses"""
    masterclass = models.ForeignKey(
        'masterclasses.Masterclass',
        on_delete=models.CASCADE,
        related_name='analytics'
    )
    date = models.DateField()
    views = models.IntegerField(default=0)
    enrollments = models.IntegerField(default=0)
    completions = models.IntegerField(default=0)
    revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    avg_rating = models.FloatField(default=0.0)

    class Meta:
        unique_together = ['masterclass', 'date']
        ordering = ['-date']
        verbose_name = "Masterclass Analytics"
        verbose_name_plural = "Masterclass Analytics"

    def __str__(self):
        return f"{self.masterclass.title} - {self.date}"


class IndustryTrainingAnalytics(models.Model):
    """Analytics for Industry & Role-based AI Training"""
    industry = models.ForeignKey(
        'industry_based_training.Industry',
        on_delete=models.CASCADE,
        related_name='analytics'
    )
    date = models.DateField()
    course_views = models.IntegerField(default=0)
    enrollments = models.IntegerField(default=0)
    completions = models.IntegerField(default=0)
    revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        unique_together = ['industry', 'date']
        ordering = ['-date']
        verbose_name = "Industry Training Analytics"
        verbose_name_plural = "Industry Training Analytics"

    def __str__(self):
        return f"{self.industry.name} - {self.date}"


class InstructorAnalytics(models.Model):
    """Performance metrics for instructors"""
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='instructor_analytics'
    )
    date = models.DateField()
    courses_taught = models.IntegerField(default=0)
    total_students = models.IntegerField(default=0)
    avg_student_rating = models.FloatField(default=0.0)
    completion_rate = models.FloatField(default=0.0)
    response_time_hours = models.FloatField(default=0.0)
    revenue_generated = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        unique_together = ['instructor', 'date']
        ordering = ['-date']
        verbose_name = "Instructor Analytics"
        verbose_name_plural = "Instructor Analytics"

    def __str__(self):
        return f"{self.instructor.email} - {self.date}"


class RevenueAnalytics(models.Model):
    """Financial and revenue tracking"""
    date = models.DateField(unique=True)
    gross_revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    net_revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    refunds = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    transaction_count = models.IntegerField(default=0)
    failed_transactions = models.IntegerField(default=0)
    avg_transaction_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # Revenue by source
    revenue_masterclass = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    revenue_learnership = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    revenue_industry_training = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    revenue_aicerts = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        ordering = ['-date']
        verbose_name = "Revenue Analytics"
        verbose_name_plural = "Revenue Analytics"

    def __str__(self):
        return f"Revenue - {self.date}"


class CertificateAnalytics(models.Model):
    """Certificate issuance and management"""
    date = models.DateField(unique=True)
    certificates_issued = models.IntegerField(default=0)
    certificates_expired = models.IntegerField(default=0)
    certificates_renewed = models.IntegerField(default=0)
    active_certifications = models.IntegerField(default=0)
    # By type
    certificates_masterclass = models.IntegerField(default=0)
    certificates_learnership = models.IntegerField(default=0)
    certificates_industry = models.IntegerField(default=0)
    certificates_aicerts = models.IntegerField(default=0)

    class Meta:
        ordering = ['-date']
        verbose_name = "Certificate Analytics"
        verbose_name_plural = "Certificate Analytics"

    def __str__(self):
        return f"Certificates - {self.date}"


class EngagementMetrics(models.Model):
    """Detailed engagement tracking per user"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='engagement_metrics'
    )
    date = models.DateField()
    login_count = models.IntegerField(default=0)
    time_spent_minutes = models.FloatField(default=0.0)
    content_views = models.IntegerField(default=0)
    quiz_attempts = models.IntegerField(default=0)
    discussion_posts = models.IntegerField(default=0)
    resource_downloads = models.IntegerField(default=0)
    engagement_score = models.FloatField(default=0.0, help_text="Calculated composite score (0-100)")

    class Meta:
        unique_together = ['user', 'date']
        ordering = ['-date']
        verbose_name = "Engagement Metrics"
        verbose_name_plural = "Engagement Metrics"

    def __str__(self):
        return f"{self.user.email} - {self.date}"

    def calculate_engagement_score(self):
        """Calculate composite engagement score (0-100)"""
        # Weighted formula: logins (20%) + time (30%) + interactions (50%)
        login_score = min(self.login_count * 5, 20)  # Max 20 points (4+ logins)
        time_score = min(self.time_spent_minutes / 2, 30)  # Max 30 points (60+ minutes)
        interaction_score = min(
            (self.content_views * 2 + self.quiz_attempts * 5 +
             self.discussion_posts * 3 + self.resource_downloads * 2) / 2,
            50
        )  # Max 50 points

        self.engagement_score = login_score + time_score + interaction_score
        return self.engagement_score