from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .serializers import UserSerializer
from .dashboard_serializers import build_dashboard_data


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Extends the default JWT login response to include the user profile
    and role-specific dashboard data alongside the access/refresh tokens.
    """

    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user

        # Attach user profile
        data['user'] = UserSerializer(user).data
        # Attach role-specific dashboard data
        data['dashboard'] = build_dashboard_data(user)

        return data


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    GET: Return full profile of the authenticated user.
    PATCH: Update allowed fields.
    """
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class DashboardView(generics.GenericAPIView):
    """
    GET /api/v1/auth/dashboard/
    Returns the role-specific dashboard data for the currently authenticated user.
    Call this any time during a session to refresh dashboard state.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user
        return Response({
            'user': UserSerializer(user).data,
            'dashboard': build_dashboard_data(user),
        })
