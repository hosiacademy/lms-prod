from rest_framework import viewsets, filters, generics
from rest_framework.permissions import AllowAny  # ← Import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from .models import AiCertsCourse
from .serializers import (
    AiCertsCourseSerializer,
    AiCertsCourseListSerializer,
    CustomSelectionCatalogSerializer,
)
from .filters import AiCertsCourseFilter

class AiCertsCourseViewSet(viewsets.ModelViewSet):
    """API endpoint for AICerts courses with enhanced filtering"""
    queryset = AiCertsCourse.objects.all()
    serializer_class = AiCertsCourseSerializer
    permission_classes = [AllowAny]  # ← CHANGED: Now public / no auth required
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = AiCertsCourseFilter  # Use custom filter class
    search_fields = ['fullname', 'shortname', 'summary', 'category_name']
    ordering_fields = ['last_synced', 'fullname', 'price_individual', 'price_package', 'category_name']
    ordering = ['-last_synced']
    
    def get_serializer_class(self):
        """Use different serializers for list vs detail"""
        if self.action == 'list':
            return AiCertsCourseListSerializer
        return AiCertsCourseSerializer


class CustomSelectionCatalogAPIView(generics.ListAPIView):
    """
    Public API endpoint for Custom Selection enrollment catalog.
    
    Returns all available courses for custom selection with:
    - Fixed USD 100 pricing
    - Localized pricing based on IP/country
    - Online-only courses (no physical option)
    
    URL: GET /api/v1/aicerts/custom-selection-catalog/
    Query params:
        - country: ISO country code (optional, auto-detected from IP)
        - search: Search in title, description, categories
        - category: Filter by category name
    """
    
    serializer_class = CustomSelectionCatalogSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'shortname', 'summary', 'description', 'category_name']
    ordering_fields = ['title', 'last_synced', 'category_name']
    ordering = ['title']
    
    def get_queryset(self):
        """Return all offered courses for custom selection"""
        queryset = AiCertsCourse.objects.filter(is_offered=True)
        
        # Optional category filter
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category_name__icontains=category)
        
        return queryset.select_related().order_by('title')