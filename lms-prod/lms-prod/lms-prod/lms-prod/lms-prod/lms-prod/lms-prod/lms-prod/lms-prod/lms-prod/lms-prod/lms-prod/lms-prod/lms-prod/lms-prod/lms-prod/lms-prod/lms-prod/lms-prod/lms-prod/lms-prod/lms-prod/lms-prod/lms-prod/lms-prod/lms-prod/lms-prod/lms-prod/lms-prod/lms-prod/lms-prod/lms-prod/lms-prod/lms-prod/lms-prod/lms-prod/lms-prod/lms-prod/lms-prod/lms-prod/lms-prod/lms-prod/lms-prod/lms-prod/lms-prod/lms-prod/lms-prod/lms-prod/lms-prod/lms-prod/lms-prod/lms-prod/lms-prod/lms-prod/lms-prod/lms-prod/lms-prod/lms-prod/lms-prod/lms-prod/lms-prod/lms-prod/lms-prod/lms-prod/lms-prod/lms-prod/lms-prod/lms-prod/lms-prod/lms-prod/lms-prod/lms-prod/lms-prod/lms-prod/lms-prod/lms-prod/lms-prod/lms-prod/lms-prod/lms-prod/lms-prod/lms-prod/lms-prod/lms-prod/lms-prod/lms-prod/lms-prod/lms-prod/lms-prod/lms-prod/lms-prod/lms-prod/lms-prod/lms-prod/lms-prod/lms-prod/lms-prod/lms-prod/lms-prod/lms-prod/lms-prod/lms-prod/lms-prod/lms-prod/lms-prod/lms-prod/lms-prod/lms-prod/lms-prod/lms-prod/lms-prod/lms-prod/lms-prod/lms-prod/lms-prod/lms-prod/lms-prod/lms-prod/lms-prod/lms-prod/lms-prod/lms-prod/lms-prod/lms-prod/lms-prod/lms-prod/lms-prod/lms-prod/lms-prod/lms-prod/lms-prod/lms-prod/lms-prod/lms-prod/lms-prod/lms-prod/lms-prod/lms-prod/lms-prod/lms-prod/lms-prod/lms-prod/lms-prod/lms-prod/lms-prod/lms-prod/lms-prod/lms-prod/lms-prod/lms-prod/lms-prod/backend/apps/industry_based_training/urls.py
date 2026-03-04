from django.urls import path
from .views import (
    industry_course_list,
    OfferedCoursesByIndustryAPIView,
    ActiveIndustryTrainingAPIView,
    IndustriesListAPIView,
    CertificationLevelsAPIView,
    RolesAPIView,
)

urlpatterns = [
    # HTML view for users
    path('industry/<int:industry_id>/', industry_course_list, name='industry_course_list'),

    # Public API: Offered courses only
    path('industry/<int:industry_id>/offered-courses/',
         OfferedCoursesByIndustryAPIView.as_view(),
         name='api-offered-courses-by-industry'),

    # Public API: Active industry training courses
    path('active-courses/',
         ActiveIndustryTrainingAPIView.as_view(),
         name='api-active-industry-training'),

    # Metadata APIs for filtering
    path('industries/', IndustriesListAPIView.as_view(), name='industries-list'),
    path('certification-levels/', CertificationLevelsAPIView.as_view(), name='certification-levels'),
    path('roles/', RolesAPIView.as_view(), name='roles-list'),
]