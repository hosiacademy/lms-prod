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

from .models import Language, Translation, Country, CountryOverride
from .serializers import (
    LanguageListSerializer,           # ← Changed from LanguageSerializer
    LanguageDetailSerializer,
    CountrySerializer,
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

# ============================================================================
# SPLASH SCREEN GREETING API (WITH HOLIDAY AWARENESS)
# ============================================================================


class SplashScreenGreetingAPIView(APIView):
    """
    GET /api/v1/localization/splash-greeting/

    Returns culturally appropriate greeting for splash screen.

    Features:
    - Native language + International language greetings
    - Time-aware (morning, afternoon, evening)
    - Holiday-aware (shows special greetings during holidays)
    - Country-specific

    Query params:
    ?country=KE  → Get greeting for Kenya
    (If not provided, uses IP-based detection from middleware)

    Response:
    {
        "native_greeting": "Jambo",
        "native_language": "Swahili",
        "international_greeting": "Hello",
        "international_language": "English",
        "welcome_message": "Jambo! Hello and welcome to Hosi Academy!",
        "time_of_day": "morning",
        "is_holiday": true,
        "holiday": {
            "name": "Jamhuri Day",
            "type": "national",
            "message": "Happy Independence Day, Kenya! 🇰🇪"
        },
        "country": {
            "code": "KE",
            "name": "Kenya"
        }
    }
    """
    permission_classes = [AllowAny]

    def get(self, request):
        # Get country from query param or middleware detection
        country_code = request.query_params.get('country')
        if not country_code:
            country_code = getattr(request, 'user_country', 'ZA')

        country_code = country_code.upper()

        # Get country
        from .models import Country, LocalizedGreeting, PublicHoliday, HolidayMessage
        country = Country.objects.filter(code=country_code).first()

        if not country:
            return Response({
                "error": f"Country {country_code} not found"
            }, status=status.HTTP_404_NOT_FOUND)

        # Get applicable greetings (sorted by priority)
        greetings = LocalizedGreeting.objects.filter(
            country=country,
            is_active=True
        ).order_by('-priority')

        # Filter to applicable now
        applicable_greetings = [g for g in greetings if g.is_applicable_now()]

        if not applicable_greetings:
            # Fallback to any general greeting
            fallback = greetings.filter(
                holiday__isnull=True,
                time_of_day='any'
            ).first()

            if fallback:
                applicable_greetings = [fallback]

        # Pick the first one (highest priority)
        greeting = applicable_greetings[0] if applicable_greetings else None

        if not greeting:
            # Ultimate fallback
            return Response({
                "native_greeting": "Hello",
                "native_language": "English",
                "international_greeting": "Welcome",
                "international_language": "English",
                "welcome_message": "Welcome to Hosi Academy!",
                "time_of_day": self._get_time_of_day(),
                "is_holiday": False,
                "country": {
                    "code": country_code,
                    "name": country.name
                }
            })

        # Build response
        response_data = {
            "native_greeting": greeting.native_greeting,
            "native_language": greeting.native_language.name if greeting.native_language else "Native",
            "international_greeting": greeting.international_greeting,
            "international_language": greeting.international_language.name if greeting.international_language else "English",
            "welcome_message": greeting.welcome_message,
            "time_of_day": self._get_time_of_day(),
            "is_holiday": greeting.holiday is not None,
            "country": {
                "code": country.code,
                "name": country.name
            }
        }

        # Add holiday info if applicable
        if greeting.holiday:
            # Get active holiday message
            holiday_message = HolidayMessage.objects.filter(
                holiday=greeting.holiday,
                is_active=True
            ).order_by('-created_at').first()

            response_data["holiday"] = {
                "name": greeting.holiday.name,
                "native_name": greeting.holiday.native_name,
                "type": greeting.holiday.holiday_type,
                "description": greeting.holiday.description,
            }

            if holiday_message and holiday_message.is_active_now():
                response_data["holiday"]["message"] = holiday_message.message
                response_data["holiday"]["native_message"] = holiday_message.native_language_message
                response_data["holiday"]["show_banner"] = holiday_message.show_banner
                response_data["holiday"]["banner_color"] = holiday_message.banner_color
                response_data["holiday"]["banner_icon"] = holiday_message.banner_icon

        return Response(response_data)

    def _get_time_of_day(self):
        """Determine current time of day"""
        from datetime import datetime
        hour = datetime.now().hour

        if 0 <= hour < 12:
            return "morning"
        elif 12 <= hour < 18:
            return "afternoon"
        else:
            return "evening"


class TodaysHolidaysAPIView(APIView):
    """
    GET /api/v1/localization/today-holidays/

    Returns all holidays happening today for a given country.

    Query params:
    ?country=KE  → Get holidays for Kenya

    Response:
    {
        "country": "Kenya",
        "date": "2024-12-12",
        "holidays": [
            {
                "name": "Jamhuri Day",
                "native_name": "Siku ya Jamhuri",
                "type": "national",
                "description": "Independence Day celebration",
                "duration_days": 1,
                "message": {
                    "text": "Happy Independence Day!",
                    "native_text": "Furaha ya Uhuru!",
                    "show_banner": true,
                    "banner_color": "#FF0000"
                }
            }
        ]
    }
    """
    permission_classes = [AllowAny]

    def get(self, request):
        # Get country
        country_code = request.query_params.get('country', getattr(request, 'user_country', 'ZA')).upper()

        from .models import Country, PublicHoliday, HolidayMessage
        from datetime import date

        country = Country.objects.filter(code=country_code).first()
        if not country:
            return Response({
                "error": f"Country {country_code} not found"
            }, status=status.HTTP_404_NOT_FOUND)

        # Get today's holidays
        holidays = PublicHoliday.objects.filter(
            country=country,
            is_active=True
        )

        todays_holidays = [h for h in holidays if h.is_today()]

        # Build response
        holidays_data = []
        for holiday in todays_holidays:
            holiday_data = {
                "name": holiday.name,
                "native_name": holiday.native_name,
                "type": holiday.holiday_type,
                "description": holiday.description,
                "duration_days": holiday.duration_days,
            }

            # Get active message
            message = HolidayMessage.objects.filter(
                holiday=holiday,
                is_active=True
            ).order_by('-created_at').first()

            if message and message.is_active_now():
                holiday_data["message"] = {
                    "text": message.message,
                    "native_text": message.native_language_message,
                    "show_banner": message.show_banner,
                    "banner_color": message.banner_color,
                    "banner_icon": message.banner_icon,
                }

            holidays_data.append(holiday_data)

        return Response({
            "country": country.name,
            "country_code": country.code,
            "date": str(date.today()),
            "has_holidays": len(holidays_data) > 0,
            "holidays": holidays_data
        })


class UpcomingHolidaysAPIView(APIView):
    """
    GET /api/v1/localization/upcoming-holidays/

    Returns upcoming holidays for a country (next 30 days).

    Query params:
    ?country=KE  → Get holidays for Kenya
    ?days=60     → Look ahead 60 days (default: 30)

    Response:
    {
        "country": "Kenya",
        "upcoming_holidays": [
            {
                "name": "Christmas Day",
                "date": "2024-12-25",
                "days_until": 13,
                "type": "religious_christian"
            }
        ]
    }
    """
    permission_classes = [AllowAny]

    def get(self, request):
        country_code = request.query_params.get('country', getattr(request, 'user_country', 'ZA')).upper()
        days_ahead = int(request.query_params.get('days', 30))

        from .models import Country, PublicHoliday
        from datetime import date, timedelta

        country = Country.objects.filter(code=country_code).first()
        if not country:
            return Response({
                "error": f"Country {country_code} not found"
            }, status=status.HTTP_404_NOT_FOUND)

        today = date.today()
        end_date = today + timedelta(days=days_ahead)

        # Get all holidays
        holidays = PublicHoliday.objects.filter(
            country=country,
            is_active=True,
            is_public_holiday=True
        )

        # Find upcoming
        upcoming = []
        for holiday in holidays:
            holiday_date = holiday.get_date_for_year(today.year)
            if not holiday_date:
                continue

            # Check if within range and in future
            if today < holiday_date <= end_date:
                days_until = (holiday_date - today).days
                upcoming.append({
                    "name": holiday.name,
                    "native_name": holiday.native_name,
                    "date": str(holiday_date),
                    "days_until": days_until,
                    "type": holiday.holiday_type,
                    "description": holiday.description,
                })

            # Also check next year if we're near year end
            if today.month == 12:
                next_year_date = holiday.get_date_for_year(today.year + 1)
                if next_year_date and next_year_date <= end_date:
                    days_until = (next_year_date - today).days
                    upcoming.append({
                        "name": holiday.name,
                        "native_name": holiday.native_name,
                        "date": str(next_year_date),
                        "days_until": days_until,
                        "type": holiday.holiday_type,
                        "description": holiday.description,
                    })

        # Sort by days_until
        upcoming.sort(key=lambda x: x['days_until'])

        return Response({
            "country": country.name,
            "country_code": country.code,
            "date_range": {
                "from": str(today),
                "to": str(end_date)
            },
            "count": len(upcoming),
            "upcoming_holidays": upcoming
        })


# ============================================================================
# LOCALIZED PROMOTIONS & ANNOUNCEMENTS
# ============================================================================


class LocalizedPromotionsAPIView(APIView):
    """
    GET /api/v1/localization/promotions/

    Returns active promotions for user's country (auto-detected from IP).

    Features:
    - Country-specific promotions
    - Automatic IP-based targeting
    - Scheduled promotions (start/end dates)
    - Priority ordering

    Query params:
    ?country=KE  → Get promotions for specific country (optional)

    Response:
    {
        "country": "Kenya",
        "country_code": "KE",
        "count": 2,
        "promotions": [
            {
                "id": 1,
                "title": "50% Off AI Courses",
                "native_title": "Punguzo la 50% kwa Kozi za AI",
                "description": "Limited time offer...",
                "promotion_type": "discount",
                "icon": "💰",
                "background_color": "#FF5722",
                "text_color": "#FFFFFF",
                "cta_text": "Learn More",
                "cta_url": "/courses/ai",
                "days_remaining": 15
            }
        ]
    }
    """
    permission_classes = [AllowAny]

    def get(self, request):
        # Get country from query param or middleware detection
        country_code = request.query_params.get('country')
        if not country_code:
            country_code = getattr(request, 'user_country', 'ZA')

        country_code = country_code.upper()

        # Get country
        from .models import LocalizedPromotion
        country = Country.objects.filter(code=country_code).first()

        if not country:
            return Response({
                "error": f"Country {country_code} not found"
            }, status=status.HTTP_404_NOT_FOUND)

        # Get active promotions for this country
        promotions = LocalizedPromotion.objects.filter(
            countries=country,
            is_active=True
        ).order_by('-priority', '-start_date')

        # Filter to currently active (within date range)
        active_promotions = [p for p in promotions if p.is_active_now()]

        # Build response
        promotions_data = []
        for promo in active_promotions:
            # Get image URL (uploaded image takes precedence over external URL)
            image_url = None
            if promo.image:
                image_url = request.build_absolute_uri(promo.image.url)
            elif promo.image_url:
                image_url = promo.image_url

            promotions_data.append({
                "id": promo.id,
                "title": promo.title,
                "native_title": promo.native_title if promo.native_title else promo.title,
                "description": promo.description,
                "native_description": promo.native_description if promo.native_description else promo.description,
                "promotion_type": promo.promotion_type,
                "icon": promo.icon,
                "image": image_url,
                "image_url": promo.image_url,
                "background_color": promo.background_color,
                "text_color": promo.text_color,
                "cta_text": promo.cta_text,
                "cta_url": promo.cta_url,
                "start_date": str(promo.start_date),
                "end_date": str(promo.end_date),
                "days_remaining": promo.days_remaining(),
                "show_on_splash": promo.show_on_splash,
                "show_on_onboarding": promo.show_on_onboarding,
                "show_on_home": promo.show_on_home,
            })

        return Response({
            "country": country.name,
            "country_code": country.code,
            "count": len(promotions_data),
            "promotions": promotions_data
        })


class LocalizedAnnouncementsAPIView(APIView):
    """
    GET /api/v1/localization/announcements/

    Returns active announcements for user's country (auto-detected from IP).

    Features:
    - Country-specific OR global announcements
    - Automatic IP-based targeting
    - Scheduled announcements (start/end dates)
    - Priority ordering
    - Dismissible/acknowledgment flags

    Query params:
    ?country=KE  → Get announcements for specific country (optional)
    ?location=onboarding  → Filter by display location (onboarding, splash, home)

    Response:
    {
        "country": "Kenya",
        "country_code": "KE",
        "count": 3,
        "announcements": [
            {
                "id": 1,
                "title": "New Swahili Courses Available!",
                "native_title": "Kozi Mpya za Kiswahili Zinapatikana!",
                "message": "We've just launched...",
                "announcement_type": "new_feature",
                "icon": "📢",
                "background_color": "#2196F3",
                "text_color": "#FFFFFF",
                "action_text": "View Courses",
                "action_url": "/courses/swahili",
                "is_dismissible": true,
                "require_acknowledgment": false,
                "show_on_onboarding": true
            }
        ]
    }
    """
    permission_classes = [AllowAny]

    def get(self, request):
        # Get country from query param or middleware detection
        country_code = request.query_params.get('country')
        if not country_code:
            country_code = getattr(request, 'user_country', 'ZA')

        country_code = country_code.upper()

        # Get location filter (optional)
        location = request.query_params.get('location', '').lower()

        # Get country
        from .models import LocalizedAnnouncement
        country = Country.objects.filter(code=country_code).first()

        if not country:
            return Response({
                "error": f"Country {country_code} not found"
            }, status=status.HTTP_404_NOT_FOUND)

        # Get announcements for this country OR global announcements
        from django.db.models import Q

        announcements = LocalizedAnnouncement.objects.filter(
            Q(countries=country) | Q(countries__isnull=True),
            is_active=True
        ).distinct().order_by('-priority', '-start_date')

        # Filter to currently active (within date range)
        active_announcements = [a for a in announcements if a.is_active_now()]

        # Apply location filter if specified
        if location == 'onboarding':
            active_announcements = [a for a in active_announcements if a.show_on_onboarding]
        elif location == 'splash':
            active_announcements = [a for a in active_announcements if a.show_on_splash]
        elif location == 'home':
            active_announcements = [a for a in active_announcements if a.show_on_home]

        # Build response
        announcements_data = []
        for announcement in active_announcements:
            # Get image URL if uploaded
            image_url = None
            if announcement.image:
                image_url = request.build_absolute_uri(announcement.image.url)

            announcements_data.append({
                "id": announcement.id,
                "title": announcement.title,
                "native_title": announcement.native_title if announcement.native_title else announcement.title,
                "message": announcement.message,
                "native_message": announcement.native_message if announcement.native_message else announcement.message,
                "announcement_type": announcement.announcement_type,
                "icon": announcement.icon,
                "image": image_url,
                "background_color": announcement.background_color,
                "text_color": announcement.text_color,
                "action_text": announcement.action_text,
                "action_url": announcement.action_url,
                "is_dismissible": announcement.is_dismissible,
                "require_acknowledgment": announcement.require_acknowledgment,
                "show_on_splash": announcement.show_on_splash,
                "show_on_onboarding": announcement.show_on_onboarding,
                "show_on_home": announcement.show_on_home,
                "is_global": announcement.is_global(),
            })

        return Response({
            "country": country.name,
            "country_code": country.code,
            "count": len(announcements_data),
            "announcements": announcements_data
        })


class CountryListAPIView(APIView):
    """
    GET /api/v1/localization/countries/

    Returns list of all active countries for location selection.
    Used in signup/profile forms for cascading location selection.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        from .models import Country

        countries = Country.objects.filter(is_active=True).order_by('name')

        countries_data = [{
            "id": country.id,
            "code": country.code,
            "name": country.name,
            "phone_code": country.phone_code
        } for country in countries]

        return Response({
            "count": len(countries_data),
            "countries": countries_data
        })


class StateListAPIView(APIView):
    """
    GET /api/v1/localization/states/?country_id=1

    Returns list of states/regions for a specific country.
    Used in signup/profile forms for cascading location selection.

    Query params:
    ?country_id=1  → Get states for country with ID 1
    ?country=KE    → Get states for Kenya
    """
    permission_classes = [AllowAny]

    def get(self, request):
        from .models import Country, State

        country_id = request.query_params.get('country_id')
        country_code = request.query_params.get('country')

        if not country_id and not country_code:
            return Response({
                "error": "country_id or country parameter required"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Get country
        if country_id:
            country = Country.objects.filter(id=country_id, is_active=True).first()
        else:
            country = Country.objects.filter(code=country_code.upper(), is_active=True).first()

        if not country:
            return Response({
                "error": "Country not found"
            }, status=status.HTTP_404_NOT_FOUND)

        states = State.objects.filter(country=country, is_active=True).order_by('name')

        states_data = [{
            "id": state.id,
            "name": state.name,
            "code": state.code,
            "country": {
                "id": country.id,
                "code": country.code,
                "name": country.name,
                "phone_code": country.phone_code
            }
        } for state in states]

        return Response({
            "country": {
                "id": country.id,
                "code": country.code,
                "name": country.name,
                "phone_code": country.phone_code
            },
            "count": len(states_data),
            "states": states_data
        })


class CityListAPIView(APIView):
    """
    GET /api/v1/localization/cities/?state_id=1

    Returns list of cities for a specific state.
    Used in signup/profile forms for cascading location selection.

    Query params:
    ?state_id=1     → Get cities for state with ID 1
    ?country_id=1   → Get all cities for a country (optional, for search)
    """
    permission_classes = [AllowAny]

    def get(self, request):
        from .models import State, City, Country

        state_id = request.query_params.get('state_id')
        country_id = request.query_params.get('country_id')

        if state_id:
            # Get cities for a specific state
            state = State.objects.filter(id=state_id, is_active=True).first()
            if not state:
                return Response({
                    "error": "State not found"
                }, status=status.HTTP_404_NOT_FOUND)

            cities = City.objects.filter(state=state, is_active=True).order_by('-population', 'name')

            cities_data = [{
                "id": city.id,
                "name": city.name,
                "population": city.population,
                "state": {
                    "id": state.id,
                    "name": state.name
                },
                "country": {
                    "id": state.country.id,
                    "code": state.country.code,
                    "name": state.country.name,
                    "phone_code": state.country.phone_code
                }
            } for city in cities]

            return Response({
                "state": {
                    "id": state.id,
                    "name": state.name
                },
                "count": len(cities_data),
                "cities": cities_data
            })

        elif country_id:
            # Get all cities for a country (for search functionality)
            country = Country.objects.filter(id=country_id, is_active=True).first()
            if not country:
                return Response({
                    "error": "Country not found"
                }, status=status.HTTP_404_NOT_FOUND)

            cities = City.objects.filter(country=country, is_active=True).order_by('-population', 'name')[:100]

            cities_data = [{
                "id": city.id,
                "name": city.name,
                "population": city.population,
                "state": {
                    "id": city.state.id,
                    "name": city.state.name
                },
                "country": {
                    "id": country.id,
                    "code": country.code,
                    "name": country.name,
                    "phone_code": country.phone_code
                }
            } for city in cities]

            return Response({
                "country": {
                    "id": country.id,
                    "code": country.code,
                    "name": country.name,
                    "phone_code": country.phone_code
                },
                "count": len(cities_data),
                "cities": cities_data
            })

        else:
            return Response({
                "error": "state_id or country_id parameter required"
            }, status=status.HTTP_400_BAD_REQUEST)
