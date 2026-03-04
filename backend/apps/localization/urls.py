# apps/localization/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    LanguageViewSet,
    CountryViewSet,
    StateViewSet,
    CityViewSet,
    CountryOverrideViewSet,
    LocalizationConfigAPIView,
    LanguageSyncView
)

app_name = 'localization'

# Create router for resource-based endpoints
router = DefaultRouter()
router.register(r'languages', LanguageViewSet, basename='language')
router.register(r'countries', CountryViewSet, basename='country')
router.register(r'states', StateViewSet, basename='state')
router.register(r'cities', CityViewSet, basename='city')
router.register(r'overrides', CountryOverrideViewSet, basename='override')

urlpatterns = [
    # Include all router-generated URLs (e.g., /languages/, /countries/, /overrides/)
    path('', include(router.urls)),

    # Master config endpoint (recommended for Flutter initial load)
    # Supports ?country=ZA&lang=zu
    path('config/', LocalizationConfigAPIView.as_view(), name='localization-config'),

    # Admin-only sync endpoint (future language pack sync)
    path('sync/', LanguageSyncView.as_view(), name='language-sync'),  # POST
]