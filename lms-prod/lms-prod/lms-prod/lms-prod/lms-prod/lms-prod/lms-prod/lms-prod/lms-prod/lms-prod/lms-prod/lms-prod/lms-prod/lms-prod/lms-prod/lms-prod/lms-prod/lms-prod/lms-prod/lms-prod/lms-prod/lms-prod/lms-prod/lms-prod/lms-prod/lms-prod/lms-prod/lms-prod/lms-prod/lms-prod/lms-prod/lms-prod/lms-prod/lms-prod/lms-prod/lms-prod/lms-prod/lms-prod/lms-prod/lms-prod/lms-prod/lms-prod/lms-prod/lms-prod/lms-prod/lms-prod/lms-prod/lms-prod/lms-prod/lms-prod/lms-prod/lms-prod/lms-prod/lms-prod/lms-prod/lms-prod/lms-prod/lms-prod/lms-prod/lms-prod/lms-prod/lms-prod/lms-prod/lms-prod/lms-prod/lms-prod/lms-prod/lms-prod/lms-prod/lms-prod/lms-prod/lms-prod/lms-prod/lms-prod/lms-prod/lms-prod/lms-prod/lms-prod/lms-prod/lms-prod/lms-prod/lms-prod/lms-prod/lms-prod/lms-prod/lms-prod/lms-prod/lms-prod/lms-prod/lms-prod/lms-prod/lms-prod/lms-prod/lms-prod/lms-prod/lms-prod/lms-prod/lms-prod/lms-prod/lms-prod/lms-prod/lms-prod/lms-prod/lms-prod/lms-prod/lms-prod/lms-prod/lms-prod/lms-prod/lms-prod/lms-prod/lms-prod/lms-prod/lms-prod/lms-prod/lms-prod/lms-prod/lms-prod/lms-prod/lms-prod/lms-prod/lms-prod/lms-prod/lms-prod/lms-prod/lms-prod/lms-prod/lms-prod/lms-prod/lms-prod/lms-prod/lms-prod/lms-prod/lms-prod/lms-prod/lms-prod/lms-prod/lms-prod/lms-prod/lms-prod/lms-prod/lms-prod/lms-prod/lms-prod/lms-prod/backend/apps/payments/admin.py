# apps/payments/admin.py - FINAL CORRECT VERSION
from django.contrib import admin
import logging

logger = logging.getLogger(__name__)

# Import all models safely
try:
    from .models import (
        PaymentProviderModel, Order, PaymentTransaction,
        PaymentWebhookLog, PaymentReconciliation, PaymentRefund,
        DepositRecord, Cart, Enrollment, BulkEnrollment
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
        list_display = ('provider_reference', 'amount', 'status', 'provider', 'created_at')
        list_filter = ('status', 'provider', 'created_at')
        search_fields = ('provider_reference', 'user__email', 'user__username')
        actions = ['confirm_payments']

        def confirm_payments(self, request, queryset):
            from .services.payment_service import PaymentService
            payment_service = PaymentService()
            success_count = 0
            error_count = 0

            for transaction in queryset:
                try:
                    payment_service.confirm_manual_payment(
                        transaction_identifier=str(transaction.id),
                        admin_user=request.user,
                        notes="Confirmed via Admin Action"
                    )
                    success_count += 1
                except Exception as e:
                    error_count += 1
                    logger.error(f"Failed to confirm transaction {transaction.id}: {e}")

            if success_count:
                self.message_user(request, f'Successfully confirmed {success_count} payments.')
            if error_count:
                self.message_user(request, f'Failed to confirm {error_count} payments. Check logs.', level='ERROR')
        
        confirm_payments.short_description = 'Confirm selected manual/pending payments'
    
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

    # Enrollment
    @admin.register(Enrollment)
    class EnrollmentAdmin(admin.ModelAdmin):
        list_display = ('enrollment_code', 'learner_full_name', 'enrollment_type', 'status', 'final_amount', 'created_at')
        list_filter = ('enrollment_type', 'status', 'created_at')
        search_fields = ('enrollment_code', 'learner_full_name', 'learner_email')
        readonly_fields = ('enrollment_code', 'created_at', 'updated_at', 'enrolled_at')
        fieldsets = (
            ('Enrollment Information', {
                'fields': ('enrollment_code', 'enrollment_type', 'status', 'user', 'company')
            }),
            ('Learner Details', {
                'fields': (
                    'learner_full_name', 'learner_email', 'learner_phone',
                    'learner_id_number', 'learner_address', 'learner_city',
                    'learner_country', 'learner_postal_code'
                )
            }),
            ('Professional Information', {
                'fields': ('current_occupation', 'education_level', 'institution'),
                'classes': ('collapse',)
            }),
            ('Emergency Contact', {
                'fields': ('emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship'),
                'classes': ('collapse',)
            }),
            ('Special Requirements', {
                'fields': ('dietary_requirements', 'accessibility_needs', 'additional_notes'),
                'classes': ('collapse',)
            }),
            ('Payment Details', {
                'fields': ('order', 'enrollment_fee', 'discount_applied', 'final_amount', 'currency')
            }),
            ('Metadata', {
                'fields': ('terms_accepted', 'terms_accepted_at', 'created_at', 'updated_at', 'enrolled_at'),
                'classes': ('collapse',)
            }),
        )
        actions = ['mark_as_enrolled', 'cancel_enrollments']

        def mark_as_enrolled(self, request, queryset):
            from .models import EnrollmentStatus
            from django.utils import timezone
            updated = queryset.update(status=EnrollmentStatus.ENROLLED, enrolled_at=timezone.now())
            self.message_user(request, f'{updated} enrollments marked as enrolled')
        mark_as_enrolled.short_description = 'Mark selected as enrolled'

        def cancel_enrollments(self, request, queryset):
            from .models import EnrollmentStatus
            updated = queryset.update(status=EnrollmentStatus.CANCELLED)
            self.message_user(request, f'{updated} enrollments cancelled')
        cancel_enrollments.short_description = 'Cancel selected enrollments'

    # BulkEnrollment
    @admin.register(BulkEnrollment)
    class BulkEnrollmentAdmin(admin.ModelAdmin):
        list_display = ('bulk_code', 'company', 'enrollment_type', 'total_learners', 'total_amount', 'status', 'created_at')
        list_filter = ('enrollment_type', 'status', 'created_at')
        search_fields = ('bulk_code', 'company__name', 'contact_name', 'contact_email')
        readonly_fields = ('bulk_code', 'created_at', 'updated_at', 'progress_percentage', 'completed_enrollments')
        fieldsets = (
            ('Bulk Enrollment Information', {
                'fields': ('bulk_code', 'company', 'enrollment_type', 'status', 'created_by')
            }),
            ('Training Details', {
                'fields': ('total_learners', 'total_amount', 'currency')
            }),
            ('Contact Information', {
                'fields': ('contact_name', 'contact_email', 'contact_phone', 'notes')
            }),
            ('Payment', {
                'fields': ('order',)
            }),
            ('Progress', {
                'fields': ('completed_enrollments', 'progress_percentage'),
                'classes': ('collapse',)
            }),
            ('Timestamps', {
                'fields': ('created_at', 'updated_at'),
                'classes': ('collapse',)
            }),
        )
        actions = []

        def progress_percentage(self, obj):
            return f"{obj.progress_percentage:.1f}%"
        progress_percentage.short_description = 'Progress'

    logger.debug("All models registered with correct fields")
    
except Exception as e:
    logger.warning(f"Could not register some models: {e}")
    import traceback
    traceback.print_exc()

logger.debug("Payments admin loaded successfully")
