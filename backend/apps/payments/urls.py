# backend/apps/payments/urls.py

from django.urls import path, include
from .views.payment_views import (
    DetectLocationView,
    ExchangeRatesView,
    VerifyPaymentView,
    PaymentCallbackView,
)
from .views import InitiatePaymentView
from .views.webhook_views import provider_webhook
from .views.payment_provider_views import GetAvailablePaymentProvidersView, GetProvidersByCategoryView
from .views.country_views import CountryProvidersView
from .views.african_banks_views import GetAfricanBanksView, ListAfricanCountriesView
from .api_views import (
    payment_admin_operations_data,
    payment_admin_marketing_analytics,
    payment_admin_sales_analytics,
)
from .executive_views import (
    executive_dashboard_analytics,
    executive_financial_insights,
    executive_country_comparison,
)

urlpatterns = [
    # Payment Verification (FIX: Add missing verify endpoint)
    path(
        'verify/<str:transaction_id>/',
        VerifyPaymentView.as_view(),
        name='verify-payment',
    ),

    # Payment Callback
    path(
        'callback/<str:transaction_id>/',
        PaymentCallbackView.as_view(),
        name='payment-callback',
    ),

    # Enrollments endpoint (FIX: Include at root so /api/v1/payments/enrollments/ works)
    # The router in enrollment_urls.py registers 'enrollments/', so including at '' makes it
    # accessible at /api/v1/payments/enrollments/
    path(
        '',
        include('apps.payments.enrollment_urls'),
    ),

    # African Banks Database (NEW)
    path(
        'african-banks/',
        GetAfricanBanksView.as_view(),
        name='african-banks',
    ),
    path(
        'african-countries/',
        ListAfricanCountriesView.as_view(),
        name='african-countries',
    ),

    # Payment Initiation
    path(
        'initiate/',
        InitiatePaymentView.as_view(),
        name='initiate-payment',
    ),

    # Get Available Payment Providers (with country detection)
    path(
        'providers/',
        GetAvailablePaymentProvidersView.as_view(),
        name='available-providers',
    ),

    # Get Providers by Payment Category
    path(
        'providers-by-category/',
        GetProvidersByCategoryView.as_view(),
        name='providers-by-category',
    ),

    # Get Providers by Country (alternative endpoint)
    path(
        'providers-list/',
        CountryProvidersView.as_view(),
        name='providers-list',
    ),

    # Webhooks
    path(
        'webhooks/<str:provider_code>/',
        provider_webhook,
        name='provider-webhook',
    ),

    # IP-based Currency Detection
    path(
        'detect-location/',
        DetectLocationView.as_view(),
        name='detect-location',
    ),

    # Exchange Rates
    path(
        'exchange-rates/',
        ExchangeRatesView.as_view(),
        name='exchange-rates',
    ),

    # Payment Admin Dashboard APIs
    path(
        'admin/operations/data/',
        payment_admin_operations_data,
        name='payment-admin-operations-data',
    ),
    path(
        'admin/marketing/analytics/',
        payment_admin_marketing_analytics,
        name='payment-admin-marketing-analytics',
    ),
    path(
        'admin/sales/analytics/',
        payment_admin_sales_analytics,
        name='payment-admin-sales-analytics',
    ),

    # Executive Dashboard APIs
    path(
        'admin/executive/dashboard/',
        executive_dashboard_analytics,
        name='executive-dashboard-analytics',
    ),
    path(
        'admin/executive/financial-insights/',
        executive_financial_insights,
        name='executive-financial-insights',
    ),
    path(
        'admin/executive/country-comparison/',
        executive_country_comparison,
        name='executive-country-comparison',
    ),
]
