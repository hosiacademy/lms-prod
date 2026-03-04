
import os

target_file = r'c:\Users\HosiTech\lms-monorepo\backend\apps\payments\models.py'

imports_to_add = [
    "from django.contrib.contenttypes.fields import GenericForeignKey",
    "from django.contrib.contenttypes.models import ContentType"
]

append_content = """

class EnrollmentType(models.TextChoices):
    MASTERCLASS = 'masterclass', 'Masterclass'
    LEARNERSHIP = 'learnership', 'Learnership'
    INDUSTRY_TRAINING = 'industry_training', 'Industry-Based Training'
    ROLE_TRAINING = 'role_training', 'Role-Based Training'
    CUSTOM_SELECTION = 'custom_selection', 'Custom Course Selection'


class EnrollmentStatus(models.TextChoices):
    PENDING_INFO = 'pending_info', 'Pending Information'
    PENDING_PAYMENT = 'pending_payment', 'Pending Payment'
    PAYMENT_PROCESSING = 'payment_processing', 'Payment Processing'
    ENROLLED = 'enrolled', 'Enrolled'
    CANCELLED = 'cancelled', 'Cancelled'
    COMPLETED = 'completed', 'Completed'


class BulkEnrollmentStatus(models.TextChoices):
    DRAFT = 'draft', 'Draft'
    PENDING_PAYMENT = 'pending_payment', 'Pending Payment'
    COMPLETED = 'completed', 'Completed'
    CANCELLED = 'cancelled', 'Cancelled'


class BulkEnrollment(models.Model):
    bulk_code = models.CharField(max_length=50, unique=True, verbose_name=_("Bulk Enrollment Code"))
    enrollment_type = models.CharField(max_length=20, choices=EnrollmentType.choices, verbose_name=_("Enrollment Type"))
    
    # ContentType relation for the training object
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, limit_choices_to={'model__in': ('masterclass', 'learnershipprogramme', 'aicertscourse', 'offering')})
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    company = models.ForeignKey('organizations.Company', on_delete=models.CASCADE, related_name='bulk_enrollments', verbose_name=_("Company"))
    total_learners = models.PositiveIntegerField(verbose_name=_("Total Learners"))
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name=_("Total Amount"))
    currency = models.CharField(max_length=5, default='USD', verbose_name=_("Currency")) # Simplification: use string or Currency.choices if available
    
    status = models.CharField(max_length=20, choices=BulkEnrollmentStatus.choices, default=BulkEnrollmentStatus.DRAFT, verbose_name=_("Status"))
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True, related_name='bulk_enrollments', verbose_name=_("Order"))
    
    # Contact info
    contact_name = models.CharField(max_length=255, verbose_name=_("Contact Person Name"))
    contact_email = models.EmailField(max_length=255, verbose_name=_("Contact Person Email"))
    contact_phone = models.CharField(max_length=20, verbose_name=_("Contact Person Phone"))
    
    notes = models.TextField(blank=True, null=True, verbose_name=_("Notes"))
    created_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, related_name='created_bulk_enrollments', verbose_name=_("Created By"))
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))

    class Meta:
        db_table = 'bulk_enrollments'
        verbose_name = _("Bulk Enrollment")
        verbose_name_plural = _("Bulk Enrollments")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['bulk_code']),
            models.Index(fields=['content_type', 'object_id']),
        ]

    def __str__(self):
        return f"{self.bulk_code} - {self.company}"


class Enrollment(models.Model):
    enrollment_type = models.CharField(max_length=20, choices=EnrollmentType.choices, verbose_name=_("Enrollment Type"))
    
    # ContentType relation
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, limit_choices_to={'model__in': ('masterclass', 'learnershipprogramme', 'aicertscourse', 'offering')})
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    enrollment_code = models.CharField(max_length=50, unique=True, verbose_name=_("Enrollment Code"), help_text=_("Unique enrollment reference code"))
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='enrollments', verbose_name=_("Learner"))
    status = models.CharField(max_length=20, choices=EnrollmentStatus.choices, default=EnrollmentStatus.PENDING_INFO, verbose_name=_("Status"))
    
    # Learner details snapshot
    learner_full_name = models.CharField(max_length=255, verbose_name=_("Full Name"))
    learner_email = models.EmailField(max_length=255, verbose_name=_("Email"))
    learner_phone = models.CharField(max_length=20, verbose_name=_("Phone Number"))
    learner_id_number = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("ID/Passport Number"))
    learner_dob = models.DateField(blank=True, null=True, verbose_name=_("Date of Birth"))
    learner_gender = models.CharField(max_length=20, blank=True, null=True, verbose_name=_("Gender"))
    learner_address = models.TextField(blank=True, null=True, verbose_name=_("Address"))
    learner_city = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("City"))
    learner_country = models.CharField(max_length=100, verbose_name=_("Country"))
    learner_postal_code = models.CharField(max_length=20, blank=True, null=True, verbose_name=_("Postal Code"))
    
    # Professional details
    current_occupation = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("Current Occupation"))
    education_level = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("Highest Education Level"))
    institution = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("Institution/Company"))
    company = models.ForeignKey('organizations.Company', on_delete=models.SET_NULL, null=True, blank=True, related_name='enrollments', verbose_name=_("Company"), help_text=_("Company paying for this enrollment (optional)"))
    
    # Emergency contact
    emergency_contact_name = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("Emergency Contact Name"))
    emergency_contact_phone = models.CharField(max_length=20, blank=True, null=True, verbose_name=_("Emergency Contact Phone"))
    emergency_contact_relationship = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("Relationship to Emergency Contact"))
    
    # Requirements
    dietary_requirements = models.TextField(blank=True, null=True, verbose_name=_("Dietary Requirements"), help_text=_("Any dietary restrictions or allergies"))
    accessibility_needs = models.TextField(blank=True, null=True, verbose_name=_("Accessibility Needs"), help_text=_("Any accessibility requirements"))
    additional_notes = models.TextField(blank=True, null=True, verbose_name=_("Additional Notes"))
    
    # Financials
    enrollment_fee = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Enrollment Fee"))
    currency = models.CharField(max_length=5, default='USD', verbose_name=_("Currency")) 
    discount_applied = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name=_("Discount Applied"))
    final_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Final Amount"))
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True, related_name='enrollments', verbose_name=_("Order"))
    
    # Metadata
    enrollment_data = models.JSONField(default=dict, blank=True, verbose_name=_("Enrollment Data"), help_text=_("Additional enrollment metadata"))
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name=_("IP Address"))
    user_agent = models.TextField(blank=True, verbose_name=_("User Agent"))
    
    # Terms
    terms_accepted = models.BooleanField(default=False, verbose_name=_("Terms & Conditions Accepted"))
    terms_accepted_at = models.DateTimeField(blank=True, null=True, verbose_name=_("Terms Accepted At"))
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))
    enrolled_at = models.DateTimeField(blank=True, null=True, verbose_name=_("Enrolled At"))
    completed_at = models.DateTimeField(blank=True, null=True, verbose_name=_("Completed At"))

    class Meta:
        db_table = 'enrollments'
        verbose_name = _("Enrollment")
        verbose_name_plural = _("Enrollments")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['company', 'status']),
            models.Index(fields=['enrollment_type', 'status']),
            models.Index(fields=['enrollment_code']),
            models.Index(fields=['content_type', 'object_id']),
        ]

    def __str__(self):
        return f"{self.enrollment_code} - {self.learner_full_name}"
"""

try:
    with open(target_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    # Check if already present
    content = "".join(lines)
    if "class Enrollment(models.Model):" in content:
        print("Enrollment already exists. Skipping.")
        exit(0)
    
    # Insert imports
    # Find last import line or just insert after line 2
    insert_idx = 0
    for i, line in enumerate(lines):
        if line.startswith('from '):
            insert_idx = i + 1
    
    # Insert new imports
    for imp in reversed(imports_to_add):
        if imp not in content:
            lines.insert(insert_idx, imp + '\n')
            
    # Append models
    lines.append(append_content)
    
    with open(target_file, 'w', encoding='utf-8') as f:
        f.writelines(lines)
        
    print("SUCCESS: Added Enrollments to models.py")

except Exception as e:
    print(f"Error: {e}")
