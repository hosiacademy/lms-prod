"""
BigBlueButton API Views
REST API endpoints for instructors and learners to manage live sessions
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.utils import timezone
from django.shortcuts import get_object_or_404
from datetime import datetime

from .models import LiveSession, SessionRecording, SessionAttendance, BBBServer
from .services import BBBService, InstructorSessionManager
from .serializers import (
    LiveSessionSerializer,
    LiveSessionCreateSerializer,
    SessionRecordingSerializer,
    SessionAttendanceSerializer
)


class LiveSessionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing live sessions
    Instructors can create, update, start, and end sessions
    """
    permission_classes = [IsAuthenticated]
    serializer_class = LiveSessionSerializer

    def get_queryset(self):
        """Filter sessions based on user role"""
        user = self.request.user

        # Instructors see their own sessions
        if user.role_id == 2:  # Instructor role
            return LiveSession.objects.filter(instructor=user)

        # Admins see all sessions
        if user.role_id == 1:  # Admin role
            return LiveSession.objects.all()

        # Learners see sessions for their enrolled courses
        # TODO: Filter by course enrollment
        return LiveSession.objects.filter(status='scheduled')

    def get_serializer_class(self):
        """Use create serializer for POST requests"""
        if self.action == 'create':
            return LiveSessionCreateSerializer
        return LiveSessionSerializer

    def perform_create(self, serializer):
        """Create session with current user as instructor"""
        serializer.save(instructor=self.request.user)

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """
        Start a live session
        Instructor-only action
        """
        session = self.get_object()

        # Verify user is instructor
        if session.instructor != request.user and request.user.role_id != 1:
            return Response(
                {'error': 'Only the session instructor can start this session'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Check if session is scheduled
        if session.status != 'scheduled':
            return Response(
                {'error': f'Cannot start session with status: {session.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Start session and get moderator join URL
            join_url = InstructorSessionManager.start_session(session)

            return Response({
                'message': 'Session started successfully',
                'session_id': session.session_id,
                'meeting_id': session.meeting_id,
                'join_url': join_url,
                'status': 'live'
            })
        except Exception as e:
            return Response(
                {'error': f'Failed to start session: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['post'])
    def end(self, request, pk=None):
        """
        End a live session
        Instructor-only action
        """
        session = self.get_object()

        # Verify user is instructor or admin
        if session.instructor != request.user and request.user.role_id != 1:
            return Response(
                {'error': 'Only the session instructor can end this session'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Check if session is live
        if session.status != 'live':
            return Response(
                {'error': f'Cannot end session with status: {session.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # End session
            InstructorSessionManager.end_session(session)

            return Response({
                'message': 'Session ended successfully',
                'session_id': session.session_id,
                'status': 'ended',
                'has_recording': session.has_recording
            })
        except Exception as e:
            return Response(
                {'error': f'Failed to end session: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['get'])
    def join(self, request, pk=None):
        """
        Get join URL for a session
        Returns moderator URL for instructors, attendee URL for learners
        """
        session = self.get_object()

        # Check if session is live
        if session.status != 'live':
            return Response(
                {'error': 'Session is not currently live'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Determine if user should join as moderator
            is_moderator = (
                session.instructor == request.user or
                request.user.role_id == 1  # Admin
            )

            # Get join URL
            join_url = InstructorSessionManager.get_session_join_url(
                session,
                request.user,
                is_moderator
            )

            return Response({
                'join_url': join_url,
                'session_id': session.session_id,
                'role': 'moderator' if is_moderator else 'attendee'
            })
        except Exception as e:
            return Response(
                {'error': f'Failed to generate join URL: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['get'])
    def attendees(self, request, pk=None):
        """
        Get list of session attendees
        Instructor-only action
        """
        session = self.get_object()

        # Verify user is instructor or admin
        if session.instructor != request.user and request.user.role_id != 1:
            return Response(
                {'error': 'Only the session instructor can view attendees'},
                status=status.HTTP_403_FORBIDDEN
            )

        attendances = session.attendances.select_related('user').all()
        serializer = SessionAttendanceSerializer(attendances, many=True)

        return Response({
            'session_id': session.session_id,
            'total_attendees': attendances.count(),
            'attendees': serializer.data
        })

    @action(detail=True, methods=['get'])
    def recordings(self, request, pk=None):
        """Get all recordings for a session"""
        session = self.get_object()
        recordings = session.recordings.all()
        serializer = SessionRecordingSerializer(recordings, many=True)

        return Response({
            'session_id': session.session_id,
            'total_recordings': recordings.count(),
            'recordings': serializer.data
        })

    @action(detail=False, methods=['get'])
    def my_sessions(self, request):
        """
        Get all sessions for the current instructor
        Organized by status
        """
        if request.user.role_id != 2:  # Must be instructor
            return Response(
                {'error': 'This endpoint is for instructors only'},
                status=status.HTTP_403_FORBIDDEN
            )

        sessions = LiveSession.objects.filter(instructor=request.user)

        return Response({
            'upcoming': LiveSessionSerializer(
                sessions.filter(status='scheduled', scheduled_start__gte=timezone.now()),
                many=True
            ).data,
            'live': LiveSessionSerializer(
                sessions.filter(status='live'),
                many=True
            ).data,
            'past': LiveSessionSerializer(
                sessions.filter(status='ended').order_by('-scheduled_start')[:10],
                many=True
            ).data,
        })

    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def upcoming(self, request):
        """Get all upcoming sessions for learners"""
        upcoming_sessions = LiveSession.objects.filter(
            status='scheduled',
            scheduled_start__gte=timezone.now()
        ).order_by('scheduled_start')

        serializer = LiveSessionSerializer(upcoming_sessions, many=True)
        return Response(serializer.data)


class SessionRecordingViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for session recordings
    Instructors can manage their recordings
    """
    permission_classes = [IsAuthenticated]
    serializer_class = SessionRecordingSerializer

    def get_queryset(self):
        """Filter recordings based on user role"""
        user = self.request.user

        # Instructors see recordings from their sessions
        if user.role_id == 2:
            return SessionRecording.objects.filter(
                session__instructor=user,
                published=True
            )

        # Admins see all recordings
        if user.role_id == 1:
            return SessionRecording.objects.all()

        # Learners see published recordings only
        return SessionRecording.objects.filter(published=True)

    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        """
        Publish a recording
        Instructor-only action
        """
        recording = self.get_object()

        # Verify user is instructor or admin
        if recording.session.instructor != request.user and request.user.role_id != 1:
            return Response(
                {'error': 'Only the session instructor can publish recordings'},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            service = BBBService(recording.session.bbb_server)
            service.publish_recording(recording.record_id, publish=True)

            recording.published = True
            recording.save()

            return Response({
                'message': 'Recording published successfully',
                'record_id': recording.record_id
            })
        except Exception as e:
            return Response(
                {'error': f'Failed to publish recording: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['post'])
    def unpublish(self, request, pk=None):
        """
        Unpublish a recording
        Instructor-only action
        """
        recording = self.get_object()

        # Verify user is instructor or admin
        if recording.session.instructor != request.user and request.user.role_id != 1:
            return Response(
                {'error': 'Only the session instructor can unpublish recordings'},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            service = BBBService(recording.session.bbb_server)
            service.publish_recording(recording.record_id, publish=False)

            recording.published = False
            recording.save()

            return Response({
                'message': 'Recording unpublished successfully',
                'record_id': recording.record_id
            })
        except Exception as e:
            return Response(
                {'error': f'Failed to unpublish recording: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
