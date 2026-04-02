from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views_auth import CustomTokenObtainPairView, UserProfileView, DashboardView, SetPasswordView

urlpatterns = [
    path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/', UserProfileView.as_view(), name='user_profile'),
    path('dashboard/', DashboardView.as_view(), name='user_dashboard'),
    path('set-password/', SetPasswordView.as_view(), name='set_password'),
]
