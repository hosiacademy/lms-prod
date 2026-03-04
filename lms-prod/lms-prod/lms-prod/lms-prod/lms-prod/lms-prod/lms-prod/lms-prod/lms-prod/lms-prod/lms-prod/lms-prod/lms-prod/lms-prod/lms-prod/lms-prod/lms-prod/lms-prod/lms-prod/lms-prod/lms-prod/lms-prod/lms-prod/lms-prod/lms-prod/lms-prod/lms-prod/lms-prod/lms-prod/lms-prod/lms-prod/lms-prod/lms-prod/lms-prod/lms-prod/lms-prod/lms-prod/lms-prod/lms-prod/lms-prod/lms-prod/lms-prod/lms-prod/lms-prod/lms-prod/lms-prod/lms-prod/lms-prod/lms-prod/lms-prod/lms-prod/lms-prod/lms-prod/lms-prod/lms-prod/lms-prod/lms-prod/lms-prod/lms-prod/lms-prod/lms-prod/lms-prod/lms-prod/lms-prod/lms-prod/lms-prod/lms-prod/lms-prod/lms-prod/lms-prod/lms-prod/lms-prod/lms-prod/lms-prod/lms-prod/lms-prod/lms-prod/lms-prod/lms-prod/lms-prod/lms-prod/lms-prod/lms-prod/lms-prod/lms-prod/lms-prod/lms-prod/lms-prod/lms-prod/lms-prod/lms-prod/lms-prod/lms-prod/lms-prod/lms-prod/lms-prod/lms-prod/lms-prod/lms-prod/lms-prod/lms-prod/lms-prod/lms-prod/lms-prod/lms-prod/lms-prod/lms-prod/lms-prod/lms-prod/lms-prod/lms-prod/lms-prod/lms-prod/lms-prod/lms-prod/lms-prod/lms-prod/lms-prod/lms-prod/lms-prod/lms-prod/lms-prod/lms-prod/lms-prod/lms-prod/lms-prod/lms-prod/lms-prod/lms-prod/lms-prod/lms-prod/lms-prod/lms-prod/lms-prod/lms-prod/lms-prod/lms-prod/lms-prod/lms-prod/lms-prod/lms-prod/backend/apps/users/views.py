# apps/users/views.py

import requests
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.conf import settings
from django.db.models import Q
from datetime import datetime
import hmac
import hashlib

from .models import (
    User, AuthenticationProvider, UserIdentity,
    CourseProviderEnrollment, CustomProfileField, UserCustomProfileValue
)
from .serializers import (
    UserSerializer,
    UserCreateSerializer,
    AuthenticationProviderSerializer,
    UserIdentitySerializer,
    CourseProviderEnrollmentSerializer,
    CourseProviderEnrollmentCreateSerializer,
    CustomProfileFieldSerializer,
    UserCustomProfileValueSerializer,
    UserWithIdentitiesSerializer
)

from rest_framework.views import APIView

# AiCerts (Moodle) Web Service Settings
AICERTS_BASE_URL = settings.AICERTS_SSO_BASE_URL
AICERTS_WSTOKEN = settings.AICERTS_WSTOKEN
AICERTS_SECRET = settings.AICERTS_SECRET_KEY  # Used for HMAC signature in create


class CheckEmailView(APIView):
    """
    GET /api/v1/users/check-email/?email=user@example.com
    Simple endpoint to check if an email exists in the local database.
    Used for sign-in enforcement and pre-validation.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        email = request.query_params.get('email')
        if not email:
            return Response({"error": "Email parameter is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        exists = User.objects.filter(email__iexact=email).exists()
        return Response({
            "exists": exists,
            "email": email
        })


class UserListView(generics.ListAPIView):
    """
    GET: Fetch users from AiCerts/Moodle using core_user_get_users.
    Supports search by key (e.g., email, id, username).
    Syncs matched users to local Infix LMS database.
    """
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request):
        criteria_key = request.query_params.get('key', 'email')  # Default to email
        criteria_value = request.query_params.get('value')

        if not criteria_value:
            return Response(
                {"error": "Missing 'value' parameter for search"},
                status=status.HTTP_400_BAD_REQUEST
            )

        params = {
            'wstoken': AICERTS_WSTOKEN,
            'wsfunction': 'core_user_get_users',
            'moodlewsrestformat': 'json',
            'criteria[0][key]': criteria_key,
            'criteria[0][value]': f"%{criteria_value}%"  # Partial match (Moodle supports % wildcard)
        }

        response = requests.get(AICERTS_BASE_URL, params=params, timeout=10)

        if response.status_code != 200:
            return Response(
                {"error": "Failed to connect to AiCerts API", "detail": response.text},
                status=status.HTTP_502_BAD_GATEWAY
            )

        data = response.json()

        if 'exception' in data:
            return Response(data, status=status.HTTP_400_BAD_REQUEST)

        if 'users' not in data:
            return Response({"users": []})

        synced_users = []
        for api_user in data['users']:
            # Map AiCerts/Moodle fields → Local Infix LMS User fields
            local_user, created = User.objects.update_or_create(
                email=api_user.get('email'),
                defaults={
                    'username': api_user.get('username', api_user.get('email', '').split('@')[0]),
                    'name': f"{api_user.get('firstname', '')} {api_user.get('lastname', '')}".strip(),
                    'email': api_user.get('email'),
                    'phone': api_user.get('phone1'),
                    'city': api_user.get('city'),
                    'country': api_user.get('country'),
                    'about': api_user.get('description'),
                    'lang': api_user.get('lang', 'en'),
                    'timezone': api_user.get('timezone', 'UTC'),
                    'profileimageurl': api_user.get('profileimageurl'),
                    'profileimageurlsmall': api_user.get('profileimageurlsmall'),
                    # Optional AiCerts-specific fields (if you want to store them)
                    'partner_id': api_user.get('customfields', {})
                                 .get('partner_id'),  # depends on custom field setup
                    'source': 'aicerts_sync',
                    'is_active': not api_user.get('suspended', False),
                }
            )
            synced_users.append(local_user)

        serializer = UserSerializer(synced_users, many=True)
        return Response(serializer.data)


class UserCreateView(generics.CreateAPIView):
    """
    POST: Create a new user via AiCerts API (core_user_create_users).
    Then sync the created user back to local Infix LMS database.
    Uses HMAC signature with timestamp for secure creation.
    """
    serializer_class = UserCreateSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data

        # Generate timestamp and HMAC signature
        timestamp = int(datetime.now().timestamp())
        data_str = f"{validated_data['email']}:{timestamp}"
        signature = hmac.new(
            AICERTS_SECRET.encode('utf-8'),
            data_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        # Prepare Moodle create user parameters
        moodle_params = {
            'wstoken': AICERTS_WSTOKEN,
            'wsfunction': 'core_user_create_users',
            'moodlewsrestformat': 'json',
            'users[0][username]': validated_data['username'],
            'users[0][firstname]': validated_data.get('first_name', validated_data['name'].split()[0]),
            'users[0][lastname]': validated_data.get('last_name', validated_data['name'].split()[-1] if len(validated_data['name'].split()) > 1 else ''),
            'users[0][email]': validated_data['email'],
            'users[0][password]': validated_data['password'],
            'users[0][auth]': 'manual',
            'timestamp': timestamp,
            'signature': signature,
        }

        response = requests.post(AICERTS_BASE_URL, data=moodle_params, timeout=15)

        if response.status_code != 200:
            return Response(
                {"error": "Failed to connect to AiCerts", "detail": response.text},
                status=status.HTTP_502_BAD_GATEWAY
            )

        api_response = response.json()

        if isinstance(api_response, list) and len(api_response) > 0:
            created_user_data = api_response[0]
            if 'id' in created_user_data:
                # Successfully created in AiCerts → now sync to local DB
                local_user, _ = User.objects.update_or_create(
                    email=validated_data['email'],
                    defaults={
                        'username': validated_data['username'],
                        'name': validated_data['name'],
                        'email': validated_data['email'],
                        'source': 'aicerts',
                        'is_active': True,
                    }
                )
                local_user.set_password(validated_data['password'])
                local_user.save()

                return Response(
                    UserSerializer(local_user).data,
                    status=status.HTTP_201_CREATED
                )

        # Fallback: return AiCerts raw response if something went wrong
        return Response(api_response, status=status.HTTP_400_BAD_REQUEST)


# ===========================
# Provider-Agnostic Authentication Views
# ===========================

class AuthenticationProviderListView(generics.ListAPIView):
    """
    GET: List all active authentication providers
    """
    queryset = AuthenticationProvider.objects.filter(active=True)
    serializer_class = AuthenticationProviderSerializer
    permission_classes = [AllowAny]  # Public endpoint for login page

    def get_queryset(self):
        return super().get_queryset().order_by('position', 'provider_name')


class UserIdentityListView(generics.ListAPIView):
    """
    GET: List authentication identities for the authenticated user
    """
    serializer_class = UserIdentitySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserIdentity.objects.filter(user=self.request.user).select_related('provider')


# ===========================
# Enrollment Management Views
# ===========================

class EnrollmentListView(generics.ListAPIView):
    """
    GET: List enrollments for the authenticated user
    """
    serializer_class = CourseProviderEnrollmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        queryset = CourseProviderEnrollment.objects.filter(user=user).select_related(
            'provider', 'learnership_programme', 'course'
        )

        # Filter by status if provided
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # Filter by programme type if provided
        programme_type = self.request.query_params.get('programme_type')
        if programme_type:
            queryset = queryset.filter(programme_type=programme_type)

        return queryset.order_by('-enrolled_at')


class EnrollmentCreateView(generics.CreateAPIView):
    """
    POST: Create a new enrollment for a user
    """
    queryset = CourseProviderEnrollment.objects.all()
    serializer_class = CourseProviderEnrollmentCreateSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        # Automatically set the user to the authenticated user if not provided
        if not serializer.validated_data.get('user'):
            serializer.save(user=self.request.user, status='pending')
        else:
            serializer.save(status='pending')


class EnrollmentDetailView(generics.RetrieveUpdateAPIView):
    """
    GET: Retrieve enrollment details
    PATCH: Update enrollment status/payment
    """
    serializer_class = CourseProviderEnrollmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Users can only view their own enrollments
        return CourseProviderEnrollment.objects.filter(
            user=self.request.user
        ).select_related('provider', 'learnership_programme', 'course')


# ===========================
# Custom Profile Fields Views
# ===========================

class CustomProfileFieldListView(generics.ListAPIView):
    """
    GET: List custom profile fields (global or provider-specific)
    """
    serializer_class = CustomProfileFieldSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = CustomProfileField.objects.filter(active=True)

        # Filter by provider if provided
        provider_id = self.request.query_params.get('provider')
        if provider_id:
            queryset = queryset.filter(
                Q(provider_id=provider_id) | Q(provider__isnull=True)
            )
        else:
            # Return only global fields if no provider specified
            queryset = queryset.filter(provider__isnull=True)

        return queryset.order_by('display_order', 'field_label')


class UserCustomProfileValueListView(generics.ListAPIView):
    """
    GET: List custom profile values for the authenticated user
    """
    serializer_class = UserCustomProfileValueSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserCustomProfileValue.objects.filter(
            user=self.request.user
        ).select_related('field')


class UserCustomProfileValueUpdateView(generics.UpdateAPIView):
    """
    PATCH: Update or create custom profile value
    """
    serializer_class = UserCustomProfileValueSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserCustomProfileValue.objects.filter(user=self.request.user)

    def perform_update(self, serializer):
        serializer.save(user=self.request.user)


class UserDetailWithIdentitiesView(generics.RetrieveAPIView):
    """
    GET: Retrieve user details with authentication identities and enrollments
    """
    serializer_class = UserWithIdentitiesSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class InstructorsListView(generics.ListAPIView):
    """
    GET: Fetch list of certified instructors for the marketplace/onboarding
    Filters users where is_instructor property is True (role_id == 2)
    Supports pagination and filtering
    
    Query Parameters:
    - limit: Number of instructors per page (default: 12)
    - offset: Pagination offset (default: 0)
    - search: Search by name or email
    """
    serializer_class = UserSerializer
    permission_classes = [AllowAny]  # Public endpoint for discovery
    
    def get_queryset(self):
        # Fetch instructors (role_id == 2)
        queryset = User.objects.filter(
            role_id=2
        ).select_related('facilitator_profile').order_by('-id')
        
        # Optional: Filter by search term
        search = self.request.query_params.get('search', '').strip()
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | 
                Q(email__icontains=search) |
                Q(headline__icontains=search)
            )
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        """Override list to add instructors count"""
        response = super().list(request, *args, **kwargs)
        
        # Add total instructor count to response
        response.data = {
            'count': self.get_queryset().count(),
            'results': response.data if isinstance(response.data, list) else response.data.get('results', response.data)
        }
        
        return response
