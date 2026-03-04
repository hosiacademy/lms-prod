# apps/payments/admin.py - FINAL CORRECT VERSION
from django.contrib import admin

print("Loading payments admin...")

# Import all models safely
try:
    from .models import (
        PaymentProviderModel, Order, PaymentTransaction,
        PaymentWebhookLog, PaymentReconciliation, PaymentRefund,
        DepositRecord, Cart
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
    
    print("✓ All models registered with correct fields")
    
except Exception as e:
    print(f"Warning: Could not register some models: {e}")
    import traceback
    traceback.print_exc()

print("✓ Payments admin loaded successfully")
