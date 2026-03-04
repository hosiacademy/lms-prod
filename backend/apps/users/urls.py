# apps/users/urls.py

from django.urls import path
from .views import UserListView, UserCreateView, CheckEmailView

app_name = 'users'  # Enables reverse('users:user-list') in templates/code

urlpatterns = [
    # GET: Check if an email already exists (used by enrollment wizard step 3)
    # Example: /api/v1/users/check-email/?email=user@example.com
    path('check-email/', CheckEmailView.as_view(), name='check-email'),

    # GET: Fetch/sync users from AiCerts (search by ?key=email&value=example@domain.com)
    # Example: /api/v1/users/sync/?key=email&value=john@example.com
    path('sync/', UserListView.as_view(), name='user-sync'),

    # POST: Create a new user via AiCerts API and sync to local DB
    # Example: /api/v1/users/create/
    path('create/', UserCreateView.as_view(), name='user-create'),

    # Optional: allow POST to the base users/ endpoint to maps to create for backward compatibility
    path('', UserCreateView.as_view(), name='user-base-create'),
]