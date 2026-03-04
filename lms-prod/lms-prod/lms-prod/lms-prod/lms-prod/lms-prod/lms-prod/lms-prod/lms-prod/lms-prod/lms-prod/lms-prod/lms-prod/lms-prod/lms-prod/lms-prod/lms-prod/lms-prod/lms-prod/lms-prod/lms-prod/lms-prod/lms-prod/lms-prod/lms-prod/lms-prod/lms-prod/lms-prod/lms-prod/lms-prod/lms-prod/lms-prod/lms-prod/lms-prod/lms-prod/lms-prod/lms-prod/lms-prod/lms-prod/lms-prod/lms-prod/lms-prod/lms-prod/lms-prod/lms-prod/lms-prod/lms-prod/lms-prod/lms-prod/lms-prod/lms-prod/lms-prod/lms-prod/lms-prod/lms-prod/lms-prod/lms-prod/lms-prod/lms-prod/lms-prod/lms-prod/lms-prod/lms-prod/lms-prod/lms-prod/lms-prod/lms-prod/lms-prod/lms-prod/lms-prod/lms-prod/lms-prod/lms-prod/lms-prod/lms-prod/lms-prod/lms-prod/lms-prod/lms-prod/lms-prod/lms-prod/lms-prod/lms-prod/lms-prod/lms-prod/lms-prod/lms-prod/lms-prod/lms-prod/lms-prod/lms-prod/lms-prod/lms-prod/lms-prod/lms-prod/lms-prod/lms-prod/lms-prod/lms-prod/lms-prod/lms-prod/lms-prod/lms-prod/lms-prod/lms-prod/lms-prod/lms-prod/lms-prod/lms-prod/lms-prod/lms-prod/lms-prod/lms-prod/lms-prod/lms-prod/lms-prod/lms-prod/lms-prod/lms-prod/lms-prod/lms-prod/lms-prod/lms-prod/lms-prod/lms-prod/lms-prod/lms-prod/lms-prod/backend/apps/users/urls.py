# apps/users/urls.py

from django.urls import path
from .views import (
    UserListView, UserCreateView, AuthenticationProviderListView,
    UserIdentityListView, EnrollmentListView, EnrollmentCreateView,
    EnrollmentDetailView, CustomProfileFieldListView,
    UserCustomProfileValueListView, UserCustomProfileValueUpdateView,
    UserDetailWithIdentitiesView, InstructorsListView, CheckEmailView
)
from .views_profiles import (
    list_profiles, get_my_profile, update_my_profile,
    upload_profile_picture, test_images
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

app_name = 'users'  # Enables reverse('users:user-list') in templates/code

urlpatterns = [
    # Authentication
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # LMS Profile Endpoints
    path('profiles/', list_profiles, name='profile-list'),  # List all user profiles
    path('profiles/me/', get_my_profile, name='my-profile'),  # Get my profile
    path('profiles/me/update/', update_my_profile, name='update-profile'),  # Update my profile
    path('profiles/upload-picture/', upload_profile_picture, name='upload-picture'),  # Upload profile picture
    path('profiles/test-images/', test_images, name='test-images'),  # TEST endpoint to verify images

    # User Sync & Creation
    path('users/sync/', UserListView.as_view(), name='user-sync'),
    path('users/create/', UserCreateView.as_view(), name='user-create'),
    path('users/me/', UserDetailWithIdentitiesView.as_view(), name='user-me'),
    path('users/instructors/', InstructorsListView.as_view(), name='instructors-list'),
    path('users/check-email/', CheckEmailView.as_view(), name='check-email'),

    # Authentication Providers
    path('providers/', AuthenticationProviderListView.as_view(), name='provider-list'),
    path('identities/', UserIdentityListView.as_view(), name='identity-list'),

    # Enrollments
    path('enrollments/', EnrollmentListView.as_view(), name='enrollment-list'),
    path('enrollments/create/', EnrollmentCreateView.as_view(), name='enrollment-create'),
    path('enrollments/<int:pk>/', EnrollmentDetailView.as_view(), name='enrollment-detail'),

    # Custom Profile Fields
    path('profile-fields/', CustomProfileFieldListView.as_view(), name='field-list'),
    path('profile-values/', UserCustomProfileValueListView.as_view(), name='value-list'),
    path('profile-values/<int:pk>/', UserCustomProfileValueUpdateView.as_view(), name='value-update'),
]