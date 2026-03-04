# apps/learnerships/views.py
from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django_filters.rest_framework import DjangoFilterBackend
from django.http import JsonResponse
from django.views.generic import View
from .models import (
    LearnershipProgramme,
    AfricanCountry,
    AfricanCity,
    Course,
    LearnershipEnrollment,
    PrerequisiteEvidence,
)
from .serializers import (
    LearnershipProgrammeSerializer,
    LearnershipEnrollmentSerializer,
    LearnershipEnrollmentListSerializer,
    PrerequisiteEvidenceSerializer,
    PrerequisiteEvidenceListSerializer,
    AfricanCountrySerializer,
    AfricanCitySerializer,
)
from .filters import LearnershipProgrammeFilter
from apps.industry_based_training.models import AiCertsCourse as IndustryCourse


# ─────────────────────────────────────────────────────
# Learnership Programme ViewSet (Public read, Authenticated write)
# ─────────────────────────────────────────────────────
class LearnershipProgrammeViewSet(viewsets.ModelViewSet):
    queryset = LearnershipProgramme.objects.filter(active=True)
    serializer_class = LearnershipProgrammeSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = LearnershipProgrammeFilter
    search_fields = ['title', 'focus', 'description', 'overview']
    ordering_fields = ['title', 'cost_usd', 'duration_weeks', 'duration_months', 'created_at', 'updated_at']
    ordering = ['-created_at']

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return LearnershipProgramme.objects.all()
        return self.queryset

    @action(detail=False, methods=['get'])
    def active(self, request):
        """List only active programmes (for public frontend)"""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


# ─────────────────────────────────────────────────────
# African City Autocomplete (for admin chained country → city)
# ─────────────────────────────────────────────────────
class AfricanCityAutocomplete(View):
    def get(self, request):
        country_id = request.GET.get('country')
        results = []
        if country_id:
            cities = AfricanCity.objects.filter(country_id=country_id).order_by('name')
            results = [{'id': c.id, 'text': c.name} for c in cities]  # Only city name
        return JsonResponse({'results': results})


# ─────────────────────────────────────────────────────
# Cities Autocomplete (for dynamic countries → cities chaining)
# ─────────────────────────────────────────────────────
class CityAutocomplete(View):
    def get(self, request):
        country_ids_str = request.GET.get('countries', '')
        country_ids = [int(cid) for cid in country_ids_str.split(',') if cid.strip().isdigit()]
        results = []
        if country_ids:
            cities = AfricanCity.objects.filter(country_id__in=country_ids).order_by('name')
            results = [{'id': c.id, 'text': c.name} for c in cities]  # Only city name
        return JsonResponse({'results': results})


# ─────────────────────────────────────────────────────
# Course Autocomplete (for dynamic provider → courses chaining)
# ─────────────────────────────────────────────────────
class CourseAutocomplete(View):
    def get(self, request):
        provider_id = request.GET.get('provider')
        results = []
        if provider_id:
            courses = Course.objects.filter(provider_id=provider_id, active=True).order_by('title')
            results = [{'id': c.id, 'text': f"{c.title} ({c.provider.name})"} for c in courses]
        return JsonResponse({'results': results})


# ─────────────────────────────────────────────────────
# Industry Course List (optional, for industry-based courses)
# ─────────────────────────────────────────────────────
class IndustryCourseListView(View):
    def get(self, request, industry_id):
        industry_courses = IndustryCourse.objects.filter(industry_id=industry_id)
        data = [
            {
                'id': course.id,
                'title': course.title,
                'description': course.description[:200] + '...' if course.description else '',
                'certificate_badge_url': course.certificate_badge_url,
                'feature_image_url': course.feature_image_url,
                'lms_id': course.lms_id,
            }
            for course in industry_courses
        ]
        return JsonResponse({'success': True, 'data': data})


# ─────────────────────────────────────────────────────
# Learnership Enrollment ViewSet
# ─────────────────────────────────────────────────────
class LearnershipEnrollmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing learnership enrollments.
    Students can enroll and view their enrollments.
    TEMPORARY: AllowAny for enrollment creation to allow testing without full auth.
    TODO: Change to IsAuthenticated once JWT auth is implemented.
    """
    permission_classes = [permissions.AllowAny]  # TEMPORARY - was IsAuthenticated
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'programme', 'selected_country', 'selected_city', 'enrollment_type']
    search_fields = ['programme__title', 'user__email', 'user__first_name', 'user__last_name',
                     'company_name', 'company_contact_person', 'company_email']
    ordering_fields = ['enrollment_date', 'confirmed_date', 'status']
    ordering = ['-enrollment_date']

    def get_queryset(self):
        """Students see only their own enrollments, admins see all"""
        user = self.request.user
        if user.is_staff:
            return LearnershipEnrollment.objects.all()
        return LearnershipEnrollment.objects.filter(user=user)

    def get_serializer_class(self):
        """Use simplified serializer for list view"""
        if self.action == 'list':
            return LearnershipEnrollmentListSerializer
        return LearnershipEnrollmentSerializer

    def perform_create(self, serializer):
        """Automatically set current user as enrollment owner"""
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def my_enrollments(self, request):
        """Get current user's enrollments"""
        enrollments = self.get_queryset().filter(user=request.user)
        serializer = self.get_serializer(enrollments, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def prerequisites_status(self, request, pk=None):
        """Get detailed prerequisite status for an enrollment"""
        enrollment = self.get_object()
        serializer = self.get_serializer(enrollment)
        return Response({
            'enrollment_id': enrollment.id,
            'programme_title': enrollment.programme.title,
            'status': enrollment.status,
            'prerequisites': serializer.data.get('prerequisites_status', [])
        })

    @action(detail=True, methods=['post'])
    def withdraw(self, request, pk=None):
        """Allow student to withdraw from enrollment"""
        enrollment = self.get_object()
        # Only allow withdrawal if enrollment is provisional or under review
        if enrollment.status in ['confirmed', 'withdrawn', 'cancelled']:
            return Response(
                {'error': f'Cannot withdraw enrollment with status: {enrollment.get_status_display()}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        enrollment.status = 'withdrawn'
        enrollment._changed_by = request.user
        enrollment._change_reason = 'Withdrawn by student'
        enrollment.save()
        return Response({
            'message': 'Enrollment withdrawn successfully',
            'enrollment_id': enrollment.id,
            'status': enrollment.status
        })


# ─────────────────────────────────────────────────────
# Prerequisite Evidence ViewSet
# ─────────────────────────────────────────────────────
class PrerequisiteEvidenceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing prerequisite evidence uploads.
    Students upload evidence, admins review and approve/reject.
    """
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]  # For file uploads
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'enrollment', 'enrollment__programme']
    search_fields = ['prerequisite_name', 'enrollment__user__email']
    ordering_fields = ['submitted_at', 'reviewed_at', 'status']
    ordering = ['-submitted_at']

    def get_queryset(self):
        """Students see only their own evidence, admins see all"""
        user = self.request.user
        if user.is_staff:
            return PrerequisiteEvidence.objects.all()
        return PrerequisiteEvidence.objects.filter(enrollment__user=user)

    def get_serializer_class(self):
        """Use simplified serializer for list view"""
        if self.action == 'list':
            return PrerequisiteEvidenceListSerializer
        return PrerequisiteEvidenceSerializer

    @action(detail=False, methods=['get'])
    def my_evidence(self, request):
        """Get current user's uploaded evidence"""
        evidence = self.get_queryset().filter(enrollment__user=request.user)
        serializer = self.get_serializer(evidence, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def pending_review(self, request):
        """Get evidence pending review (admin only)"""
        if not request.user.is_staff:
            return Response(
                {'error': 'Admin access required'},
                status=status.HTTP_403_FORBIDDEN
            )
        evidence = PrerequisiteEvidence.objects.filter(status='pending')
        serializer = self.get_serializer(evidence, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve evidence (admin only)"""
        if not request.user.is_staff:
            return Response(
                {'error': 'Admin access required'},
                status=status.HTTP_403_FORBIDDEN
            )
        evidence = self.get_object()
        reviewer_notes = request.data.get('reviewer_notes', 'Approved by admin')
        evidence.approve(reviewer=request.user, notes=reviewer_notes)
        return Response({
            'message': 'Evidence approved successfully',
            'evidence_id': evidence.id,
            'status': evidence.status,
            'enrollment_status': evidence.enrollment.status
        })

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject evidence (admin only)"""
        if not request.user.is_staff:
            return Response(
                {'error': 'Admin access required'},
                status=status.HTTP_403_FORBIDDEN
            )
        evidence = self.get_object()
        reviewer_notes = request.data.get('reviewer_notes', '')
        if not reviewer_notes:
            return Response(
                {'error': 'Reviewer notes are required for rejection'},
                status=status.HTTP_400_BAD_REQUEST
            )
        evidence.reject(reviewer=request.user, notes=reviewer_notes)
        return Response({
            'message': 'Evidence rejected',
            'evidence_id': evidence.id,
            'status': evidence.status,
            'reviewer_notes': reviewer_notes
        })

    @action(detail=True, methods=['post'])
    def resubmit(self, request, pk=None):
        """Resubmit evidence after rejection"""
        evidence = self.get_object()
        # Only allow resubmission if rejected
        if evidence.status != 'rejected':
            return Response(
                {'error': 'Can only resubmit rejected evidence'},
                status=status.HTTP_400_BAD_REQUEST
            )
        # Update evidence file and description
        new_file = request.FILES.get('evidence_file')
        new_description = request.data.get('evidence_description', '')
        if new_file:
            evidence.evidence_file = new_file
        if new_description:
            evidence.evidence_description = new_description
        # Reset status to pending
        evidence.status = 'pending'
        evidence.reviewed_by = None
        evidence.reviewed_at = None
        evidence.reviewer_notes = ''
        evidence.save()
        # Update enrollment status back to under_review
        evidence.enrollment.status = 'under_review'
        evidence.enrollment.save()
        return Response({
            'message': 'Evidence resubmitted successfully',
            'evidence_id': evidence.id,
            'status': evidence.status
        })


# ─────────────────────────────────────────────────────
# Location Data ViewSets (Public)
# ─────────────────────────────────────────────────────
class AfricanCountryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Public ViewSet for listing African Countries.
    Used for dropdowns in enrollment forms.
    """
    queryset = AfricanCountry.objects.all().order_by('name')
    serializer_class = AfricanCountrySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None  # Return all countries in one request


class AfricanCityViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Public ViewSet for listing African Cities.
    Used for cascading dropdowns (filter by country).
    """
    queryset = AfricanCity.objects.all().order_by('name')
    serializer_class = AfricanCitySerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['country']
    search_fields = ['name']
    pagination_class = None  # Return all cities for a country in one request