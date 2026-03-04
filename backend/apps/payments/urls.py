# apps/payments/urls.py
from django.urls import path, include

# Import from the views package
from .views import (
    AvailableProvidersView,
    InitiatePaymentView,
    VerifyPaymentView,
    PaymentCallbackView,
    RefundPaymentView,
    DetectLocationView,
    provider_webhook,
    country_webhook,
    simulate_payment_success
)
from .admin_views import (
    get_admin_payments, verify_payment, get_operational_admin_data,
    verify_provisional_enrollment, get_executive_analytics,
    get_sales_marketing_analytics, get_hr_dashboard_data,
    get_instructor_payroll_data, update_instructor_rate
)

urlpatterns = [
    # Payment endpoints
    path('providers/', AvailableProvidersView.as_view(), name='available_providers'),
    path('initiate/', InitiatePaymentView.as_view(), name='initiate_payment'),
    path('verify/<str:transaction_id>/', VerifyPaymentView.as_view(), name='verify_payment'),
    path('callback/<uuid:transaction_id>/', PaymentCallbackView.as_view(), name='payment_callback'),
    path('refund/<uuid:transaction_id>/', RefundPaymentView.as_view(), name='refund_payment'),
    path('detect-location/', DetectLocationView.as_view(), name='detect_location'),
    path('simulate-success/<str:transaction_id>/', simulate_payment_success, name='simulate_payment_success'),

    # Enrollment endpoints (direct under payments)
    path('', include('apps.payments.enrollment_urls')),

    # Webhook endpoints
    path('webhooks/<str:provider_code>/', provider_webhook, name='provider_webhook'),
    path('webhooks/<str:provider_code>/<str:country_code>/', country_webhook, name='country_webhook'),

    # Admin endpoints
    path('admin/payments/', get_admin_payments, name='admin_payments'),
    path('admin/payments/<int:payment_id>/verify/', verify_payment, name='verify_payment_admin'),
    path('admin/operations/', get_operational_admin_data, name='admin_operations'),
    path('admin/enrollments/<int:enrollment_id>/verify/', verify_provisional_enrollment, name='verify_enrollment'),
    
    path('admin/executive/analytics/', get_executive_analytics, name='executive_analytics'),
    path('admin/sales-marketing/analytics/', get_sales_marketing_analytics, name='sales_marketing_analytics'),
    
    path('admin/hr/dashboard/', get_hr_dashboard_data, name='hr_dashboard'),
    path('admin/hr/payroll/instructors/', get_instructor_payroll_data, name='hr_instructors'),
    path('admin/hr/payroll/instructors/<int:user_id>/rate/', update_instructor_rate, name='update_instructor_rate'),
]
