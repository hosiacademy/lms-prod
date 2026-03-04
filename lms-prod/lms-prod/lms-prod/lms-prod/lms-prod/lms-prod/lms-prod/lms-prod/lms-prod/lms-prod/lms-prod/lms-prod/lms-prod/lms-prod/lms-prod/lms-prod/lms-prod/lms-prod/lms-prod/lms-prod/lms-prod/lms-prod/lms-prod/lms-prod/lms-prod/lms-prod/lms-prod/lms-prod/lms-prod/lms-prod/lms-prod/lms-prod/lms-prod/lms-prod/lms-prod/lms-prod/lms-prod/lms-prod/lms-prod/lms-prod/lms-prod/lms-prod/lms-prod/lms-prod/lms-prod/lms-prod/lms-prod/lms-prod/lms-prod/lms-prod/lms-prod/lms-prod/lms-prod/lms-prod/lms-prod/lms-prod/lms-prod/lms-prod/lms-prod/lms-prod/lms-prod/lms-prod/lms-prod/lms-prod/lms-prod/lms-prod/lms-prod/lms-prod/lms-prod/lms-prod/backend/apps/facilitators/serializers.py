# apps/facilitators/serializers.py

from rest_framework import serializers
from django.contrib.auth import get_user_model

from .models import (
    FacilitatorProfile, CourseAssignment, FacilitatorRating, 
    OvertimeRequest, EarningsAccrual, FacilitatorAttendance, AssignmentDailySchedule
)

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model."""
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'name', 'headline', 'about', 
            'short_details', 'image_url', 'hourly_rate', 'balance'
        ]

    def get_image_url(self, obj):
        request = self.context.get('request')
        if hasattr(obj, 'get_profile_picture_url'):
            return obj.get_profile_picture_url(request)
        return None


class FacilitatorProfileSerializer(serializers.ModelSerializer):
    """Serializer for FacilitatorProfile model."""
    user = UserSerializer(read_only=True)
    current_course_count = serializers.IntegerField(read_only=True)
    utilization_rate = serializers.FloatField(read_only=True)
    
    total_accrued = serializers.SerializerMethodField()
    current_balance = serializers.FloatField(source='user.balance', read_only=True)
    hourly_rate = serializers.DecimalField(source='user.hourly_rate', max_digits=10, decimal_places=2, required=False)
    
    class Meta:
        model = FacilitatorProfile
        fields = [
            'id', 'facilitator_id', 'user', 'facilitator_type',
            'employee_number', 'department', 'specialization',
            'qualifications', 'years_experience',
            'work_phone', 'work_email', 'office_location',
            'is_available', 'is_active', 'is_suspended', 'max_courses',
            'overall_rating', 'performance_band',
            'total_courses_taught', 'total_students_taught',
            'average_student_rating', 'completion_rate',
            'date_hired', 'contract_expiry',
            'current_course_count', 'utilization_rate',
            'cv', 'certificates',
            'hourly_rate', 'total_accrued', 'current_balance',
            'primary_provider',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'facilitator_id', 'overall_rating', 'performance_band',
            'total_courses_taught', 'total_students_taught',
            'average_student_rating', 'completion_rate',
            'current_course_count', 'utilization_rate',
            'cv', 'certificates',
            'total_accrued', 'current_balance',
            'created_at', 'updated_at'
        ]

    def get_total_accrued(self, obj):
        from django.db.models import Sum
        return obj.earnings.aggregate(total=Sum('total_amount'))['total'] or 0.0


class PublicFacilitatorSerializer(serializers.ModelSerializer):
    """Serializer for public facilitator profiles."""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = FacilitatorProfile
        fields = [
            'id', 'user', 'specialization'
        ]


class CourseAssignmentSerializer(serializers.ModelSerializer):
    """Serializer for CourseAssignment model."""
    facilitator = FacilitatorProfileSerializer(read_only=True)
    assigned_by = UserSerializer(read_only=True)
    
    class Meta:
        model = CourseAssignment
        fields = [
            'id', 'assignment_id', 'facilitator', 'course',
            'status', 'assigned_by', 'assigned_date',
            'start_date', 'expected_end_date', 'actual_end_date',
            'assignment_notes', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'assignment_id', 'assigned_by', 'assigned_date',
            'created_at', 'updated_at'
        ]


class FacilitatorRatingSerializer(serializers.ModelSerializer):
    """Serializer for FacilitatorRating model."""
    facilitator = FacilitatorProfileSerializer(read_only=True)
    student = UserSerializer(read_only=True)
    
    class Meta:
        model = FacilitatorRating
        fields = [
            'id', 'facilitator', 'course', 'student',
            'rating', 'review', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class PerformanceMetricsSerializer(serializers.Serializer):
    """Serializer for performance metrics."""
    facilitator_id = serializers.CharField()
    overall_rating = serializers.FloatField()
    performance_band = serializers.CharField()
    average_student_rating = serializers.FloatField()
    completion_rate = serializers.FloatField()
    total_courses = serializers.IntegerField()
    total_students = serializers.IntegerField()


class AssignmentSuggestionSerializer(serializers.Serializer):
    """Serializer for assignment suggestions."""
    facilitator = FacilitatorProfileSerializer()
    suitability_score = serializers.FloatField()
    current_assignments = serializers.IntegerField()
    utilization_rate = serializers.FloatField()


class OvertimeRequestSerializer(serializers.ModelSerializer):
    """Serializer for OvertimeRequest model."""
    facilitator_name = serializers.CharField(source='facilitator.user.name', read_only=True)
    assignment_title = serializers.CharField(source='assignment.training_item.__str__', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.name', read_only=True)

    class Meta:
        model = OvertimeRequest
        fields = [
            'id', 'facilitator', 'facilitator_name', 'assignment', 'assignment_title',
            'date', 'hours', 'reason', 'status', 'approved_by', 'approved_by_name',
            'approval_date', 'admin_notes', 'created_at'
        ]
        read_only_fields = ['status', 'approved_by', 'approval_date', 'created_at']


class EarningsAccrualSerializer(serializers.ModelSerializer):
    """Serializer for EarningsAccrual model."""
    assignment_title = serializers.CharField(source='assignment.training_item.__str__', read_only=True)

    class Meta:
        model = EarningsAccrual
        fields = [
            'id', 'facilitator', 'assignment', 'assignment_title',
            'overtime_request', 'hours', 'hourly_rate', 'total_amount',
            'status', 'accrued_at', 'paid_at'
        ]
        read_only_fields = ['accrued_at']

class AssignmentDailyScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssignmentDailySchedule
        fields = ['id', 'assignment', 'date', 'scheduled_hours', 'topic']

class FacilitatorAttendanceSerializer(serializers.ModelSerializer):
    assignment_title = serializers.CharField(source='assignment.training_item.__str__', read_only=True)
    
    class Meta:
        model = FacilitatorAttendance
        fields = [
            'id', 'facilitator', 'assignment', 'assignment_title', 'type',
            'clock_in', 'clock_out', 'actual_duration', 'accrued_hours',
            'overtime_hours', 'justification', 'status', 'latitude', 'longitude'
        ]
        read_only_fields = ['actual_duration', 'accrued_hours', 'overtime_hours', 'status']