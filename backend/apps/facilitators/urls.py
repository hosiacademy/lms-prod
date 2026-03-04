# apps/facilitators/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter

# Temporarily comment out views to get migrations working
from . import views
from .views_instructor_application import (
    InstructorApplicationViewSet,
    InstructorStatusViewSet,
    InstructorAnalyticsViewSet
)

# Create a minimal router for now
from apps.payments.admin_views import get_executive_analytics
# Create a minimal router for now
router = DefaultRouter()
router.register(r'profiles', views.FacilitatorProfileViewSet, basename='facilitator-profile')
router.register(r'assignments', views.CourseAssignmentViewSet, basename='course-assignment')
router.register(r'ratings', views.FacilitatorRatingViewSet, basename='facilitator-rating')
router.register(r'analytics', views.AnalyticsViewSet, basename='facilitator-analytics')

# Instructor Application URLs
app_router = DefaultRouter()
app_router.register(r'applications', InstructorApplicationViewSet, basename='instructor-application')
app_router.register(r'instructor-status', InstructorStatusViewSet, basename='instructor-status')
app_router.register(r'instructor-analytics', InstructorAnalyticsViewSet, basename='instructor-analytics')

urlpatterns = [
    path('analytics/executive-insights/', get_executive_analytics, name='executive-insights'),
    path('', include(router.urls)),
    path('', include(app_router.urls)),
]