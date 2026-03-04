# apps/learnerships/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    LearnershipProgrammeViewSet,
    LearnershipEnrollmentViewSet,
    PrerequisiteEvidenceViewSet,
    AfricanCityAutocomplete,
    CourseAutocomplete,          # For provider → courses chaining
    CityAutocomplete,            # For countries → cities chaining
    IndustryCourseListView,
    AfricanCountryViewSet,
    AfricanCityViewSet,
)

# Create router for ViewSets
router = DefaultRouter()
router.register(r'programmes', LearnershipProgrammeViewSet, basename='learnership-programme')
router.register(r'enrollments', LearnershipEnrollmentViewSet, basename='learnership-enrollment')
router.register(r'evidence', PrerequisiteEvidenceViewSet, basename='prerequisite-evidence')
router.register(r'countries', AfricanCountryViewSet, basename='african-country')
router.register(r'cities', AfricanCityViewSet, basename='african-city')

urlpatterns = [
    # API endpoints - Router URLs (already prefixed with /api/v1/learnerships/ from main urls.py)
    path('', include(router.urls)),

    # Admin autocomplete for chained country → city (single country, used by learnerships_admin.js)
    path('admin/africancity/autocomplete/',
         AfricanCityAutocomplete.as_view(),
         name='african-city-autocomplete'),

    # Admin autocomplete for chained provider → courses (used by learnerships_admin.js)
    path('admin/course/autocomplete/',
         CourseAutocomplete.as_view(),
         name='course-autocomplete'),

    # Admin autocomplete for chained countries → cities (multiple countries, used by learnerships_admin.js)
    path('admin/city/autocomplete/',
         CityAutocomplete.as_view(),
         name='city-autocomplete'),

    # Optional: Industry-specific course list (aligned with industry_based_training app)
    path('industry/<int:industry_id>/courses/',
         IndustryCourseListView.as_view(),
         name='industry-course-list'),
]