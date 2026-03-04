# apps/masterclasses/serializers.py
from rest_framework import serializers
from .models import Masterclass


class MasterclassSerializer(serializers.ModelSerializer):
    """Full serializer for masterclass detail view"""

    # Read-only computed fields
    duration_days = serializers.ReadOnlyField()
    seats_remaining = serializers.ReadOnlyField()
    is_full = serializers.ReadOnlyField()
    formatted_price = serializers.ReadOnlyField()
    online_price = serializers.ReadOnlyField()
    location_display = serializers.ReadOnlyField()
    is_upcoming = serializers.ReadOnlyField()
    is_past = serializers.ReadOnlyField()
    is_ongoing = serializers.ReadOnlyField()

    # Add country alias for backward compatibility
    country = serializers.CharField(source='country_name', read_only=True)
    price_usd = serializers.DecimalField(source='price', max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Masterclass
        fields = [
            'id',
            'title',
            'slug',
            'description',
            'category',
            'stream_type',
            'tier',
            'focus_area',
            'country_code',
            'country_name',
            'country',  # Alias
            'city',
            'venue',
            'locations',  # Legacy field
            'start_date',
            'end_date',
            'price',
            'online_price',
            'price_usd',  # Alias
            'currency',
            'status',
            'is_featured',
            'max_participants',
            'current_participants',
            'provider_courses',
            'notes',
            'created_at',
            'updated_at',
            'has_online_option',
            # Computed properties
            'duration_days',
            'seats_remaining',
            'is_full',
            'formatted_price',
            'location_display',
            'is_upcoming',
            'is_past',
            'is_ongoing',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'slug', 'category']


class MasterclassListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for masterclass list view"""

    # Computed fields
    seats_remaining = serializers.ReadOnlyField()
    is_full = serializers.ReadOnlyField()

    # Aliases for backward compatibility
    country = serializers.CharField(source='country_name', read_only=True)
    price_usd = serializers.DecimalField(source='price', max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Masterclass
        fields = [
            'id',
            'title',
            'slug',
            'description',
            'status',
            'stream_type',
            'tier',
            'focus_area',
            'start_date',
            'end_date',
            'city',
            'country',
            'country_name',
            'venue',
            'price',
            'online_price',
            'price_usd',
            'currency',
            'is_featured',
            'has_online_option',
            'seats_remaining',
            'is_full',
        ]
