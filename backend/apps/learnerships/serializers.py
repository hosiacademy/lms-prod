from rest_framework import serializers
from .models import (
    LearnershipProgramme,
    LearnershipPhase,
    LearnershipSchedule,
    LearnershipEnrollment
)
from apps.users.models import User
from apps.payments.serializer_fields import LocalizedPriceField, CurrencyField, FormattedPriceField


# -----------------------------
# Learnership Phase Serializer
# -----------------------------
class LearnershipPhaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearnershipPhase
        fields = ('id', 'name', 'order', 'start_date', 'end_date', 'duration_weeks', 'description')


# -----------------------------
# Learnership Schedule Serializer
# -----------------------------
class LearnershipScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearnershipSchedule
        fields = (
            'id', 'phase', 'start_date', 'end_date', 
            'country', 'location', 'venue', 
            'current_participants', 'max_participants', 'notes'
        )


# -----------------------------
# Learnership Programme Serializer
# -----------------------------
class LearnershipProgrammeSerializer(serializers.ModelSerializer):
    phases = LearnershipPhaseSerializer(many=True, read_only=True)
    
    # Localized Pricing
    price = LocalizedPriceField(source='cost_usd', read_only=True)
    currency = CurrencyField(read_only=True)
    formatted_price = FormattedPriceField(source='*', price_field='cost_usd', read_only=True)

    class Meta:
        model = LearnershipProgramme
        fields = [
            'id', 'title', 'role', 'slug', 'specialization', 'nqf_level',
            'duration_months', 'duration_weeks', 'description', 'focus',
            'prerequisites', 'entry_requirements', 'career_outcomes',
            'target_audience', 'category', 'status', 'max_participants',
            'current_participants', 'enrollment_deadline', 'start_date',
            'end_date', 'provider', 'accreditation_body', 'certificate',
            'delivery_mode', 'location', 'country', 'city', 'stipend_amount',
            'cost_usd', 'price', 'currency', 'formatted_price',
            'is_funded', 'is_featured', 'active', 'image_url', 'skills',
            'modules', 'intake_frequency', 'created_at', 'updated_at', 'phases'
        ]

    def create(self, validated_data):
        phases_data = validated_data.pop('phases', [])
        programme = LearnershipProgramme.objects.create(**validated_data)
        for phase_data in phases_data:
            LearnershipPhase.objects.create(programme=programme, **phase_data)
        return programme

    def update(self, instance, validated_data):
        phases_data = validated_data.pop('phases', [])
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Update or create phases
        for phase_data in phases_data:
            phase_id = phase_data.get('id', None)
            if phase_id:
                phase = LearnershipPhase.objects.get(id=phase_id, programme=instance)
                for key, val in phase_data.items():
                    setattr(phase, key, val)
                phase.save()
            else:
                LearnershipPhase.objects.create(programme=instance, **phase_data)

        return instance


# -----------------------------
# Learnership Enrollment Serializer
# -----------------------------
class LearnershipEnrollmentSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    programme = serializers.PrimaryKeyRelatedField(queryset=LearnershipProgramme.objects.all())
    
    # Additional fields for display
    programme_title = serializers.CharField(source='programme.title', read_only=True)
    programme_slug = serializers.CharField(source='programme.slug', read_only=True)
    instructor_name = serializers.CharField(source='programme.instructor.name', read_only=True)
    instructor_id = serializers.IntegerField(source='programme.instructor.id', read_only=True, allow_null=True)
    
    class Meta:
        model = LearnershipEnrollment
        fields = (
            'id', 'user', 'programme', 'programme_title', 'programme_slug',
            'instructor_name', 'instructor_id',
            'active', 'enrolled_at'
        )
        read_only_fields = ('enrolled_at',)

    def create(self, validated_data):
        schedules_data = validated_data.pop('schedules', [])
        enrollment = LearnershipEnrollment.objects.create(**validated_data)
        for schedule_data in schedules_data:
            LearnershipSchedule.objects.create(enrollment=enrollment, **schedule_data)
        return enrollment

    def update(self, instance, validated_data):
        schedules_data = validated_data.pop('schedules', [])
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()

        # Update or create schedules
        for schedule_data in schedules_data:
            schedule_id = schedule_data.get('id', None)
            if schedule_id:
                schedule = LearnershipSchedule.objects.get(id=schedule_id, enrollment=instance)
                for key, val in schedule_data.items():
                    setattr(schedule, key, val)
                schedule.save()
            else:
                LearnershipSchedule.objects.create(enrollment=instance, **schedule_data)

        return instance
