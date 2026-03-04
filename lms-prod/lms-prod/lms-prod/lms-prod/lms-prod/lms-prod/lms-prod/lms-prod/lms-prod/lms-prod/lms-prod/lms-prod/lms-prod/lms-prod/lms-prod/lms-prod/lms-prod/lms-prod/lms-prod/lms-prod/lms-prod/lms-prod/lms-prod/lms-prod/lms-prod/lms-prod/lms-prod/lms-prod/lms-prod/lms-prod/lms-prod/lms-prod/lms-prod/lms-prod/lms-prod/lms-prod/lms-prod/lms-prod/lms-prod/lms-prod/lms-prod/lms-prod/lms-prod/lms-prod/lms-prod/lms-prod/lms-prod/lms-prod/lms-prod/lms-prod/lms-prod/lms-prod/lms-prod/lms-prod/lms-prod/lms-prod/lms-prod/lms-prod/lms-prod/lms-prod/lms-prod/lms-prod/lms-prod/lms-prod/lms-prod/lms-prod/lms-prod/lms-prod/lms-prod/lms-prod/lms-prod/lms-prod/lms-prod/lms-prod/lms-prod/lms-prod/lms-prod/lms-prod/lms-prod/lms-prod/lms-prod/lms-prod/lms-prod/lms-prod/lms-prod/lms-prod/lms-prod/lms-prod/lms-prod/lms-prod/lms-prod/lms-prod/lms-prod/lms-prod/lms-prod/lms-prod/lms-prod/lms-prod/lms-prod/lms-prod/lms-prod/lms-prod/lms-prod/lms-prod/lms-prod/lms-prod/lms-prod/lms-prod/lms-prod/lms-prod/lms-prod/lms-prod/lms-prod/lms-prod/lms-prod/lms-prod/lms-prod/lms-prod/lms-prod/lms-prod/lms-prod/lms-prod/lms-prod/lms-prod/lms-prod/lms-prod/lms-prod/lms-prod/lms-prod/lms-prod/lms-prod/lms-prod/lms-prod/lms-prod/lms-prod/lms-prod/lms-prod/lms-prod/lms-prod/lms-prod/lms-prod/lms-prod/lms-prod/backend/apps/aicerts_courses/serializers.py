from rest_framework import serializers
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from .models import AiCertsCourse


# -------------------------------------------------------------------
# Pagination (matches AICERTs API style)
# -------------------------------------------------------------------
class CustomPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "per_page"
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            "success": True,
            "page": self.page.number,
            "per_page": self.page.paginator.per_page,
            "total": self.page.paginator.count,
            "total_pages": self.page.paginator.num_pages,
            "data": data,
        })


# -------------------------------------------------------------------
# LIST serializer (used for /courses/)
# -------------------------------------------------------------------
class AiCertsCourseListSerializer(serializers.ModelSerializer):
    """
    Public list serializer
    Matches: GET /wp-json/aicerts-api/v1/courses
    """

    categories = serializers.SerializerMethodField()

    class Meta:
        model = AiCertsCourse
        fields = [
            "id",
            "external_id",
            "lms_course_id",
            "title",
            "certificate_badge_url",
            "categories",
            "summary",
        ]

    def get_categories(self, obj):
        if obj.category_name:
            return [c.strip() for c in obj.category_name.split(",")]
        return []


# -------------------------------------------------------------------
# DETAIL serializer (used for /courses/{id}/)
# -------------------------------------------------------------------
class AiCertsCourseSerializer(serializers.ModelSerializer):
    """
    Full course detail serializer
    Matches: GET /wp-json/aicerts-api/v1/course/{id}
    """

    categories = serializers.SerializerMethodField()

    class Meta:
        model = AiCertsCourse
        fields = [
            "id",
            "external_id",
            "lms_course_id",
            "provider",
            "title",
            "shortname",
            "description",
            "summary",
            "categories",
            "certificate_badge_url",
            "feature_image_url",
            "is_offered",
            "is_self_paced",
            "price_individual",
            "is_in_package",
            "package_name",
            "price_package",
            "raw_data",
            "last_synced",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "last_synced",
            "created_at",
            "updated_at",
        ]

    def get_categories(self, obj):
        if obj.category_name:
            return [c.strip() for c in obj.category_name.split(",")]
        return []


# -------------------------------------------------------------------
# CUSTOM SELECTION CATALOG serializer
# -------------------------------------------------------------------
class CustomSelectionCatalogSerializer(serializers.ModelSerializer):
    """
    Serializer for Custom Selection enrollment catalog.
    All courses are priced at USD 100 with localized pricing.
    Online-only courses (no physical option).
    """

    categories = serializers.SerializerMethodField()
    price_usd = serializers.SerializerMethodField()
    local_price = serializers.SerializerMethodField()
    local_currency = serializers.SerializerMethodField()

    class Meta:
        model = AiCertsCourse
        fields = [
            "id",
            "external_id",
            "lms_course_id",
            "title",
            "shortname",
            "description",
            "summary",
            "categories",
            "certificate_badge_url",
            "feature_image_url",
            "is_offered",
            "is_self_paced",
            "price_usd",
            "local_price",
            "local_currency",
            "last_synced",
        ]
        read_only_fields = fields

    def get_categories(self, obj):
        if obj.category_name:
            return [c.strip() for c in obj.category_name.split(",")]
        return []

    def get_price_usd(self, obj):
        """Fixed price of USD 100 for all custom selection courses"""
        return "100.00"

    def get_local_price(self, obj):
        request = self.context.get("request")
        country = None
        
        if request:
            # Check query param first, then user attribute (from middleware)
            country = request.query_params.get("country")
            if not country:
                country = getattr(request, "user_country", "ZA")
        
        if not country:
            country = "ZA"  # Default fallback
            
        from apps.localization.services import CurrencyService
        from decimal import Decimal
        local_amount, _ = CurrencyService.convert_usd_to_local(Decimal("100.00"), country)
        return str(local_amount) if local_amount else None

    def get_local_currency(self, obj):
        request = self.context.get("request")
        country = None
        
        if request:
            country = request.query_params.get("country")
            if not country:
                country = getattr(request, "user_country", "ZA")
        
        if not country:
            country = "ZA"  # Default fallback
            
        from apps.localization.services import CurrencyService
        return CurrencyService.get_currency_for_country(country)

