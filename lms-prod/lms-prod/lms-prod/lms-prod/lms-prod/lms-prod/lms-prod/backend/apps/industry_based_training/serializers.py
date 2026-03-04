from rest_framework import serializers

from .models import AiCertsCourse, Offering


class AiCertsCourseSerializer(serializers.ModelSerializer):
    """
    Public serializer for Hosi Academy offered AICERTS courses.

    Characteristics:
    - READ-ONLY
    - RAW course content is sourced via model properties
    - Exposes only business-safe and frontend-relevant fields
    """

    # RAW-backed fields (read-only proxies)
    title = serializers.CharField(read_only=True)
    description = serializers.CharField(read_only=True)
    categories = serializers.CharField(read_only=True)
    certificate_badge_url = serializers.URLField(read_only=True)
    feature_image_url = serializers.URLField(read_only=True)
    lms_id = serializers.CharField(read_only=True)

    # Display helpers
    duration_display = serializers.CharField(read_only=True)
    offering_period_display = serializers.CharField(read_only=True)
    location_display = serializers.CharField(read_only=True)

    # Pricing localization
    local_price = serializers.SerializerMethodField()
    local_currency = serializers.SerializerMethodField()

    class Meta:
        model = AiCertsCourse
        fields = [
            # Identification
            "id",
            "course_id",

            # RAW content (via raw_course)
            "title",
            "description",
            "categories",
            "certificate_badge_url",
            "feature_image_url",
            "lms_id",

            # Business controls
            "is_offered",
            "active",
            "duration_days",
            "duration_display",
            "offering_start",
            "offering_end",
            "offering_period_display",
            "our_price_usd",
            
            # Pricing localization
            "local_price",
            "local_currency",

            # Location
            "country",
            "city",
            "venue",
            "location_display",

            # Metadata
            "last_synced",
        ]

        read_only_fields = fields

    def get_local_price(self, obj):
        request = self.context.get("request")
        country = None
        
        if request:
            # Check query param first, then user attribute (from middleware)
            country = request.query_params.get("country")
            if not country:
                country = getattr(request, "user_country", "ZA")
        
        if not country:
            country = "ZA" # Default fallback
            
        from apps.localization.services import CurrencyService
        local_amount, _ = CurrencyService.convert_usd_to_local(obj.our_price_usd, country)
        return str(local_amount) if local_amount else None

    def get_local_currency(self, obj):
        request = self.context.get("request")
        country = None
        
        if request:
            country = request.query_params.get("country")
            if not country:
                country = getattr(request, "user_country", "ZA")
        
        if not country:
            country = "ZA" # Default fallback
            
        from apps.localization.services import CurrencyService
        return CurrencyService.get_currency_for_country(country)


class OfferingSerializer(serializers.ModelSerializer):
    """
    Serializer for commercial Offering packages.

    - Includes ONLY currently offered courses
    - Nested courses are read-only
    """

    courses = serializers.SerializerMethodField()

    class Meta:
        model = Offering
        fields = [
            "id",
            "name",
            "description",
            "price_usd",
            "updated_at",
            "courses",
        ]
        read_only_fields = fields

    def get_courses(self, obj):
        """
        Return only offered courses belonging to this offering.
        """
        qs = obj.courses.filter(is_offered=True).select_related("raw_course", "industry")
        return AiCertsCourseSerializer(qs, many=True).data
