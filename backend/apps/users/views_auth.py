from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

# Import existing serializers
from .serializers import UserSerializer
from .dashboard_serializers import build_dashboard_data


class CustomTokenObtainPairSerializer(serializers.Serializer):
    """
    JWT login serializer that accepts EMAIL and password.
    Returns access/refresh tokens + user profile + dashboard data.
    """
    
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(write_only=True)
    access = serializers.CharField(read_only=True)
    refresh = serializers.CharField(read_only=True)
    user = UserSerializer(read_only=True)
    dashboard = serializers.DictField(read_only=True)
    
    def validate(self, attrs):
        # Get email and password from request
        email = attrs.get('email')
        password = attrs.get('password')
        
        if not email or not password:
            raise serializers.ValidationError({'detail': 'Email and password are required'})
        
        # Find user by email
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({'detail': 'No active account found with the given credentials'})
        
        # Check if user is active
        if not user.is_active:
            raise serializers.ValidationError({'detail': 'No active account found with the given credentials'})
        
        # Verify password
        if not user.check_password(password):
            raise serializers.ValidationError({'detail': 'No active account found with the given credentials'})
        
        # Create tokens
        refresh = RefreshToken.for_user(user)
        
        data = {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data,
            'dashboard': build_dashboard_data(user),
        }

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
