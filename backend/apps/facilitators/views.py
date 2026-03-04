# apps/facilitators/views.py

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Count, Avg, Q
import logging

from .models import FacilitatorProfile, CourseAssignment, FacilitatorRating
from .serializers import (
    FacilitatorProfileSerializer,
    CourseAssignmentSerializer,
    FacilitatorRatingSerializer,
    PerformanceMetricsSerializer,
    AssignmentSuggestionSerializer
)
from .services import suggest_facilitator_for_course, update_facilitator_performance

logger = logging.getLogger(__name__)


class FacilitatorProfileViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing facilitator profiles.
    """
    queryset = FacilitatorProfile.objects.filter(is_active=True).select_related('user')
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