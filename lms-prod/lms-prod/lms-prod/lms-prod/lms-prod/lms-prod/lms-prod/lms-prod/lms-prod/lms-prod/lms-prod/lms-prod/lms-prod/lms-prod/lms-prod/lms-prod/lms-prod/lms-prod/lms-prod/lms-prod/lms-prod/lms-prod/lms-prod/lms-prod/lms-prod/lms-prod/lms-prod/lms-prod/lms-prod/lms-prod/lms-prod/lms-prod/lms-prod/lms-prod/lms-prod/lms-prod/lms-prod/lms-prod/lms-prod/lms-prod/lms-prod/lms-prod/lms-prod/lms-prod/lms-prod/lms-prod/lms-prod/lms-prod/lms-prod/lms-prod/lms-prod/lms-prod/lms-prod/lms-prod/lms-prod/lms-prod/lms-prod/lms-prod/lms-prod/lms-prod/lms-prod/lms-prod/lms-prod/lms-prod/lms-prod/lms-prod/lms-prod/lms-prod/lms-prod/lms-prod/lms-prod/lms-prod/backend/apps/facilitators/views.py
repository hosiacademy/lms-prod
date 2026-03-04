# apps/facilitators/views.py

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Count, Avg, Q
import logging

from .models import (
    FacilitatorProfile, CourseAssignment, FacilitatorRating, 
    OvertimeRequest, EarningsAccrual, FacilitatorAttendance, AssignmentDailySchedule
)
from .serializers import (
    FacilitatorProfileSerializer,
    CourseAssignmentSerializer,
    FacilitatorRatingSerializer,
    PerformanceMetricsSerializer,
    AssignmentSuggestionSerializer,
    PublicFacilitatorSerializer,
    OvertimeRequestSerializer,
    EarningsAccrualSerializer,
    FacilitatorAttendanceSerializer,
    AssignmentDailyScheduleSerializer
)
from .services import suggest_facilitator_for_course, update_facilitator_performance

logger = logging.getLogger(__name__)


class FacilitatorProfileViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing facilitator profiles.
    """
    queryset = FacilitatorProfile.objects.all().select_related('user')
    serializer_class = FacilitatorProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by department if provided
        department = self.request.query_params.get('department', None)
        if department:
            queryset = queryset.filter(department=department)
        
        # Filter by availability if provided
        is_available = self.request.query_params.get('is_available', None)
        if is_available is not None:
            queryset = queryset.filter(is_available=is_available.lower() == 'true')
        
        # Filter by performance band if provided
        performance_band = self.request.query_params.get('performance_band', None)
        if performance_band:
            queryset = queryset.filter(performance_band=performance_band)
        
        return queryset
    
    @action(detail=True, methods=['get'])
    def assignments(self, request, pk=None):
        """Get all assignments for a specific facilitator."""
        facilitator = self.get_object()
        assignments = facilitator.course_assignments.all().select_related('course')
        serializer = CourseAssignmentSerializer(assignments, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def ratings(self, request, pk=None):
        """Get all ratings for a specific facilitator."""
        facilitator = self.get_object()
        ratings = facilitator.ratings.all().select_related('student', 'course')
        serializer = FacilitatorRatingSerializer(ratings, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def update_performance(self, request, pk=None):
        """Update performance metrics for a facilitator."""
        facilitator = self.get_object()
        success = update_facilitator_performance(facilitator.id)
        
        if success:
            facilitator.refresh_from_db()
            serializer = self.get_serializer(facilitator)
            return Response(serializer.data)
        else:
            return Response(
                {'error': 'Failed to update performance metrics'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['get'])
    def top_performers(self, request):
        """Get top performing facilitators."""
        top_facilitators = self.get_queryset().filter(
            overall_rating__gt=0
        ).order_by('-overall_rating')[:10]
        
        serializer = self.get_serializer(top_facilitators, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get available facilitators."""
        available_facilitators = self.get_queryset().filter(
            is_available=True
        ).annotate(
            current_count=Count('course_assignments', filter=Q(course_assignments__status__in=['assigned', 'ongoing']))
        ).filter(
            current_count__lt=F('max_courses')
        ).order_by('-overall_rating')
        
        serializer = self.get_serializer(available_facilitators, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[permissions.AllowAny])
    def public_list(self, request):
        """Get public list of instructors."""
        queryset = self.get_queryset()
        # Add pagination support if needed, but for overlay maybe limit?
        # The frontend asks for limit=12&offset=0.
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = PublicFacilitatorSerializer(page, many=True, context={'request': request})
            return self.get_paginated_response(serializer.data)
        serializer = PublicFacilitatorSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def apply(self, request):
        """
        Public endpoint for prospective instructors to apply.
        Creates/updates User and FacilitatorProfile as pending instructions.
        """
        email = request.data.get('email', '').strip().lower()
        name = request.data.get('name', '').strip()
        headline = request.data.get('headline', '').strip()
        specialization = request.data.get('specialization', '').strip()
        qualifications = request.data.get('qualifications', '').strip()
        experience = request.data.get('experience', 0)
        experience = request.data.get('experience', 0)
        phone = request.data.get('phone', '').strip()
        cv_file = request.FILES.get('cv')
        certificates_file = request.FILES.get('certificates')
        
        if not email or not name:
            return Response(
                {'error': 'Email and full name are required for application.'}, 
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current instructor profile and stats."""
        try:
            profile = FacilitatorProfile.objects.get(user=request.user)
            serializer = self.get_serializer(profile)
            return Response(serializer.data)
        except FacilitatorProfile.DoesNotExist:
            return Response({'error': 'Not an instructor profile.'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def set_rate(self, request, pk=None):
        """HR Admin: Set hourly rate."""
        if request.user.role_id != 1:
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
        
        profile = self.get_object()
        rate = request.data.get('hourly_rate')
        if rate is not None:
            user = profile.user
            user.hourly_rate = rate
            user.save()
            return Response({'message': f'Rate updated to ${rate}'})
        return Response({'error': 'Rate is required'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def toggle_suspension(self, request, pk=None):
        """HR Admin: Suspend/Unsuspend."""
        if request.user.role_id != 1:
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
        
        profile = self.get_object()
        profile.is_suspended = not profile.is_suspended
        profile.save()
        return Response({'is_suspended': profile.is_suspended})

    @action(detail=True, methods=['post'])
    def clock_in(self, request, pk=None):
        """Clock-in for an assignment."""
        profile = self.get_object()
        assignment_id = request.data.get('assignment_id')
        if not assignment_id:
            return Response({'error': 'Assignment ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if already clocked in
        active = FacilitatorAttendance.objects.filter(facilitator=profile, status='active').first()
        if active:
            return Response({'error': 'Already clocked in elsewhere.', 'active': FacilitatorAttendanceSerializer(active).data}, status=status.HTTP_400_BAD_REQUEST)
            
        assignment = get_object_or_404(CourseAssignment, id=assignment_id, facilitator=profile)
        
        attendance = FacilitatorAttendance.objects.create(
            facilitator=profile,
            assignment=assignment,
            type=request.data.get('type', 'onsite'),
            latitude=request.data.get('latitude'),
            longitude=request.data.get('longitude')
        )
        
        return Response(FacilitatorAttendanceSerializer(attendance).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def clock_out(self, request, pk=None):
        """Clock-out and process accruals."""
        profile = self.get_object()
        attendance = FacilitatorAttendance.objects.filter(facilitator=profile, status='active').first()
        if not attendance:
            return Response({'error': 'No active clock-in found'}, status=status.HTTP_400_BAD_REQUEST)
            
        justification = request.data.get('justification')
        attendance.process_clock_out(justification=justification)
        
        return Response(FacilitatorAttendanceSerializer(attendance).data)
            
        from apps.users.models import User
        
        # 1. Handle User record
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'name': name,
                'username': email.split('@')[0],
                'role_id': 2,  # Instructor role
                'phone': phone,
                'headline': headline,
                'is_active': False  # Pending review/verification
            }
        )
        
        if not created:
            # Update existing user if needed, but don't activate
            user.name = name
            user.phone = phone
            if headline:
                user.headline = headline
            user.save()
        
        # 2. Handle Facilitator Profile
        profile, p_created = FacilitatorProfile.objects.get_or_create(
            user=user,
            defaults={
                'specialization': specialization,
                'qualifications': qualifications,
                'years_experience': int(experience) if str(experience).isdigit() else 0,
                'is_active': False,  # Pending administrator review
                'work_email': email,
                'work_phone': phone
            }
        )
        
        if not p_created:
            profile.specialization = specialization
            profile.qualifications = qualifications
            profile.years_experience = int(experience) if str(experience).isdigit() else profile.years_experience

        if cv_file:
            profile.cv = cv_file
        if certificates_file:
            profile.certificates = certificates_file
            
        profile.save()
            
        return Response({
            'message': 'Your application has been received successfully. Our administrator will review your details.',
            'application_status': 'pending',
            'facilitator_id': profile.facilitator_id
        }, status=status.HTTP_201_CREATED)


    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current instructor profile and stats."""
        try:
            profile = FacilitatorProfile.objects.get(user=request.user)
            serializer = self.get_serializer(profile)
            return Response(serializer.data)
        except FacilitatorProfile.DoesNotExist:
            return Response({'error': 'Not an instructor profile.'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def set_rate(self, request, pk=None):
        """HR Admin: Set hourly rate."""
        if request.user.role_id != 1:
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
        
        profile = self.get_object()
        rate = request.data.get('hourly_rate')
        if rate is not None:
            user = profile.user
            user.hourly_rate = rate
            user.save()
            return Response({'message': f'Rate updated to ${rate}'})
        return Response({'error': 'Rate is required'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def toggle_suspension(self, request, pk=None):
        """HR Admin: Suspend/Unsuspend."""
        if request.user.role_id != 1:
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
        
        profile = self.get_object()
        profile.is_suspended = not profile.is_suspended
        profile.save()
        return Response({'is_suspended': profile.is_suspended})


class CourseAssignmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing course assignments.
    """
    queryset = CourseAssignment.objects.all().select_related('facilitator', 'course', 'assigned_by')
    serializer_class = CourseAssignmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        """Set the assigned_by user when creating an assignment."""
        serializer.save(assigned_by=self.request.user)
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get all active assignments."""
        active_assignments = self.get_queryset().filter(
            status__in=['assigned', 'ongoing']
        )
        serializer = self.get_serializer(active_assignments, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def completed(self, request):
        """Get completed assignments within the last 30 days."""
        from django.utils import timezone
        from datetime import timedelta
        
        thirty_days_ago = timezone.now().date() - timedelta(days=30)
        completed_assignments = self.get_queryset().filter(
            status='completed',
            actual_end_date__gte=thirty_days_ago
        )
        serializer = self.get_serializer(completed_assignments, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark an assignment as completed."""
        assignment = self.get_object()
        
        if assignment.status == 'completed':
            return Response(
                {'error': 'Assignment is already completed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        assignment.status = 'completed'
        assignment.actual_end_date = timezone.now().date()
        assignment.save()
        
        # Update facilitator performance
        update_facilitator_performance(assignment.facilitator.id)
        
        serializer = self.get_serializer(assignment)
        return Response(serializer.data)


class FacilitatorRatingViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing facilitator ratings.
    """
    queryset = FacilitatorRating.objects.all().select_related('facilitator', 'course', 'student')
    serializer_class = FacilitatorRatingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        """Set the student when creating a rating."""
        serializer.save(student=self.request.user)


class AnalyticsViewSet(viewsets.ViewSet):
    """
    ViewSet for facilitator analytics.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get summary analytics."""
        from django.db.models import Count, Avg
        
        # Basic counts
        total_facilitators = FacilitatorProfile.objects.filter(is_active=True).count()
        available_facilitators = FacilitatorProfile.objects.filter(
            is_active=True, is_available=True
        ).count()
        
        # Performance distribution
        performance_distribution = {}
        for band, display in FacilitatorProfile.PERFORMANCE_RATINGS:
            count = FacilitatorProfile.objects.filter(
                is_active=True,
                performance_band=band
            ).count()
            percentage = (count / total_facilitators * 100) if total_facilitators > 0 else 0
            performance_distribution[band] = {
                'display': display,
                'count': count,
                'percentage': round(percentage, 1)
            }
        
        # Assignments statistics
        active_assignments = CourseAssignment.objects.filter(
            status__in=['assigned', 'ongoing']
        ).count()
        
        from django.utils import timezone
        from datetime import timedelta
        thirty_days_ago = timezone.now().date() - timedelta(days=30)
        completed_assignments = CourseAssignment.objects.filter(
            status='completed',
            actual_end_date__gte=thirty_days_ago
        ).count()
        
        # Average ratings
        avg_rating = FacilitatorRating.objects.aggregate(avg=Avg('rating'))['avg'] or 0
        
        return Response({
            'total_facilitators': total_facilitators,
            'available_facilitators': available_facilitators,
            'active_assignments': active_assignments,
            'completed_assignments_last_30_days': completed_assignments,
            'average_rating': round(avg_rating, 1),
            'performance_distribution': performance_distribution
        })
    
    @action(detail=False, methods=['post'])
    def suggest_assignments(self, request):
        """Get assignment suggestions for courses."""
        from apps.courses.models import Course
        
        course_id = request.data.get('course_id')
        if not course_id:
            return Response(
                {'error': 'course_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            course = Course.objects.get(id=course_id)
        except Course.DoesNotExist:
            return Response(
                {'error': 'Course not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        suggestions = suggest_facilitator_for_course(course, limit=5)
        
        # Prepare response data
        suggestion_data = []
        for facilitator in suggestions:
            score = calculate_facilitator_suitability(facilitator, course)
            suggestion_data.append({
                'facilitator': FacilitatorProfileSerializer(facilitator).data,
                'suitability_score': round(score, 1),
                'current_assignments': facilitator.current_course_count,
                'utilization_rate': round(facilitator.utilization_rate, 1)
            })
        
        return Response({
            'course': course.title,
            'suggestions': suggestion_data
        })
    
    @action(detail=False, methods=['get'], url_path='executive-insights')
    def executive_insights(self, request):
        """
        Executive level insights for instructor costs vs revenue and performance.
        Includes 12-month billing trends vs projected revenue.
        """
        # Note: In a real system, checking strictly for 'executive_admin' role or superuser
        # For this implementation we'll allow it if authenticated for demo purposes, 
        # but ideally: if not request.user.role == 'executive_admin': raise Forbidden()
        
        from django.db.models.functions import TruncMonth
        from django.db.models import Sum, Count, Avg, F, Q
        from django.utils import timezone
        from datetime import timedelta
        from apps.payments.models import PaymentTransaction, PaymentStatus
        
        now = timezone.now()
        one_year_ago = now - timedelta(days=365)
        
        # 1. Billing Trend (Instructor Costs) - Grouped by Month
        billing_query = EarningsAccrual.objects.filter(
            accrued_at__gte=one_year_ago
        ).annotate(
            month=TruncMonth('accrued_at')
        ).values('month').annotate(
            total_cost=Sum('total_amount'),
            hours=Sum('hours')
        ).order_by('month')
        
        # 2. Revenue Trend (Course Earnings from Students)
        # Filter for training related payments
        revenue_query = PaymentTransaction.objects.filter(
            status=PaymentStatus.SUCCESSFUL,
            created_at__gte=one_year_ago,
            enrollment_type__in=['masterclass', 'learnership', 'industry']
        ).annotate(
            month=TruncMonth('created_at')
        ).values('month').annotate(
            total_revenue=Sum('amount')
        ).order_by('month')
        
        # 3. Align Billing and Revenue Trends
        trend_data = {}
        for b in billing_query:
            m_str = b['month'].strftime('%Y-%m')
            trend_data[m_str] = {
                'month': m_str,
                'instructor_cost': float(b['total_cost'] or 0),
                'billable_hours': float(b['hours'] or 0),
                'revenue': 0.0
            }
        
        for r in revenue_query:
            m_str = r['month'].strftime('%Y-%m')
            if m_str not in trend_data:
                trend_data[m_str] = {
                    'month': m_str,
                    'instructor_cost': 0.0,
                    'billable_hours': 0.0,
                    'revenue': 0.0
                }
            trend_data[m_str]['revenue'] = float(r['total_revenue'] or 0)
            
        final_trends = sorted(trend_data.values(), key=lambda x: x['month'])
        
        # 4. Instructor Performance & Attendance Alerts
        # We flag facilitators with high OT frequency or low comparative attendance
        performance_alerts = FacilitatorAttendance.objects.filter(
            clock_in__gte=now - timedelta(days=90) # Recent 90 days
        ).values(
            'facilitator__id',
            'facilitator__user__first_name',
            'facilitator__user__last_name'
        ).annotate(
            avg_duration=Avg('actual_duration'),
            total_logs=Count('id'),
            ot_count=Count('id', filter=Q(overtime_hours__gt=0)),
            total_overtime=Sum('overtime_hours')
        ).annotate(
            ot_percentage=(F('ot_count') * 100.0 / F('total_logs'))
        ).filter(
            Q(ot_percentage__gt=30) | Q(avg_duration__lt=3) # Flag if >30% logs have OT or avg session < 3h
        ).order_by('-ot_percentage')

        # 5. Efficiency Stats
        total_payroll = EarningsAccrual.objects.filter(accrued_at__gte=one_year_ago).aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        total_rev = PaymentTransaction.objects.filter(
            status=PaymentStatus.SUCCESSFUL, 
            created_at__gte=one_year_ago,
            enrollment_type__in=['masterclass', 'learnership', 'industry']
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        return Response({
            'trends': final_trends,
            'attendance_alerts': list(performance_alerts),
            'metrics': {
                'annual_instructor_cost': float(total_payroll),
                'annual_revenue': float(total_rev),
                'cost_revenue_ratio': round(float(total_payroll / total_rev * 100), 2) if total_rev > 0 else 0,
                'active_facilitators_count': FacilitatorProfile.objects.filter(is_active=True).count()
            }
        })


def calculate_facilitator_suitability(facilitator, course):
    """
    Helper function to calculate suitability score.
    """
    # This is a simplified version - same logic as in services.py
    score = 0.0
    
    # 1. Performance score (40% weight)
    performance_score = facilitator.overall_rating * 0.4
    
    # 2. Availability score (30% weight)
    utilization = facilitator.utilization_rate
    availability_score = max(0, 100 - utilization) * 0.3
    
    # 3. Experience score (20% weight)
    experience_score = min(facilitator.years_experience * 2, 100) * 0.2
    
    # 4. Specialization match score (10% weight)
    specialization_score = 0.0
    if facilitator.specialization and course.title:
        specialization_keywords = [kw.lower() for kw in facilitator.specialization.split(',')]
        course_keywords = course.title.lower().split()
        matches = sum(1 for kw in specialization_keywords if any(kw in word for word in course_keywords))
        specialization_score = min(matches * 20, 100) * 0.1
    
    score = performance_score + availability_score + experience_score + specialization_score
    
    return min(score, 100)


class OvertimeRequestViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing overtime requests.
    Instructors can request, HR Admins can approve.
    """
    queryset = OvertimeRequest.objects.all().select_related('facilitator', 'assignment')
    serializer_class = OvertimeRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        # If instructor, only show own
        if self.request.user.role_id == 2:
            return qs.filter(facilitator__user=self.request.user)
        # If admin, show all (optionally filter by state)
        return qs

    def perform_create(self, serializer):
        # Automatically link to instructor profile
        try:
            facilitator = FacilitatorProfile.objects.get(user=self.request.user)
            serializer.save(facilitator=facilitator)
        except FacilitatorProfile.DoesNotExist:
            raise serializers.ValidationError("You must have a facilitator profile to request overtime.")

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """HR Admin action to approve request."""
        if request.user.role_id != 1:
            return Response({'error': 'Only HR Admins can approve overtime.'}, status=status.HTTP_403_FORBIDDEN)
        
        overtime = self.get_object()
        notes = request.data.get('admin_notes', '')
        if overtime.approve(request.user, notes):
            return Response({'status': 'approved', 'message': 'Overtime approved and earnings accrued.'})
        return Response({'error': 'Request already processed or invalid.'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """HR Admin action to reject request."""
        if request.user.role_id != 1:
            return Response({'error': 'Only HR Admins can reject overtime.'}, status=status.HTTP_403_FORBIDDEN)
        
        overtime = self.get_object()
        overtime.status = 'rejected'
        overtime.admin_notes = request.data.get('admin_notes', '')
        overtime.save()
        return Response({'status': 'rejected'})


class EarningsAccrualViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing earnings history.
    """
    queryset = EarningsAccrual.objects.all().select_related('facilitator', 'assignment')
    serializer_class = EarningsAccrualSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role_id == 2:
            return qs.filter(facilitator__user=self.request.user)
        return qs

class FacilitatorAttendanceViewSet(viewsets.ModelViewSet):
    """ViewSet for managing facilitator attendance logs."""
    queryset = FacilitatorAttendance.objects.all().select_related('facilitator', 'assignment')
    serializer_class = FacilitatorAttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role_id == 2:
            return qs.filter(facilitator__user=self.request.user)
        return qs

class AssignmentDailyScheduleViewSet(viewsets.ModelViewSet):
    """ViewSet for managing daily schedules for assignments."""
    queryset = AssignmentDailySchedule.objects.all().select_related('assignment')
    serializer_class = AssignmentDailyScheduleSerializer
    permission_classes = [permissions.IsAuthenticated]