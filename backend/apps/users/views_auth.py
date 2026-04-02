from rest_framework import generics, serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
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


class SetPasswordView(APIView):
    """
    POST /api/v1/auth/set-password/
    Creates/sets a password for a user after successful EFT payment enrollment.
    Requires the payment reference to verify the user's identity.
    Accepts: { new_password, reference }
    """
    permission_classes = []  # No auth required — user may not have a password yet

    def post(self, request, *args, **kwargs):
        new_password = request.data.get('new_password', '').strip()
        reference = request.data.get('reference', '').strip()

        if not new_password or len(new_password) < 8:
            return Response({'detail': 'Password must be at least 8 characters.'}, status=status.HTTP_400_BAD_REQUEST)

        if not reference:
            return Response({'detail': 'Payment reference is required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Look up the enrollment by reference to find the user
        try:
            from apps.payments.models import PaymentTransaction
            transaction = PaymentTransaction.objects.select_related('user').filter(reference=reference).first()
            if not transaction or not transaction.user:
                return Response({'detail': 'No enrollment found for this reference.'}, status=status.HTTP_404_NOT_FOUND)
            user = transaction.user
        except Exception:
            return Response({'detail': 'Could not verify payment reference.'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save(update_fields=['password'])
        return Response({'detail': 'Password set successfully.'}, status=status.HTTP_200_OK)
