# apps/localization/urls.py
"""
Localization API URLs

Includes:
- Language catalogue
- Country list
- Country overrides
- Splash screen greetings (with holiday awareness)
- Holiday information
- Localized promotions
- Localized announcements
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    LanguageViewSet,
    CountryViewSet,
    CountryOverrideViewSet,
    LocalizationConfigAPIView,
    LanguageSyncView,
    SplashScreenGreetingAPIView,
    TodaysHolidaysAPIView,
    UpcomingHolidaysAPIView,
    LocalizedPromotionsAPIView,
    LocalizedAnnouncementsAPIView,
    CountryListAPIView,
    StateListAPIView,
    CityListAPIView
)

app_name = 'localization'

# Create router for resource-based endpoints
router = DefaultRouter()
router.register(r'languages', LanguageViewSet, basename='language')
router.register(r'countries', CountryViewSet, basename='country')
router.register(r'overrides', CountryOverrideViewSet, basename='override')

urlpatterns = [
    # Include all router-generated URLs (e.g., /languages/, /countries/, /overrides/)
    path('', include(router.urls)),

    # Master config endpoint (recommended for Flutter initial load)
    # Supports ?country=ZA&lang=zu
    path('config/', LocalizationConfigAPIView.as_view(), name='localization-config'),

    # Admin-only sync endpoint (future language pack sync)
    path('sync/', LanguageSyncView.as_view(), name='language-sync'),  # POST

    # Splash screen greeting (with holiday awareness)
    path('splash-greeting/', SplashScreenGreetingAPIView.as_view(), name='splash-greeting'),

    # Holiday information
    path('today-holidays/', TodaysHolidaysAPIView.as_view(), name='today-holidays'),
    path('upcoming-holidays/', UpcomingHolidaysAPIView.as_view(), name='upcoming-holidays'),

    # Localized promotions and announcements
    path('promotions/', LocalizedPromotionsAPIView.as_view(), name='promotions'),
    path('announcements/', LocalizedAnnouncementsAPIView.as_view(), name='announcements'),

    # Cascading location selection (for signup/profile forms)
    path('location/countries/', CountryListAPIView.as_view(), name='location-countries'),
    path('location/states/', StateListAPIView.as_view(), name='location-states'),
    path('location/cities/', CityListAPIView.as_view(), name='location-cities'),
]