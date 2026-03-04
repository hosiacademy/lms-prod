# apps/facilitators/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

# Create a minimal router for now
router = DefaultRouter()
router.register(r'profiles', views.FacilitatorProfileViewSet, basename='facilitator-profile')
router.register(r'assignments', views.CourseAssignmentViewSet, basename='course-assignment')
router.register(r'ratings', views.FacilitatorRatingViewSet, basename='facilitator-rating')
router.register(r'analytics', views.AnalyticsViewSet, basename='facilitator-analytics')
router.register(r'overtime', views.OvertimeRequestViewSet, basename='overtime-request')
router.register(r'earnings', views.EarningsAccrualViewSet, basename='earnings-accrual')
router.register(r'attendance', views.FacilitatorAttendanceViewSet, basename='facilitator-attendance')
router.register(r'schedules', views.AssignmentDailyScheduleViewSet, basename='assignment-schedule')

urlpatterns = [
    path('', include(router.urls)),
]