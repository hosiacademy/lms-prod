# apps/learnerships/serializers.py
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import (
    LearnershipProgramme,
    ProgrammePhase,
    CourseProvider,
    Course,
    AfricanCountry,
    AfricanCity,
    LearnershipEnrollment,
    PrerequisiteEvidence,
    EnrollmentStatusHistory,
)

# Prerequisites Choices (from your document/Mermaid)
PREREQUISITE_CHOICES = [
    ('high_school_math', 'High school mathematics (algebra, statistics)'),
    ('cs_fundamentals', 'Computer science fundamentals'),
    ('programming_python', 'Programming basics (Python preferred)'),
    ('problem_solving', 'Problem-solving aptitude'),
    ('analytical_thinking', 'Analytical thinking'),
]

# -----------------------------
# Course Serializer (aligned with AiCerts API v1.0/v1.1)
# -----------------------------
class CourseSerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source='provider.name', read_only=True)
    certificate_badge_url = serializers.CharField(source='certificate_badge_url', read_only=True, allow_null=True)
    categories = serializers.CharField(source='category_name', read_only=True)  # From API "categories"

    class Meta:
        model = Course
        fields = (
            'id', 'external_id', 'title', 'shortname', 'summary', 'description',
            'provider', 'provider_name', 'categories', 'certificate_badge_url',
            'last_synced', 'active'
        )
        read_only_fields = ('last_synced', 'active')


# -----------------------------
# Programme Phase Serializer (nested inside programme)
# -----------------------------
class ProgrammePhaseSerializer(serializers.ModelSerializer):
    course_provider = serializers.PrimaryKeyRelatedField(
        queryset=CourseProvider.objects.filter(active=True),
        required=False
    )
    course_provider_name = serializers.CharField(source='course_provider.name', read_only=True)
    courses = CourseSerializer(many=True, read_only=True)

    class Meta:
        model = ProgrammePhase
        fields = (
            'id', 'name', 'order', 'start_date', 'end_date', 
            'duration_weeks', 'description', 
            'course_provider', 'course_provider_name', 'courses'
        )
        read_only_fields = ('duration_weeks', 'course_provider_name', 'courses')

    def validate(self, data):
        # Auto-calculate duration from dates
        start = data.get('start_date')
        end = data.get('end_date')
        if start and end:
            if end < start:
                raise serializers.ValidationError({"end_date": _("End date cannot be before start date.")})
            days = (end - start).days + 1
            weeks = (days + 6) // 7  # Round up to full weeks
            data['duration_weeks'] = weeks
        elif not data.get('duration_weeks'):
            raise serializers.ValidationError({"duration_weeks": _("Duration weeks is required if dates are not provided.")})

        return data


# -----------------------------
# Learnership Programme Serializer (all-in-one)
# -----------------------------
class LearnershipProgrammeSerializer(serializers.ModelSerializer):
    phases = ProgrammePhaseSerializer(many=True, required=False)
    prerequisites = serializers.MultipleChoiceField(
        choices=PREREQUISITE_CHOICES,
        allow_blank=True,
        required=False
    )
    intake_frequency = serializers.ChoiceField(
        choices=[
            ('quarterly', 'Quarterly Intake'),
            ('monthly', 'Monthly Intake'),
            ('six_month', '6-Month Intake'),
            ('annual', 'Annual Intake'),
        ],
        required=False,
        allow_blank=True
    )
    countries = serializers.PrimaryKeyRelatedField(
        queryset=AfricanCountry.objects.all(),
        many=True,
        required=False
    )
    cities = serializers.PrimaryKeyRelatedField(
        queryset=AfricanCity.objects.all(),
        many=True,
        required=False
    )

    # Frontend compatibility fields
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    slug = serializers.SerializerMethodField()
    specialization = serializers.CharField(source='get_role_display', read_only=True)
    description = serializers.CharField(source='focus', read_only=True)

    class Meta:
        model = LearnershipProgramme
        fields = (
            'id', 'title', 'role', 'role_display', 'slug', 'specialization',
            'focus', 'description', 'prerequisites',
            'duration_weeks', 'duration_months', 'intake_frequency',
            'cost_usd', 'countries', 'cities', 'active', 'phases',
            'created_at', 'updated_at'
        )
        read_only_fields = ('created_at', 'updated_at', 'duration_months', 'role_display', 'slug', 'specialization', 'description')

    def get_slug(self, obj):
        """Generate slug from role"""
        return obj.role.replace('_', '-')

    def validate_title(self, value):
        # Allow any title now - will be auto-generated if not provided
        return value

    def create(self, validated_data):
        phases_data = validated_data.pop('phases', [])
        countries = validated_data.pop('countries', [])
        cities = validated_data.pop('cities', [])

        programme = LearnershipProgramme.objects.create(**validated_data)

        # Add countries and cities
        programme.countries.set(countries)
        programme.cities.set(cities)

        # Create phases
        for phase_data in phases_data:
            ProgrammePhase.objects.create(programme=programme, **phase_data)

        return programme

    def update(self, instance, validated_data):
        phases_data = validated_data.pop('phases', [])
        countries = validated_data.pop('countries', None)
        cities = validated_data.pop('cities', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Update countries/cities if provided
        if countries is not None:
            instance.countries.set(countries)
        if cities is not None:
            instance.cities.set(cities)

        # Update or create phases
        instance.phases.all().delete()  # Clear old phases
        for phase_data in phases_data:
            ProgrammePhase.objects.create(programme=instance, **phase_data)

        return instance


# -----------------------------
# Prerequisite Evidence Serializer
# -----------------------------
class PrerequisiteEvidenceSerializer(serializers.ModelSerializer):
    """Serializer for prerequisite evidence uploads"""
    enrollment_id = serializers.IntegerField(write_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    reviewed_by_name = serializers.SerializerMethodField()

    class Meta:
        model = PrerequisiteEvidence
        fields = (
            'id',
            'enrollment_id',
            'prerequisite_key',
            'prerequisite_name',
            'evidence_file',
            'evidence_description',
            'status',
            'status_display',
            'reviewed_by',
            'reviewed_by_name',
            'reviewed_at',
            'reviewer_notes',
            'submitted_at',
            'updated_at',
        )
        read_only_fields = (
            'status',
            'status_display',
            'reviewed_by',
            'reviewed_by_name',
            'reviewed_at',
            'reviewer_notes',
            'submitted_at',
            'updated_at',
        )

    def get_reviewed_by_name(self, obj):
        if obj.reviewed_by:
            return obj.reviewed_by.get_full_name() or obj.reviewed_by.email
        return None

    def validate(self, data):
        """Validate evidence upload"""
        enrollment_id = data.get('enrollment_id')
        prerequisite_key = data.get('prerequisite_key')

        # Check if enrollment exists and belongs to current user
        try:
            enrollment = LearnershipEnrollment.objects.get(id=enrollment_id)
        except LearnershipEnrollment.DoesNotExist:
            raise serializers.ValidationError({'enrollment_id': 'Invalid enrollment ID'})

        # Check if user can upload evidence for this enrollment
        request = self.context.get('request')
        if request and enrollment.user != request.user:
            raise serializers.ValidationError({'enrollment_id': 'You can only upload evidence for your own enrollments'})

        # Check if prerequisite is required for this programme
        if prerequisite_key not in enrollment.programme.prerequisites:
            raise serializers.ValidationError({
                'prerequisite_key': f'Prerequisite {prerequisite_key} is not required for this programme'
            })

        # Check for duplicate evidence (if updating, allow same enrollment+prereq)
        existing = PrerequisiteEvidence.objects.filter(
            enrollment=enrollment,
            prerequisite_key=prerequisite_key
        ).exclude(pk=self.instance.pk if self.instance else None)

        if existing.exists():
            raise serializers.ValidationError({
                'prerequisite_key': 'Evidence for this prerequisite has already been submitted. You can update it instead.'
            })

        return data

    def create(self, validated_data):
        """Create evidence and update enrollment status"""
        enrollment_id = validated_data.pop('enrollment_id')
        enrollment = LearnershipEnrollment.objects.get(id=enrollment_id)

        evidence = PrerequisiteEvidence.objects.create(
            enrollment=enrollment,
            **validated_data
        )

        # Auto-update enrollment status if all evidence submitted
        enrollment.auto_update_status()

        return evidence


# -----------------------------
# Enrollment Status History Serializer
# -----------------------------
class EnrollmentStatusHistorySerializer(serializers.ModelSerializer):
    """Serializer for enrollment status change history"""
    changed_by_name = serializers.SerializerMethodField()

    class Meta:
        model = EnrollmentStatusHistory
        fields = (
            'id',
            'from_status',
            'to_status',
            'changed_by',
            'changed_by_name',
            'reason',
            'changed_at',
        )

    def get_changed_by_name(self, obj):
        if obj.changed_by:
            return obj.changed_by.get_full_name() or obj.changed_by.email
        return 'System'


# -----------------------------
# Learnership Enrollment Serializer
# -----------------------------
class LearnershipEnrollmentSerializer(serializers.ModelSerializer):
    """Serializer for learnership enrollments (supports both individual and company)"""
    programme = LearnershipProgrammeSerializer(read_only=True)
    programme_id = serializers.IntegerField(write_only=True)
    user_name = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    enrollment_type_display = serializers.CharField(source='get_enrollment_type_display', read_only=True)
    prerequisite_evidences = PrerequisiteEvidenceSerializer(many=True, read_only=True)
    status_history = EnrollmentStatusHistorySerializer(many=True, read_only=True)

    # Progress indicators
    has_all_evidence_submitted = serializers.BooleanField(read_only=True)
    has_all_evidence_approved = serializers.BooleanField(read_only=True)

    # Detailed prerequisite status
    prerequisites_status = serializers.SerializerMethodField()

    # Extra write-only fields for creation (especially for anonymous/new users)
    learner_full_name = serializers.CharField(required=False, write_only=True)
    learner_email = serializers.EmailField(required=False, write_only=True)
    learner_phone = serializers.CharField(required=False, write_only=True)
    learner_id_number = serializers.CharField(required=False, write_only=True)
    learner_dob = serializers.CharField(required=False, write_only=True)
    learner_gender = serializers.CharField(required=False, write_only=True)

    class Meta:
        model = LearnershipEnrollment
        fields = (
            'id',
            'enrollment_type',
            'enrollment_type_display',
            'user',
            'user_name',
            'programme',
            'programme_id',
            'status',
            'status_display',
            'enrollment_date',
            'confirmed_date',
            'rejection_reason',
            'admin_notes',
            'company_name',
            'company_contact_person',
            'company_email',
            'company_phone',
            'number_of_learners',
            'selected_country',
            'selected_city',
            'prerequisite_evidences',
            'status_history',
            'has_all_evidence_submitted',
            'has_all_evidence_approved',
            'prerequisites_status',
            'created_at',
            'updated_at',
        )
        read_only_fields = (
            'user',
            'status',
            'status_display',
            'enrollment_type_display',
            'enrollment_date',
            'confirmed_date',
            'rejection_reason',
            'admin_notes',
            'prerequisite_evidences',
            'status_history',
            'has_all_evidence_submitted',
            'has_all_evidence_approved',
            'prerequisites_status',
            'learner_details',
            'selected_country',
            'selected_city',
            'created_at',
            'updated_at',
        )

    def get_user_name(self, obj):
        return obj.user.get_full_name() or obj.user.email

    def get_prerequisites_status(self, obj):
        """Get detailed status for each prerequisite"""
        if not obj.programme.prerequisites:
            return []

        result = []
        for prereq_key in obj.programme.prerequisites:
            # Get readable name from PREREQUISITE_CHOICES
            prereq_name = dict(PREREQUISITE_CHOICES).get(prereq_key, prereq_key)

            evidence = obj.prerequisite_evidences.filter(
                prerequisite_key=prereq_key
            ).first()

            if evidence:
                result.append({
                    'key': prereq_key,
                    'name': prereq_name,
                    'submitted': True,
                    'status': evidence.status,
                    'status_display': evidence.get_status_display(),
                    'evidence_url': evidence.evidence_file.url if evidence.evidence_file else None,
                    'reviewed_at': evidence.reviewed_at,
                    'reviewer_notes': evidence.reviewer_notes if evidence.status == 'rejected' else None,
                })
            else:
                result.append({
                    'key': prereq_key,
                    'name': prereq_name,
                    'submitted': False,
                    'status': 'not_submitted',
                    'status_display': 'Not Submitted',
                    'evidence_url': None,
                    'reviewed_at': None,
                    'reviewer_notes': None,
                })

        return result

    def validate(self, data):
        """Validate enrollment creation (supports both individual and company)"""
        programme_id = data.get('programme_id')
        enrollment_type = data.get('enrollment_type', 'individual')

        # Check if programme exists and is active
        try:
            programme = LearnershipProgramme.objects.get(id=programme_id, active=True)
        except LearnershipProgramme.DoesNotExist:
            raise serializers.ValidationError({'programme_id': 'Invalid or inactive programme'})

        # Validate company-specific fields
        if enrollment_type == 'company':
            if not data.get('company_name'):
                raise serializers.ValidationError({'company_name': 'Company name is required for company enrollments'})
            if not data.get('company_contact_person'):
                raise serializers.ValidationError({'company_contact_person': 'Contact person is required for company enrollments'})
            if not data.get('company_email'):
                raise serializers.ValidationError({'company_email': 'Company email is required for company enrollments'})
            if not data.get('number_of_learners') or data.get('number_of_learners') < 1:
                raise serializers.ValidationError({'number_of_learners': 'Number of learners must be at least 1 for company enrollments'})

        # Check for duplicate individual enrollments only
        if enrollment_type == 'individual':
            request = self.context.get('request')
            if request:
                existing = LearnershipEnrollment.objects.filter(
                    user=request.user,
                    programme=programme,
                    enrollment_type='individual'
                ).exists()
                if existing:
                    raise serializers.ValidationError({
                        'programme_id': 'You are already enrolled in this programme as an individual'
                    })

        return data

    def create(self, validated_data):
        """Create enrollment with provisional status"""
        from django.contrib.auth import get_user_model
        User = get_user_model()

        programme_id = validated_data.pop('programme_id')
        programme = LearnershipProgramme.objects.get(id=programme_id)

        request = self.context.get('request')

        # Pop extra fields
        l_full_name = validated_data.pop('learner_full_name', None)
        l_email = validated_data.pop('learner_email', None)
        l_phone = validated_data.pop('learner_phone', None)
        l_id_number = validated_data.pop('learner_id_number', None)
        l_dob = validated_data.pop('learner_dob', None)
        l_gender = validated_data.pop('learner_gender', None)

        # Handle user assignment - create user if anonymous enrollment
        if request and request.user.is_authenticated:
            user = request.user
        else:
            # Extract email and name based on enrollment type
            enrollment_type = validated_data.get('enrollment_type', 'individual')

            if enrollment_type == 'company':
                # For company enrollments, use company contact details
                email = validated_data.get('company_email')
                full_name = validated_data.get('company_contact_person', '')
            else:
                # For individual enrollments, use learner details
                email = l_email
                full_name = l_full_name

            if not email:
                raise serializers.ValidationError({
                    'email': 'Email is required for enrollment'
                })

            # Split full name into first and last name
            name_parts = full_name.split(maxsplit=1)
            first_name = name_parts[0] if name_parts else ''
            last_name = name_parts[1] if len(name_parts) > 1 else ''

            # Get or create user account
            user, created = User.objects.get_or_create(
                email=email.lower(),
                defaults={
                    'username': email.lower(),
                    'first_name': first_name,
                    'last_name': last_name,
                    'role_id': 3,  # Student
                }
            )

            # Update name if user exists but has no name set
            if not created and not user.first_name and first_name:
                user.first_name = first_name
                user.last_name = last_name
                user.save()

        # Update User profile fields from enrollment data if they are not set
        user_updated = False
        if l_phone and not user.phone:
            user.phone = l_phone
            user_updated = True
        if l_id_number and not user.idnumber:
            user.idnumber = l_id_number
            user_updated = True
        if l_dob and not user.dob:
            user.dob = l_dob
            user_updated = True
        if l_gender and not user.gender:
            user.gender = l_gender
            user_updated = True
        
        if user_updated:
            user.save()

        enrollment = LearnershipEnrollment.objects.create(
            user=user,
            programme=programme,
            status='provisional',  # Always starts as provisional
            **validated_data
        )

        return enrollment


# -----------------------------
# Simple serializers for listings
# -----------------------------
class LearnershipEnrollmentListSerializer(serializers.ModelSerializer):
    """Simplified serializer for enrollment lists (shows both individual and company)"""
    programme_title = serializers.CharField(source='programme.title', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    enrollment_type_display = serializers.CharField(source='get_enrollment_type_display', read_only=True)
    enrollee_name = serializers.SerializerMethodField()

    class Meta:
        model = LearnershipEnrollment
        fields = (
            'id',
            'enrollment_type',
            'enrollment_type_display',
            'enrollee_name',
            'programme_title',
            'status',
            'status_display',
            'enrollment_date',
            'confirmed_date',
            'number_of_learners',
        )

    def get_enrollee_name(self, obj):
        """Return company name for company enrollments, user name for individual"""
        if obj.enrollment_type == 'company' and obj.company_name:
            return f"{obj.company_name} ({obj.number_of_learners or 0} learners)"
        return obj.user.get_full_name() or obj.user.email


class PrerequisiteEvidenceListSerializer(serializers.ModelSerializer):
    """Simplified serializer for evidence lists"""
    student_name = serializers.SerializerMethodField()
    programme_title = serializers.CharField(source='enrollment.programme.title', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = PrerequisiteEvidence
        fields = (
            'id',
            'student_name',
            'programme_title',
            'prerequisite_name',
            'status',
            'status_display',
            'submitted_at',
        )

    def get_student_name(self, obj):
        return obj.enrollment.user.get_full_name() or obj.enrollment.user.email

# -----------------------------
# African Country & City Serializers (phone_code added!)
# -----------------------------
class AfricanCountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = AfricanCountry
        fields = ('id', 'code', 'name', 'phone_code')  # ← phone_code added here

class AfricanCitySerializer(serializers.ModelSerializer):
    class Meta:
        model = AfricanCity
        fields = ('id', 'name', 'country')