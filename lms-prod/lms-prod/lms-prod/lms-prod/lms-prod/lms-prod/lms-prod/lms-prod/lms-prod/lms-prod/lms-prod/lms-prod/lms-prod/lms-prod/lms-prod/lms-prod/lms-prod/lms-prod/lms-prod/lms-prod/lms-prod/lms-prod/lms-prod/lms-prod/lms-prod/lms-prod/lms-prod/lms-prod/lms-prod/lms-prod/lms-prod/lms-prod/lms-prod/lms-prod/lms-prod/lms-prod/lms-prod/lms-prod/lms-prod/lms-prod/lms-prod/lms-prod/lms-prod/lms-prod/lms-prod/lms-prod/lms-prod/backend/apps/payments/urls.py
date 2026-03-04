# apps/payments/urls.py
from django.urls import path, include

# Import from the views package
from .views import (
    AvailableProvidersView,
    InitiatePaymentView,
    VerifyPaymentView,
    PaymentCallbackView,
    RefundPaymentView,
    provider_webhook,
    country_webhook
)

# Import pricing views
from .pricing_views import (
    get_localized_pricing,
    get_exchange_rates,
    detect_location
)

# Import admin views
from .admin_views import (
    get_admin_payments,
    verify_payment as admin_verify_payment,
    get_operational_admin_data,
    get_hr_dashboard_data,
    verify_provisional_enrollment,
    get_executive_analytics,
    get_sales_marketing_analytics,
    get_instructor_payroll_data,
    update_instructor_rate
)

urlpatterns = [
    # Enrollment endpoints (MUST come before payment)
    path('', include('apps.payments.enrollment_urls')),

    # Pricing endpoints (IP-based currency conversion)
    path('pricing/<str:content_type>/<int:object_id>/', get_localized_pricing, name='localized_pricing'),
    path('exchange-rates/', get_exchange_rates, name='exchange_rates'),
    path('detect-location/', detect_location, name='detect_location'),

    # Payment endpoints
    path('providers/', AvailableProvidersView.as_view(), name='available_providers'),
    path('initiate/', InitiatePaymentView.as_view(), name='initiate_payment'),
    path('verify/<str:transaction_id>/', VerifyPaymentView.as_view(), name='verify_payment'),
    path('callback/<uuid:transaction_id>/', PaymentCallbackView.as_view(), name='payment_callback'),
    path('refund/<uuid:transaction_id>/', RefundPaymentView.as_view(), name='refund_payment'),

    # Webhook endpoints - Provider specific
    path('webhooks/<str:provider_code>/', provider_webhook, name='provider_webhook'),
    path('webhooks/<str:provider_code>/<str:country_code>/', country_webhook, name='country_webhook'),
    
    # Additional webhook endpoints for all providers
    path('webhooks/flutterwave/', provider_webhook, {'provider_code': 'flutterwave'}, name='flutterwave_webhook'),
    path('webhooks/paystack/', provider_webhook, {'provider_code': 'paystack'}, name='paystack_webhook'),
    path('webhooks/stripe/', provider_webhook, {'provider_code': 'stripe'}, name='stripe_webhook'),
    path('webhooks/mpesa/', provider_webhook, {'provider_code': 'mpesa'}, name='mpesa_webhook'),
    path('webhooks/mtn-momo/', provider_webhook, {'provider_code': 'mtn_momo'}, name='mtn_momo_webhook'),
    path('webhooks/orange-money/', provider_webhook, {'provider_code': 'orange_money'}, name='orange_money_webhook'),

    # Admin endpoints
    path('admin/payments/', get_admin_payments, name='admin_payments'),
    path('admin/payments/<str:payment_id>/verify/', admin_verify_payment, name='admin_verify_payment'),
    
    # Operations (Learners/Enrollments) - Accessible by Payment Admin
    path('admin/operations/data/', get_operational_admin_data, name='operational_admin_data'),
    path('admin/operations/provisional/<int:enrollment_id>/verify/', verify_provisional_enrollment, name='verify_provisional_enrollment_ops'),

    # HR (Personnel/Instructors) - Accessible by HR Admin
    path('admin/hr/dashboard/', get_hr_dashboard_data, name='hr_dashboard_data'),
    path('admin/hr/payroll/instructors/', get_instructor_payroll_data, name='instructor_payroll'),
    path('admin/hr/payroll/instructors/<int:user_id>/rate/', update_instructor_rate, name='update_instructor_rate'),
    
    # Executive & Sales
    path('admin/executive/analytics/', get_executive_analytics, name='executive_analytics'),
    path('admin/sales-marketing/analytics/', get_sales_marketing_analytics, name='sales_marketing_analytics'),
]
