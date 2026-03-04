
import os

target_file = r'c:\Users\HosiTech\lms-monorepo\backend\apps\payments\models.py'

# The content to append
append_content = """

class PaymentReference(models.Model):
    reference = models.CharField(max_length=50, unique=True, db_index=True, verbose_name=_("Reference Number"), help_text=_("Unique payment reference (e.g., HOSI-MCLASS-20270204-001)"))
    training_type = models.CharField(max_length=50, verbose_name=_("Training Type"), help_text=_("masterclass, learnership, industry_training, custom_selection"))
    training_id = models.IntegerField(verbose_name=_("Training ID"), help_text=_("ID of the training program"))
    training_title = models.CharField(max_length=255, verbose_name=_("Training Title"))
    training_date = models.DateField(null=True, blank=True, verbose_name=_("Training Start Date"), help_text=_("When the training begins (if applicable)"))
    learner_name = models.CharField(max_length=255, verbose_name=_("Learner Name"))
    learner_email = models.EmailField(verbose_name=_("Learner Email"))
    learner_phone = models.CharField(max_length=20, verbose_name=_("Learner Phone"))
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Amount"))
    currency = models.CharField(max_length=5, choices=Currency.choices, default=Currency.USD, verbose_name=_("Currency"))
    generated_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Generated At"))
    payment_deadline = models.DateTimeField(verbose_name=_("Payment Deadline"), help_text=_("7 working days from generation OR before training start date"))
    status = models.CharField(max_length=20, default='pending', choices=[
        ('pending', 'Pending Payment'),
        ('paid', 'Payment Received'),
        ('verified', 'Payment Verified'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], verbose_name=_("Status"))
    company_name = models.CharField(max_length=255, blank=True, verbose_name=_("Company Name"))
    company_registration = models.CharField(max_length=100, blank=True, verbose_name=_("Company Registration Number"))
    company_tax_number = models.CharField(max_length=100, blank=True, verbose_name=_("Tax/VAT Number"))
    company_address = models.TextField(blank=True, verbose_name=_("Company Address"))
    company_postal_code = models.CharField(max_length=20, blank=True, verbose_name=_("Postal Code"))
    billing_contact_name = models.CharField(max_length=255, blank=True, verbose_name=_("Billing Contact Name"))
    billing_contact_email = models.EmailField(blank=True, verbose_name=_("Billing Contact Email"))
    billing_contact_phone = models.CharField(max_length=20, blank=True, verbose_name=_("Billing Contact Phone"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("Metadata"), help_text=_("Additional payment reference data"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))

    class Meta:
        db_table = 'payment_references'
        verbose_name = _("Payment Reference")
        verbose_name_plural = _("Payment References")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['reference']),
            models.Index(fields=['status', 'payment_deadline']),
            models.Index(fields=['learner_email']),
        ]

    def __str__(self):
        return f"{self.reference} - {self.learner_email}"


class AdminRole(models.Model):
    role_type = models.CharField(max_length=50, choices=[
        ('payment_admin', 'Payment Admin'),
        ('hr_admin', 'HR Admin'),
        ('executive_admin', 'Executive Admin'),
    ], verbose_name=_("Role Type"))
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='admin_roles', verbose_name=_("User"))
    is_active = models.BooleanField(default=True, verbose_name=_("Active"), help_text=_("Whether this admin role is currently active"))
    permissions = models.JSONField(default=dict, blank=True, verbose_name=_("Custom Permissions"), help_text=_("Additional role-specific permissions"))
    assigned_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Assigned At"))
    assigned_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_admin_roles', verbose_name=_("Assigned By"))
    revoked_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Revoked At"))
    revoked_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='revoked_admin_roles', verbose_name=_("Revoked By"))
    revocation_reason = models.TextField(blank=True, verbose_name=_("Revocation Reason"))
    notes = models.TextField(blank=True, verbose_name=_("Notes"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))

    class Meta:
        db_table = 'admin_roles'
        verbose_name = _("Admin Role")
        verbose_name_plural = _("Admin Roles")
        unique_together = ['user', 'role_type']
        ordering = ['role_type', 'user']
        indexes = [
            models.Index(fields=['user', 'role_type', 'is_active']),
        ]

    def __str__(self):
        return f"{self.user} - {self.role_type}"

    @classmethod
    def is_payment_admin(cls, user):
        if not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        return cls.objects.filter(user=user, role_type='payment_admin', is_active=True).exists()

    @classmethod
    def is_hr_admin(cls, user):
        if not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        return cls.objects.filter(user=user, role_type='hr_admin', is_active=True).exists()

    @classmethod
    def is_executive_admin(cls, user):
        if not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        return cls.objects.filter(user=user, role_type='executive_admin', is_active=True).exists()
"""

# Read existing content safely
with open(target_file, 'rb') as f:
    content = f.read()

# Find the end of clean content (DepositRecord)
# We know DepositRecord ends around line 918
marker = b'class DepositRecord(models.Model):'
idx = content.find(marker)

if idx == -1:
    print("Could not find DepositRecord marker. Aborting.")
    exit(1)

# Find end of DepositRecord class in this block
# A simple heuristic: find the NEXT uncommented "class " definition or EOF
# But DepositRecord is the LAST class currently.
# So we can keep everything up to the garbage at the end.

# The garbage likely starts where `tmp_models_append.py` was appended.
# We can just look for `PaymentReference` if it was partially written?
# No, easier: find the end of `DepositRecord`.

# Let's truncate at the point where we find unexpected null bytes or just rewrite the file up to a safe point.
# But simply rewriting the file by cutting off anything after `DepositRecord`'s end is safer.

# Let's search for the end of DepositRecord by indentation.
# DepositRecord starts at `idx`.
# We can find the next blank lines after it.

# Alternatively, assume the file was valid up to around 44457 bytes.
# Let's decode as utf-8 up to error.
try:
    decoded = content.decode('utf-8')
    # If successful, maybe the garbage is just at the very end
    # Or maybe it contains valid utf-8 but invalid python (null bytes are valid utf-8 usually 0x00)
    if '\x00' in decoded:
        print("Found null bytes. Truncating at first null byte.")
        decoded = decoded.split('\x00')[0]
    
    # Check if PaymentReference is already there
    if 'class PaymentReference' in decoded:
        # Check if it is complete
        pass # assume we want to replace it anyway
    
    # We want to remove any partial append
    # Finding the end of DepositRecord
    split_marker = "class DepositRecord(models.Model):"
    parts = decoded.split(split_marker)
    if len(parts) < 2:
        print("Error finding split marker")
        exit(1)
        
    pre_part = parts[0]
    deposit_record_part = parts[1]
    
    # The deposit record part goes until end of file or something else
    # We want to keep DepositRecord but cut off after it.
    # DepositRecord ends with the models.py content we saw earlier.
    
    clean_content = pre_part + split_marker + deposit_record_part
    
    # Remove any existing broken appended content
    clean_content = clean_content.split('class PaymentReference')[0]
    clean_content = clean_content.split('class AdminRole')[0]
    
    # Write back clean content + new content
    with open(target_file, 'w', encoding='utf-8') as f:
        f.write(clean_content)
        f.write(append_content)
        
    print("SUCCESS: Fixed models.py")

except Exception as e:
    print(f"Error processing file: {e}")
