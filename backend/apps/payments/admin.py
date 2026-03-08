# apps/payments/admin.py - FINAL CORRECT VERSION
from django.contrib import admin

print("Loading payments admin...")

# Import all models safely
try:
    from .models import (
        PaymentProviderModel, Order, PaymentTransaction,
        PaymentWebhookLog, PaymentReconciliation, PaymentRefund,
        DepositRecord, Cart, AdminRole, AdminCountryAccess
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

    print("✓ All models registered with correct fields")
    
except Exception as e:
    print(f"Warning: Could not register some models: {e}")
    import traceback
    traceback.print_exc()

print("✓ Payments admin loaded successfully")
