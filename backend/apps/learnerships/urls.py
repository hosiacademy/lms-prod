from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    LearnershipProgrammeViewSet,
    LearnershipEnrollmentViewSet,
    create_corporate_enrollment,
)

router = DefaultRouter()
router.register(r'programmes', LearnershipProgrammeViewSet, basename='learnership-programme')
router.register(r'enrollments', LearnershipEnrollmentViewSet, basename='learnership-enrollment')

urlpatterns = [
    # Router URLs
    path('', include(router.urls)),
    
    # Corporate enrollment endpoint
    path(
        'enrollments/corporate/',
        create_corporate_enrollment,
        name='create_corporate_enrollment'
    ),
]
