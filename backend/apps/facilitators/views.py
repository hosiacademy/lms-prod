# apps/facilitators/views.py

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Count, Avg, Q
from django.utils import timezone
from django.contrib.auth import get_user_model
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
User = get_user_model()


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
        from django.db.models import F
        available_facilitators = self.get_queryset().filter(
            is_available=True
        ).annotate(
            current_count=Count('course_assignments', filter=Q(course_assignments__status__in=['assigned', 'ongoing']))
        ).order_by('-overall_rating')

        serializer = self.get_serializer(available_facilitators, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get the current user's facilitator profile."""
        try:
            profile = FacilitatorProfile.objects.get(user=request.user)
            serializer = self.get_serializer(profile)
            return Response(serializer.data)
        except FacilitatorProfile.DoesNotExist:
            return Response({'detail': 'Facilitator profile not found.'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """
        Instructor dashboard data: courses, students, messages, sessions.
        GET /api/v1/facilitators/profiles/dashboard/
        """
        from apps.payments.models import Enrollment
        from apps.learnerships.models import LearnershipEnrollment, LearnershipProgramme
        from apps.communication.models import Message as CommMessage, ChatRoom, ChatParticipant
        from apps.bbb_integration.models import LiveSession
        from django.contrib.contenttypes.models import ContentType

        try:
            profile = FacilitatorProfile.objects.get(user=request.user)
        except FacilitatorProfile.DoesNotExist:
            return Response({'detail': 'Not an instructor.'}, status=status.HTTP_403_FORBIDDEN)

        # My courses (assignments)
        assignments = CourseAssignment.objects.filter(
            facilitator=profile, status__in=['assigned', 'ongoing']
        ).select_related('course')

        courses_data = []
        enrolled_student_ids = set()
        
        for assign in assignments:
            course = assign.course
            enrolled_count = 0
            
            # Get students enrolled in this course via Enrollment model
            try:
                # Try to find via ContentType
                ctype = ContentType.objects.get_for_model(course.__class__)
                enrollments = Enrollment.objects.filter(
                    content_type=ctype,
                    object_id=course.id,
                    status='enrolled'
                ).select_related('user')
                enrolled_count = enrollments.count()
                
                # Collect student IDs for chat rooms
                for enrollment in enrollments:
                    enrolled_student_ids.add(enrollment.user_id)
                    
            except Exception as e:
                logger.warning(f"Failed to get enrollments for course {course.id}: {e}")
            
            courses_data.append({
                'id': course.id,
                'title': course.title,
                'status': assign.status,
                'start_date': str(assign.start_date) if assign.start_date else None,
                'enrolled_count': enrolled_count,
            })

        # Get REAL students - enrolled in instructor's courses
        students_data = []
        unread_total = 0
        
        # Get all students enrolled in instructor's courses
        students = User.objects.filter(
            id__in=enrolled_student_ids
        ).prefetch_related('chat_participants__chat_rooms')
        
        # Ensure chat rooms exist for all students
        from apps.communication.services import ChatRoomService
        for student in students:
            # Ensure chat room exists
            ChatRoomService.get_or_create_instructor_student_chat(
                instructor=request.user,
                student=student
            )
        
        # Now get the chat rooms with updated data
        for student in students:
            # Find chat room between instructor and student
            student_chat_room = ChatRoom.objects.filter(
                participants__user=student,
                chat_type='one_on_one'
            ).filter(
                participants__user=request.user
            ).first()
            
            # Get unread messages
            unread_count = 0
            last_msg = None
            if student_chat_room:
                unread_count = CommMessage.objects.filter(
                    chat_room=student_chat_room,
                    receiver=request.user,
                    seen=False
                ).count()
                last_msg = student_chat_room.last_message
            
            unread_total += unread_count
            
            students_data.append({
                'id': student.id,
                'name': student.name or (student.first_name + ' ' + student.last_name).strip() or student.email,
                'email': student.email,
                'chat_room_id': student_chat_room.id if student_chat_room else None,
                'unread_count': unread_count,
                'last_message': last_msg.message[:80] if last_msg else None,
                'last_message_at': last_msg.created_at.isoformat() if last_msg else None,
                'last_message_from_me': last_msg.sender_id == request.user.id if last_msg else False,
                'is_enrolled_student': True,
            })

        # BBB Sessions - Include all sessions for instructor's courses
        sessions = LiveSession.objects.filter(
            instructor=request.user
        ).order_by('-scheduled_start')
        
        # Get session statistics
        sessions_data = []
        for s in sessions:
            # Get invitation stats
            invitation_count = s.invitations.count()
            joined_count = s.invitations.filter(status='joined').count()
            recording_count = s.recordings.filter(published=True).count()
            
            sessions_data.append({
                'id': s.id,
                'session_id': s.session_id,
                'meeting_id': s.meeting_id,
                'title': s.title,
                'description': s.description,
                'course_id': s.course_id,
                'course_type': s.course_type,
                'status': s.status,
                'scheduled_start': s.scheduled_start.isoformat() if s.scheduled_start else None,
                'scheduled_end': s.scheduled_end.isoformat() if s.scheduled_end else None,
                'actual_start': s.actual_start.isoformat() if s.actual_start else None,
                'actual_end': s.actual_end.isoformat() if s.actual_end else None,
                'duration_minutes': s.duration_minutes,
                'record': s.record,
                'has_recording': s.has_recording,
                'max_participants': s.max_participants,
                'invitation_count': invitation_count,
                'joined_count': joined_count,
                'recording_count': recording_count,
                'is_upcoming': s.is_upcoming,
                'is_live_now': s.is_live_now,
            })

        return Response({
            'profile': {
                'id': profile.id,
                'facilitator_id': profile.facilitator_id,
                'name': request.user.name or request.user.first_name,
                'email': request.user.email,
                'department': profile.department,
                'specialization': profile.specialization,
                'facilitator_type': profile.facilitator_type,
                'is_available': profile.is_available,
            },
            'stats': {
                'courses_count': len(courses_data),
                'students_count': len(students_data),
                'unread_messages': unread_total,
                'sessions_count': sessions.count(),
                'upcoming_sessions': sessions.filter(status='scheduled', scheduled_start__gte=timezone.now()).count(),
                'live_sessions': sessions.filter(status='live').count(),
                'total_recordings': sum(s.recordings.filter(published=True).count() for s in sessions),
            },
            'courses': courses_data,
            'students': students_data,
            'sessions': sessions_data,
        })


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