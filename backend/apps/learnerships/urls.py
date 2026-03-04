from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import LearnershipProgrammeViewSet, LearnershipEnrollmentViewSet

router = DefaultRouter()
router.register(r'programmes', LearnershipProgrammeViewSet, basename='learnership-programme')
router.register(r'enrollments', LearnershipEnrollmentViewSet, basename='learnership-enrollment')

urlpatterns = router.urls
