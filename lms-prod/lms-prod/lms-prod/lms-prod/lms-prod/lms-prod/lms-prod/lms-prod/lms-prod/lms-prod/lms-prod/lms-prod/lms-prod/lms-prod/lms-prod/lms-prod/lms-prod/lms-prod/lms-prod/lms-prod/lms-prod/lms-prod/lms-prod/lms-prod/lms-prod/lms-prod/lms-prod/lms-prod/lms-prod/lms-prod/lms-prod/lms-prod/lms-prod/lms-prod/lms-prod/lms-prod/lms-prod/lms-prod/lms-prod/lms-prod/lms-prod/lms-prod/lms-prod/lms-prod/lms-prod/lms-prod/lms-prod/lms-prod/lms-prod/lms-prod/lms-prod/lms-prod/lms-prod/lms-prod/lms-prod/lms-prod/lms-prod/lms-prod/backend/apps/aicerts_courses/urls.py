from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AiCertsCourseViewSet, CustomSelectionCatalogAPIView

router = DefaultRouter()
router.register(r'courses', AiCertsCourseViewSet, basename='aicerts-course')

urlpatterns = [
    path('custom-selection-catalog/', CustomSelectionCatalogAPIView.as_view(), name='custom-selection-catalog'),
    path('', include(router.urls)),
]

