from django.shortcuts import render, get_object_or_404
from django.db.models import Q

from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.pagination import PageNumberPagination
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Industry, AiCertsCourse
from .serializers import AiCertsCourseSerializer


# ========================
# HTML View – Public Industry Course List
# ========================
def industry_course_list(request, industry_id):
    """
    Display list of AICERTS courses filtered by a specific industry (HTML).

    Rules:
    - Uses ONLY pre-synced local data
    - Shows ONLY actively offered courses (is_offered=True)
    - RAW course data is accessed via model properties (no duplication)
    """

    industry = get_object_or_404(Industry, id=industry_id)

    courses = (
        AiCertsCourse.objects
        .filter(industry=industry, is_offered=True)
        .select_related("raw_course", "industry")
        .order_by("raw_course__title")  # title comes from RAW
    )

    context = {
        "industry": industry,
        "courses": courses,
        "page_title": f"{industry.name} Courses | Hosi Academy",
        "total_courses": courses.count(),
        "description": industry.description
        or "Explore AI & Blockchain certified courses in this industry.",
        "meta_description": (
            f"Discover top AI and Blockchain certifications in "
            f"{industry.name} from AICERTS."
        ),
    }

    return render(
        request,
        "industry_based_training/industry_course_list.html",
        context,
    )


# ========================
# Pagination
# ========================
class StandardPagination(PageNumberPagination):
    """
    Standard pagination:
    - Default: 10 items per page
    - Client override via ?page_size=
    """

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50


# ========================
# JSON API – Active Industry Training Courses
# ========================
class ActiveIndustryTrainingAPIView(generics.ListAPIView):
    """
    Public API endpoint: list all currently active industry training courses.

    URL:
    GET /api/v1/industry-training/active-courses/

    Guarantees:
    - Only is_offered=True AND active=True courses
    - No live AICERTS API calls
    - RAW data exposed via serializer properties
    - Public (AllowAny)
    """

    serializer_class = AiCertsCourseSerializer
    permission_classes = [AllowAny]
    pagination_class = StandardPagination

    def get_queryset(self):
        return (
            AiCertsCourse.objects
            .filter(is_offered=True, active=True)
            .select_related("raw_course", "industry")
            .order_by("raw_course__title")
        )


class OfferedCoursesByIndustryAPIView(generics.ListAPIView):
    """
    Public API endpoint: list all currently offered courses in a given industry.

    URL:
    GET /api/v1/industry-training/industry/<industry_id>/offered-courses/

    Guarantees:
    - Only is_offered=True courses
    - No live AICERTS API calls
    - RAW data exposed via serializer properties
    - Public (AllowAny)
    """

    serializer_class = AiCertsCourseSerializer
    permission_classes = [AllowAny]
    pagination_class = StandardPagination

    def get_queryset(self):
        industry = get_object_or_404(
            Industry,
            id=self.kwargs["industry_id"],
        )

        return (
            AiCertsCourse.objects
            .filter(industry=industry, is_offered=True)
            .select_related("raw_course", "industry")
            .order_by("raw_course__title")
        )


# ========================
# Metadata API Views
# ========================

class IndustriesListAPIView(APIView):
    """
    Get all available industries for filtering.

    GET /api/v1/industry-training/industries/
    """
    permission_classes = [AllowAny]

    def get(self, request):
        industries = Industry.objects.all().order_by('name')
        data = [
            {
                'value': str(industry.id),
                'label': industry.name,
                'slug': industry.name.lower().replace(' ', '-'),
            }
            for industry in industries
        ]
        return Response(data)


class CertificationLevelsAPIView(APIView):
    """
    Get distinct certification levels from course categories.

    GET /api/v1/industry-training/certification-levels/
    """
    permission_classes = [AllowAny]

    def get(self, request):
        # Get distinct categories from offered courses
        courses = AiCertsCourse.objects.filter(
            is_offered=True
        ).exclude(
            categories__isnull=True
        ).exclude(
            categories=''
        ).values_list('categories', flat=True).distinct()

        # Extract unique levels from categories (categories might be comma-separated)
        levels_set = set()
        for category in courses:
            if category:
                # Split by common separators and clean
                parts = category.replace(',', '|').replace(';', '|').split('|')
                for part in parts:
                    cleaned = part.strip()
                    if cleaned:
                        levels_set.add(cleaned)

        # Convert to sorted list
        levels = sorted(levels_set)
        data = [
            {
                'value': level.lower().replace(' ', '-'),
                'label': level,
            }
            for level in levels
        ]
        return Response(data)


class RolesAPIView(APIView):
    """
    Get distinct roles/offerings available.

    GET /api/v1/industry-training/roles/
    """
    permission_classes = [AllowAny]

    def get(self, request):
        # Extract unique role types from course titles or categories
        # This is a simplified version - you might want to add a dedicated role field
        roles = [
            {'value': 'administrator', 'label': 'Administrator'},
            {'value': 'developer', 'label': 'Developer'},
            {'value': 'manager', 'label': 'Manager'},
            {'value': 'analyst', 'label': 'Analyst'},
            {'value': 'specialist', 'label': 'Specialist'},
            {'value': 'practitioner', 'label': 'Practitioner'},
        ]
        return Response(roles)
