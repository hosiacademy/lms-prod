# apps/users/serializers.py

from rest_framework import serializers
from .models import (
    User, AuthenticationProvider, UserIdentity,
    CourseProviderEnrollment, CustomProfileField, UserCustomProfileValue
)


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for reading/displaying existing User instances from the Infix LMS database.
    Uses the real fields from the 'users' table.
    """
    full_name = serializers.CharField(source='name', read_only=True)
    profile_picture = serializers.SerializerMethodField()  # Smart profile picture with default fallback
    location_string = serializers.CharField(read_only=True)  # Formatted "City, Country"
    specialization = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'full_name', 'name', 'role_id',
            'photo', 'image', 'avatar', 'profile_picture',
            'gender',
            'headline', 'phone', 'address', 'city', 'country', 'zip', 'dob', 'location_string',
            'about', 'short_details', 'specialization',
            'facebook', 'twitter', 'linkedin', 'instagram', 'youtube',
            'balance', 'currency_id', 'special_commission',
            'payout', 'payout_icon', 'payout_email',
            'bank_name', 'branch_name', 'bank_account_number', 'account_holder_name', 'bank_type',
            'zoom_api_key_of_user', 'zoom_api_serect_of_user',
            'is_active', 'is_staff', 'is_superuser',
            'date_joined', 'last_login'
        ]
        read_only_fields = [
            'id', 'balance', 'date_joined', 'last_login',
            'is_staff', 'is_superuser', 'profile_picture'
        ]

    def get_profile_picture(self, obj):
        """Get profile picture with fallback to gender-based default"""
        request = self.context.get('request')
        return obj.get_profile_picture_url(request)

    def get_specialization(self, obj):
        """Get specialization from FacilitatorProfile if it exists."""
        if hasattr(obj, 'facilitator_profile'):
            return obj.facilitator_profile.specialization
        return None

    def to_representation(self, instance):
        """
        Add human-readable role name.
        Common mapping: 1=Admin, 2=Instructor, 3=Student
        """
        ret = super().to_representation(instance)
        role_map = {1: 'Admin', 2: 'Instructor', 3: 'Student'}
        ret['role_name'] = role_map.get(instance.role_id, 'Unknown')
        return ret


class UserCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new users (local registration or future sync).
    Handles password securely.
    """
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        help_text="Leave empty if syncing from external source"
    )

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'name', 'phone',
            'role_id', 'headline', 'about', 'payout_email'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True},
            'name': {'required': True}
        }

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class UserUpdateSerializer(serializers.ModelSerializer):
    """
    For partial updates (profile editing by user or admin)
    """
    class Meta:
        model = User
        fields = [
            'name', 'headline', 'phone', 'address', 'city', 'country', 'zip',
            'gender', 'dob',
            'about', 'short_details', 'facebook', 'twitter', 'linkedin',
            'instagram', 'youtube', 'payout_email', 'bank_name',
            'branch_name', 'bank_account_number', 'account_holder_name'
        ]


class AuthenticationProviderSerializer(serializers.ModelSerializer):
    """Serializer for authentication providers"""
    class Meta:
        model = AuthenticationProvider
        fields = [
            'id', 'provider_type', 'provider_name', 'config',
            'is_default', 'active', 'position', 'icon_url',
            'button_text', 'button_color', 'description'
        ]
        read_only_fields = ['id']


class UserIdentitySerializer(serializers.ModelSerializer):
    """Serializer for user identities"""
    provider_name = serializers.CharField(source='provider.provider_name', read_only=True)

    class Meta:
        model = UserIdentity
        fields = [
            'id', 'provider', 'provider_name', 'external_id',
            'email', 'username', 'metadata', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


# ===========================
# Enrollment & Profile Enhancement Serializers
# ===========================

class CourseProviderEnrollmentSerializer(serializers.ModelSerializer):
    """Serializer for course/programme enrollments"""
    provider_name = serializers.CharField(source='provider.name', read_only=True)
    programme_title = serializers.CharField(source='learnership_programme.title', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)

    class Meta:
        model = CourseProviderEnrollment
        fields = [
            'id', 'user', 'provider', 'provider_name',
            'learnership_programme', 'programme_title',
            'course', 'course_title',
            'status', 'programme_type', 'enrolled_at', 'updated_at'
        ]
        read_only_fields = ['id', 'enrolled_at', 'updated_at']


class CourseProviderEnrollmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new enrollments"""
    class Meta:
        model = CourseProviderEnrollment
        fields = [
            'provider', 'learnership_programme', 'course', 'programme_type'
        ]


class CustomProfileFieldSerializer(serializers.ModelSerializer):
    """Serializer for custom profile field definitions"""
    provider_name = serializers.CharField(source='provider.name', read_only=True)

    class Meta:
        model = CustomProfileField
        fields = '__all__'


class UserCustomProfileValueSerializer(serializers.ModelSerializer):
    """Serializer for user-supplied custom profile values"""
    field_label = serializers.CharField(source='field.field_label', read_only=True)

    class Meta:
        model = UserCustomProfileValue
        fields = '__all__'
        read_only_fields = ['user']


class UserWithIdentitiesSerializer(UserSerializer):
    """
    Comprehensive user serializer including identities and enrollments.
    """
    identities = UserIdentitySerializer(many=True, read_only=True)
    enrollments = CourseProviderEnrollmentSerializer(
        source='course_provider_enrollments',
        many=True,
        read_only=True
    )

    class Meta(UserSerializer.Meta):
        fields = UserSerializer.Meta.fields + ['identities', 'enrollments']