# apps/localization/views.py
"""
Afro-centric localisation API.

* Public read-only endpoints for language catalogue (Flutter app)
* Admin-only sync endpoint (future-proof for pulling new African language packs)
* Returns country-level data (flags, official status, speaker counts)
* Fully compatible with the Language model & admin UI
"""

from django.utils import timezone
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Language, Translation, Country, CountryOverride, State, City
from .serializers import (
    LanguageListSerializer,
    LanguageDetailSerializer,
    CountrySerializer,
    StateSerializer,
    CitySerializer,
    CountryOverrideSerializer,
    TranslationSerializer,
    LocalizationConfigSerializer
)


# ----------------------------------------------------------------------
# Language ViewSet (Public Catalogue)
# ----------------------------------------------------------------------
class LanguageViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Public catalogue of supported languages.
    Flutter uses this to populate language switcher/dropdown.
    Supports Afro-centric metadata (flags, countries, speakers, script).
    """
    queryset = Language.objects.filter(status=1).order_by('name')
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ('name', 'native', 'code')
    ordering_fields = ('name', 'code')
    pagination_class = None

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return LanguageDetailSerializer
        return LanguageListSerializer  # ← Changed to List version


# ----------------------------------------------------------------------
# Country ViewSet (Public Country List)
# ----------------------------------------------------------------------
class CountryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Public list of supported countries.
    Used for country selection in Flutter (e.g., user profile or onboarding).
    """
    queryset = Country.objects.filter(is_active=True).order_by('name')
    serializer_class = CountrySerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ('name', 'code')
    pagination_class = None


# ----------------------------------------------------------------------
# Country Override ViewSet (Read-only for overrides)
# ----------------------------------------------------------------------
class CountryOverrideViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Public read-only view for country-specific overrides.
    Returns greetings, holiday banners, cultural notes, theme tweaks.
    """
    queryset = CountryOverride.objects.all()
    serializer_class = CountryOverrideSerializer
    permission_classes = [AllowAny]
    lookup_field = 'country__code'
    lookup_url_kwarg = 'country_code'

    def get_queryset(self):
        country_code = self.kwargs.get('country_code')
        if country_code:
            return CountryOverride.objects.filter(country__code=country_code.upper())
        return super().get_queryset()


# ----------------------------------------------------------------------
# State & City ViewSets (Cascading Selection)
# ----------------------------------------------------------------------

class StateViewSet(viewsets.ReadOnlyModelViewSet):
    """
    List of states/provinces filtered by country.
    GET /api/v1/localization/states/?country_id=1
    """
    queryset = State.objects.filter(is_active=True).order_by('name')
    serializer_class = StateSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        queryset = self.queryset
        country_id = self.request.query_params.get('country_id')
        country_code = self.request.query_params.get('country_code')
        
        if country_id:
            queryset = queryset.filter(country_id=country_id)
        elif country_code:
            queryset = queryset.filter(country__code=country_code.upper())
            
        return queryset


class CityViewSet(viewsets.ReadOnlyModelViewSet):
    """
    List of cities filtered by state.
    GET /api/v1/localization/cities/?state_id=1
    """
    queryset = City.objects.filter(is_active=True).order_by('name')
    serializer_class = CitySerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        queryset = self.queryset
        state_id = self.request.query_params.get('state_id')
        country_code = self.request.query_params.get('country_code')
        
        if state_id:
            queryset = queryset.filter(state_id=state_id)
        elif country_code:
            queryset = queryset.filter(state__country__code=country_code.upper())
            
        return queryset


# ----------------------------------------------------------------------
# Master Localization Config API (One-call for Flutter)
# ----------------------------------------------------------------------
class LocalizationConfigAPIView(APIView):
    """
    GET /api/v1/localization/config/
    Returns COMPLETE localization data in one call.
    
    Query params:
    ?country=ZA  → Country-specific override (greeting, holiday, theme tweaks)
    ?lang=zu     → Translations in isiZulu (default: 'en')
    
    Ideal for Flutter initial load / cache refresh.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        country_code = request.query_params.get('country', 'ZA').upper()
        lang_code = request.query_params.get('lang', 'en').lower()

        # Fetch current override
        current_override = CountryOverride.get_current(country_code)

        # Fetch translations for selected language
        lang = Language.objects.filter(code=lang_code, status=1).first()
        translations = TranslationSerializer(
            lang.translations.all() if lang else Translation.objects.none(),
            many=True
        ).data

        data = {
            'languages': LanguageListSerializer(  # ← Use ListSerializer here
                Language.objects.filter(status=1).order_by('name'),
                many=True
            ).data,
            'countries': CountrySerializer(
                Country.objects.filter(is_active=True).order_by('name'),
                many=True
            ).data,
            'translations': translations,
            'current_override': CountryOverrideSerializer(current_override).data if current_override else None,
        }

        return Response(data)


# ----------------------------------------------------------------------
# Admin-only Sync Endpoint (Future-proof)
# ----------------------------------------------------------------------
class LanguageSyncView(APIView):
    """
    POST /api/v1/localization/sync/
    Admin-only placeholder for future language-pack sync (e.g., from CDN/repo).
    Returns current DB state for debugging.
    """
    permission_classes = [IsAdminUser]

    def post(self, request):
        # Future: Implement real sync (download JSON packs, update Language/Translation rows)
        stats = {
            'total_languages': Language.objects.count(),
            'active_languages': Language.objects.filter(status=1).count(),
            'with_translations': Language.objects.filter(json_exist=1).count(),
            'total_countries': Country.objects.count(),
            'total_overrides': CountryOverride.objects.count(),
            'synced_at': timezone.now().isoformat(),
        }

        return Response({
            "message": "Language & localization catalogue is up-to-date (no external sync implemented yet).",
            "stats": stats,
            "sample_languages": LanguageListSerializer(  # ← Use ListSerializer
                Language.objects.filter(status=1)[:5],
                many=True
            ).data
        }, status=status.HTTP_200_OK)