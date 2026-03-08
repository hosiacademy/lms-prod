from rest_framework import serializers
from .models import (
    LearnershipProgramme,
    LearnershipPhase,
    LearnershipSchedule,
    LearnershipEnrollment,
    PrerequisiteEvidence,
    EnrollmentStatusHistory,
    EnrollmentStatus,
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
# Learnership Enrollment Serializer (Basic)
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


# =====================================================
# LEARNERSHIP ENROLLMENT SERIALIZERS (NEW - Enhanced)
# =====================================================

class PrerequisiteEvidenceSerializer(serializers.ModelSerializer):
    """Serializer for uploading prerequisite evidence"""
    class Meta:
        model = PrerequisiteEvidence
        fields = (
            'id', 'enrollment', 'prerequisite_key', 'prerequisite_name',
            'evidence_file', 'file_type', 'file_size', 'evidence_description',
            'status', 'uploaded_at', 'review_notes',
        )
        read_only_fields = ('id', 'enrollment', 'status', 'uploaded_at', 'review_notes')


class LearnershipEnrollmentCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating a new learnership enrollment.
    Handles both individual and corporate enrollments.
    """
    user_data = serializers.DictField(write_only=True, required=False)
    corporate_learners = serializers.ListField(
        child=serializers.DictField(),
        write_only=True,
        required=False
    )
    evidence = serializers.ListField(
        child=serializers.DictField(),
        write_only=True,
        required=False
    )
    company = serializers.DictField(write_only=True, required=False)
    payment_option = serializers.ChoiceField(
        choices=['upfront', 'installments'],
        default='installments'
    )
    payment_status = serializers.ChoiceField(
        choices=[('pending', 'Pending'), ('paid', 'Paid')],
        default='pending'
    )
    amount_paid = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False
    )
    programme_title = serializers.CharField(source='programme.title', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = LearnershipEnrollment
        fields = (
            'id', 'programme', 'programme_title', 'user', 'user_email', 'user_name',
            'enrollment_type', 'status', 'payment_option', 'payment_status',
            'amount_paid', 'currency', 'user_data', 'corporate_learners',
            'evidence', 'company', 'enrolled_at', 'metadata',
        )
        read_only_fields = ('id', 'user', 'status', 'enrolled_at')
    
    def create(self, validated_data):
        user_data = validated_data.pop('user_data', {})
        corporate_learners = validated_data.pop('corporate_learners', [])
        evidence_data = validated_data.pop('evidence', [])
        company_data = validated_data.pop('company', {})
        payment_option = validated_data.pop('payment_option', 'installments')
        
        is_corporate = bool(corporate_learners) or bool(company_data)
        validated_data['enrollment_type'] = 'corporate' if is_corporate else 'individual'
        
        request = self.context.get('request')
        user = None
        
        if is_corporate:
            user = request.user if request and request.user.is_authenticated else None
        else:
            if user_data:
                email = user_data.get('email')
                if email:
                    user, created = User.objects.get_or_create(
                        email=email,
                        defaults={
                            'username': email,
                            'first_name': user_data.get('full_name', '').split()[0] if user_data.get('full_name') else '',
                            'last_name': ' '.join(user_data.get('full_name', '').split()[1:]) if user_data.get('full_name') and len(user_data.get('full_name', '').split()) > 1 else '',
                        }
                    )
                    user.save()
        
        if user:
            validated_data['user'] = user
        
        if is_corporate and company_data:
            validated_data['company_name'] = company_data.get('name', '')
            validated_data['company_registration_number'] = company_data.get('registration_number', '')
            validated_data['company_tax_number'] = company_data.get('tax_number', '')
            validated_data['company_contact_person'] = company_data.get('contact_person', '')
            validated_data['company_email'] = company_data.get('email', '')
            validated_data['company_phone'] = company_data.get('phone', '')
            validated_data['company_address'] = company_data.get('address', '')
        
        validated_data['payment_option'] = payment_option
        if validated_data.get('amount_paid') is not None:
            validated_data['payment_status'] = 'pending'
        
        enrollment = super().create(validated_data)
        
        if not is_corporate and evidence_data:
            for evidence_item in evidence_data:
                PrerequisiteEvidence.objects.create(
                    enrollment=enrollment,
                    prerequisite_key=evidence_item.get('prerequisite_key', ''),
                    prerequisite_name=evidence_item.get('prerequisite_name', ''),
                    evidence_description=evidence_item.get('description', ''),
                    status='pending_submission' if not evidence_item.get('file_path') else 'submitted',
                )
        
        if is_corporate and corporate_learners:
            self._send_corporate_invitations(enrollment, corporate_learners)
        
        return enrollment
    
    def _send_corporate_invitations(self, enrollment, corporate_learners):
        """Send enrollment invitation emails to corporate learners"""
        try:
            from apps.notifications.tasks import send_learnership_invitation_task
            for learner in corporate_learners:
                send_learnership_invitation_task.delay(
                    enrollment_id=enrollment.id,
                    learner_name=learner.get('full_name', ''),
                    learner_email=learner.get('email', ''),
                )
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to send corporate invitations: {e}")


class LearnershipEnrollmentDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for viewing enrollment information"""
    programme = LearnershipProgrammeSerializer(read_only=True)
    user = serializers.StringRelatedField(read_only=True)
    schedules = LearnershipScheduleSerializer(many=True, read_only=True)
    prerequisite_evidences = PrerequisiteEvidenceSerializer(many=True, read_only=True)
    verified_by = serializers.StringRelatedField(read_only=True)
    has_all_evidence_submitted = serializers.BooleanField(read_only=True)
    has_all_evidence_approved = serializers.BooleanField(read_only=True)
    pending_evidence_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = LearnershipEnrollment
        fields = (
            'id', 'programme', 'user', 'enrollment_type', 'status',
            'payment_status', 'amount_paid', 'currency', 'payment_option',
            'prerequisites_verified', 'verification_notes', 'verified_by',
            'verified_at', 'enrolled_at', 'confirmed_at', 'started_at',
            'completed_at', 'schedules', 'prerequisite_evidences',
            'has_all_evidence_submitted', 'has_all_evidence_approved',
            'pending_evidence_count', 'active', 'metadata',
            'company_name', 'company_registration_number', 'company_tax_number',
            'company_contact_person', 'company_email', 'company_phone',
            'company_address',
        )
