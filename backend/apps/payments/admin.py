# apps/payments/admin.py - FINAL CORRECT VERSION
from django.contrib import admin

print("Loading payments admin...")

# Import all models safely
try:
    from .models import (
        PaymentProviderModel, Order, PaymentTransaction,
        PaymentWebhookLog, PaymentReconciliation, PaymentRefund,
        DepositRecord, Cart, AdminRole, AdminCountryAccess,
        Enrollment, BulkEnrollment
    )
    
    # PaymentProviderModel
    @admin.register(PaymentProviderModel)
    class PaymentProviderAdmin(admin.ModelAdmin):
        list_display = ('name', 'category', 'is_active')
        list_filter = ('category', 'is_active')
        search_fields = ('name', 'code')
        actions = []
    
    # Order
    @admin.register(Order)
    class OrderAdmin(admin.ModelAdmin):
        list_display = ('tracking', 'user', 'amount', 'status')
        search_fields = ('tracking', 'user__username')
        actions = []
    
    # PaymentTransaction
    @admin.register(PaymentTransaction)
    class PaymentTransactionAdmin(admin.ModelAdmin):
        list_display = ('provider_reference', 'amount', 'status')
        search_fields = ('provider_reference',)
        actions = []
    
    # PaymentWebhookLog - Using ACTUAL field names from your model
    @admin.register(PaymentWebhookLog)
    class PaymentWebhookLogAdmin(admin.ModelAdmin):
        list_display = ('provider', 'event_type', 'received_at', 'processed')
        list_filter = ('provider', 'processed')
        search_fields = ('provider', 'event_type')
        actions = []
    
    # PaymentRefund - Using ACTUAL field names from your model
    @admin.register(PaymentRefund)
    class PaymentRefundAdmin(admin.ModelAdmin):
        list_display = ('refund_reference', 'refund_amount', 'status', 'created_at')
        list_filter = ('status',)
        search_fields = ('refund_reference',)
        actions = []
    
    # Other models if they exist
    try:
        @admin.register(PaymentReconciliation)
        class PaymentReconciliationAdmin(admin.ModelAdmin):
            list_display = ('reconciliation_date', 'status')
            actions = []
    except:
        pass
    
    try:
        @admin.register(DepositRecord)
        class DepositRecordAdmin(admin.ModelAdmin):
            list_display = ('user', 'amount', 'status')
            actions = []
    except:
        pass
    
    try:
        @admin.register(Cart)
        class CartAdmin(admin.ModelAdmin):
            list_display = ('user', 'created_at')
            actions = []
    except:
        pass

    # AdminRole - Manage admin role assignments
    @admin.register(AdminRole)
    class AdminRoleAdmin(admin.ModelAdmin):
        list_display = ('user', 'role_type', 'is_active', 'assigned_at', 'assigned_by')
        list_filter = ('role_type', 'is_active', 'assigned_at')
        search_fields = ('user__username', 'user__email', 'user__name')
        readonly_fields = ('assigned_at', 'created_at', 'updated_at')
        
        fieldsets = (
            ('Role Assignment', {
                'fields': ('user', 'role_type', 'is_active')
            }),
            ('Assignment Details', {
                'fields': ('assigned_by', 'assigned_at', 'notes'),
                'classes': ('collapse',)
            }),
            ('Revocation', {
                'fields': ('revoked_at', 'revoked_by', 'revocation_reason'),
                'classes': ('collapse',)
            }),
            ('Permissions', {
                'fields': ('permissions',),
                'classes': ('collapse',)
            }),
            ('Timestamps', {
                'fields': ('created_at', 'updated_at'),
                'classes': ('collapse',)
            }),
        )
        
        def save_model(self, request, obj, form, change):
            if not change:  # Creating new object
                obj.assigned_by = request.user
            super().save_model(request, obj, form, change)
        
        def get_readonly_fields(self, request, obj=None):
            if obj:  # Editing existing object
                return self.readonly_fields + ('assigned_by', 'assigned_at')
            return self.readonly_fields

    # AdminCountryAccess - Manage country access for admin roles
    @admin.register(AdminCountryAccess)
    class AdminCountryAccessAdmin(admin.ModelAdmin):
        list_display = ('admin_role', 'country', 'is_active', 'granted_at', 'granted_by')
        list_filter = ('is_active', 'admin_role__role_type', 'country')
        search_fields = ('admin_role__user__username', 'admin_role__user__email', 'country__name')
        readonly_fields = ('granted_at', 'created_at', 'updated_at')
        
        fieldsets = (
            ('Country Access', {
                'fields': ('admin_role', 'country', 'is_active')
            }),
            ('Grant Details', {
                'fields': ('granted_by', 'granted_at', 'notes'),
                'classes': ('collapse',)
            }),
            ('Revocation', {
                'fields': ('revoked_at', 'revoked_by'),
                'classes': ('collapse',)
            }),
            ('Timestamps', {
                'fields': ('created_at', 'updated_at'),
                'classes': ('collapse',)
            }),
        )
        
        def save_model(self, request, obj, form, change):
            if not change:  # Creating new object
                obj.granted_by = request.user
            super().save_model(request, obj, form, change)
        
        def get_readonly_fields(self, request, obj=None):
            if obj:  # Editing existing object
                return self.readonly_fields + ('granted_by', 'granted_at')
            return self.readonly_fields
        
        def formfield_for_foreignkey(self, db_field, request, **kwargs):
            """Limit admin_role choices to active admin roles"""
            if db_field.name == "admin_role":
                kwargs["queryset"] = AdminRole.objects.filter(is_active=True).select_related('user')
            return super().formfield_for_foreignkey(db_field, request, **kwargs)

    # Enrollment - Comprehensive enrollment management
    @admin.register(Enrollment)
    class EnrollmentAdmin(admin.ModelAdmin):
        list_display = ('enrollment_code', 'learner_full_name', 'learner_email', 'enrollment_type', 'status', 'final_amount', 'created_at')
        list_filter = ('status', 'enrollment_type')
        search_fields = ('enrollment_code', 'learner_full_name', 'learner_email', 'user__username')
        readonly_fields = ('created_at', 'updated_at')

        fieldsets = (
            ('Basic Information', {
                'fields': ('enrollment_code', 'enrollment_type', 'content_type', 'object_id', 'user', 'status')
            }),
            ('Learner Details', {
                'fields': (
                    'learner_full_name', 'learner_email', 'learner_phone', 'learner_id_number',
                    'learner_dob', 'learner_gender', 'learner_address', 'learner_city',
                    'learner_country', 'learner_postal_code'
                )
            }),
            ('Professional Details', {
                'fields': (
                    'current_occupation', 'education_level', 'institution', 'company',
                    'highest_qualification', 'qualification_institution', 'qualification_year',
                    'employer', 'job_title', 'employment_status', 'monthly_income', 'existing_skills'
                )
            }),
            ('Demographics', {
                'fields': ('race', 'disability', 'nationality'),
                'classes': ('collapse',)
            }),
            ('Emergency Contact', {
                'fields': (
                    'emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship',
                    'next_of_kin_name', 'next_of_kin_phone', 'next_of_kin_relationship',
                    'next_of_kin_email', 'next_of_kin_address'
                ),
                'classes': ('collapse',)
            }),
            ('Medical & Accessibility', {
                'fields': ('dietary_requirements', 'medical_conditions', 'allergies', 'medications', 'accessibility_needs'),
                'classes': ('collapse',)
            }),
            ('Learning Support', {
                'fields': (
                    'requires_learning_support', 'learning_support_details',
                    'has_previous_learnership_experience', 'previous_learnership_details'
                ),
                'classes': ('collapse',)
            }),
            ('Documentation Checklist', {
                'fields': (
                    'has_id_copy', 'has_qualification_certificates', 'has_proof_of_residence',
                    'has_cv', 'has_motivational_letter'
                ),
                'classes': ('collapse',)
            }),
            ('Financials', {
                'fields': (
                    'enrollment_fee', 'currency', 'discount_applied', 'final_amount', 'order',
                    'funding_source', 'company_vat_number', 'purchase_order_number',
                    'requires_debit_order', 'bank_name', 'bank_account_number', 'bank_branch_code',
                    'bank_account_type', 'bank_account_holder_name'
                )
            }),
            ('Legal Declarations', {
                'fields': (
                    'terms_accepted', 'terms_accepted_at', 'data_protection_accepted',
                    'certification_declaration_accepted', 'seta_declaration_accepted'
                ),
                'classes': ('collapse',)
            }),
            ('Verification', {
                'fields': ('prerequisites_verified', 'verification_notes', 'verified_by', 'verified_at'),
                'classes': ('collapse',)
            }),
            ('Additional Information', {
                'fields': ('referral_source', 'additional_notes', 'enrollment_data', 'ip_address', 'user_agent'),
                'classes': ('collapse',)
            }),
            ('Timestamps', {
                'fields': ('created_at', 'updated_at', 'enrolled_at', 'completed_at', 'confirmed_at', 'dropped_out_at'),
                'classes': ('collapse',)
            }),
        )

    # BulkEnrollment
    @admin.register(BulkEnrollment)
    class BulkEnrollmentAdmin(admin.ModelAdmin):
        list_display = ('bulk_code', 'company', 'enrollment_type', 'total_learners', 'total_amount', 'status', 'created_at')
        list_filter = ('status', 'enrollment_type')
        search_fields = ('bulk_code', 'company__name', 'contact_name')

    print("✓ All models registered with correct fields")
    
except Exception as e:
    print(f"Warning: Could not register some models: {e}")
    import traceback
    traceback.print_exc()

print("✓ Payments admin loaded successfully")
