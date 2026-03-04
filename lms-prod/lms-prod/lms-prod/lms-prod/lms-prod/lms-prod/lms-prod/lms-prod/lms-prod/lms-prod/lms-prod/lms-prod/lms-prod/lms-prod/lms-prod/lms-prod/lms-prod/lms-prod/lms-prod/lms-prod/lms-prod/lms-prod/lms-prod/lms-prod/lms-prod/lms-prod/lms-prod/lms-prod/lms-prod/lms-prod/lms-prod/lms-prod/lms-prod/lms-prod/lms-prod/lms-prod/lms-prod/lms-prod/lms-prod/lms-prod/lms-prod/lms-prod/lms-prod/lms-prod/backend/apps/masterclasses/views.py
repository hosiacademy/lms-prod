# apps/masterclasses/views.py
from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Masterclass
from .serializers import MasterclassSerializer, MasterclassListSerializer
from .filters import MasterclassFilter


class MasterclassViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Masterclasses with comprehensive filtering.

    Supports filtering by:
    - Geographic location (country, city, venue)
    - Date ranges (start/end dates, upcoming/ongoing/past)
    - Price range and free courses
    - Popularity metrics (ratings, favorites, views)
    - Stream type, tier, focus area
    - Capacity (available seats)
    - Text search across multiple fields
    """
    queryset = Masterclass.objects.all()
    serializer_class = MasterclassSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = MasterclassFilter
    search_fields = ['title', 'description', 'focus_area', 'venue', 'city', 'country_name']
    ordering_fields = ['title', 'start_date', 'end_date', 'price', 'seats_remaining', 'created_at']
    ordering = ['start_date']
    lookup_field = 'slug'  # Use slug for detail views instead of pk

    def get_serializer_class(self):
        """Use different serializers for list vs detail views"""
        if self.action == 'list':
            return MasterclassListSerializer
        return MasterclassSerializer
