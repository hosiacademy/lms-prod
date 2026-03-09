"""
BigBlueButton API Service
Handles all BBB API interactions for creating, managing, and monitoring live sessions
"""

import hashlib
import urllib.parse
from datetime import datetime
from typing import Dict, Optional, List
import requests
from django.conf import settings
from django.utils import timezone
from .models import BBBServer, LiveSession, SessionRecording, SessionAttendance, SessionInvitation
from .email_service import BBBSessionEmailService


class BBBService:
    """Service class for interacting with BigBlueButton API"""

    def __init__(self, bbb_server: BBBServer = None):
        """
        Initialize BBB service with a specific server or auto-select one

        Args:
            bbb_server: Specific BBB server to use, or None to auto-select
        """
        if bbb_server:
            self.server = bbb_server
        else:
            # Auto-select server with lowest load
            self.server = self._select_server()

        if not self.server:
            raise ValueError("No active BBB server available")

        self.api_url = self.server.api_url.rstrip('/')
        self.secret = self.server.secret

    def _select_server(self) -> Optional[BBBServer]:
        """Select BBB server with lowest current load"""
        return BBBServer.objects.filter(
            is_active=True
        ).order_by('current_load').first()

    def _generate_checksum(self, call: str, params: str) -> str:
        """
        Generate BBB API checksum

        Args:
            call: API method name
            params: Query string parameters

        Returns:
            SHA256 checksum
        """
        query_string = call + params + self.secret
        return hashlib.sha256(query_string.encode()).hexdigest()

    def _build_url(self, call: str, params: Dict) -> str:
        """
        Build complete BBB API URL with checksum

        Args:
            call: API method name
            params: Dictionary of parameters

        Returns:
            Complete API URL with checksum
        """
        # Build query string
        query_string = urllib.parse.urlencode(params)

        # Generate checksum
        checksum = self._generate_checksum(call, query_string)

        # Build final URL
        return f"{self.api_url}/{call}?{query_string}&checksum={checksum}"

    def create_meeting(self, session: LiveSession) -> Dict:
        """
        Create a BBB meeting

        Args:
            session: LiveSession instance

        Returns:
            API response data
        """
        params = {
            'name': session.title,
            'meetingID': session.meeting_id,
            'attendeePW': session.attendee_password,
            'moderatorPW': session.moderator_password,
            'record': 'true' if session.record else 'false',
            'autoStartRecording': 'true' if session.auto_start_recording else 'false',
            'allowStartStopRecording': 'true' if session.allow_start_stop_recording else 'false',
            'maxParticipants': str(session.max_participants),
            'logoutURL': session.logout_url or '',
            'welcome': session.welcome_message or f'Welcome to {session.title}!',
        }

        # Add BBB configuration from settings
        if hasattr(settings, 'BBB_CONFIG'):
            bbb_config = settings.BBB_CONFIG
            params.update({
                'webcamsOnlyForModerator': 'true' if bbb_config.get('WEBCAMS_ONLY_FOR_MODERATOR') else 'false',
                'muteOnStart': 'true' if bbb_config.get('MUTE_ON_START') else 'false',
                'lockSettingsDisableCam': 'true' if bbb_config.get('LOCK_SETTINGS_DISABLE_CAM') else 'false',
                'lockSettingsDisableMic': 'true' if bbb_config.get('LOCK_SETTINGS_DISABLE_MIC') else 'false',
            })

        url = self._build_url('create', params)
        response = requests.get(url, timeout=30)

        return self._parse_xml_response(response.text)

    def get_join_url(self, session: LiveSession, user_name: str, is_moderator: bool = False) -> str:
        """
        Generate join URL for a participant

        Args:
            session: LiveSession instance
            user_name: Name of the user joining
            is_moderator: Whether user joins as moderator

        Returns:
            Join URL
        """
        params = {
            'fullName': user_name,
            'meetingID': session.meeting_id,
            'password': session.moderator_password if is_moderator else session.attendee_password,
            'redirect': 'true',
        }

        return self._build_url('join', params)

    def is_meeting_running(self, meeting_id: str) -> bool:
        """
        Check if a meeting is currently running

        Args:
            meeting_id: BBB meeting ID

        Returns:
            True if meeting is running
        """
        params = {'meetingID': meeting_id}
        url = self._build_url('isMeetingRunning', params)

        try:
            response = requests.get(url, timeout=10)
            data = self._parse_xml_response(response.text)
            return data.get('running', 'false') == 'true'
        except Exception:
            return False

    def end_meeting(self, session: LiveSession) -> Dict:
        """
        End a BBB meeting

        Args:
            session: LiveSession instance

        Returns:
            API response data
        """
        params = {
            'meetingID': session.meeting_id,
            'password': session.moderator_password,
        }

        url = self._build_url('end', params)
        response = requests.get(url, timeout=30)

        # Update session status
        session.status = 'ended'
        session.actual_end = timezone.now()
        session.save()

        return self._parse_xml_response(response.text)

    def get_meeting_info(self, meeting_id: str, moderator_password: str) -> Dict:
        """
        Get detailed meeting information

        Args:
            meeting_id: BBB meeting ID
            moderator_password: Moderator password

        Returns:
            Meeting information
        """
        params = {
            'meetingID': meeting_id,
            'password': moderator_password,
        }

        url = self._build_url('getMeetingInfo', params)
        response = requests.get(url, timeout=30)

        return self._parse_xml_response(response.text)

    def get_recordings(self, meeting_id: str = None) -> List[Dict]:
        """
        Get recordings for a meeting or all recordings

        Args:
            meeting_id: Optional meeting ID to filter recordings

        Returns:
            List of recording data
        """
        params = {}
        if meeting_id:
            params['meetingID'] = meeting_id

        url = self._build_url('getRecordings', params)
        response = requests.get(url, timeout=30)
        data = self._parse_xml_response(response.text)

        # Extract recordings from response
        recordings = data.get('recordings', {}).get('recording', [])
        if isinstance(recordings, dict):
            recordings = [recordings]

        return recordings

    def publish_recording(self, record_id: str, publish: bool = True) -> Dict:
        """
        Publish or unpublish a recording

        Args:
            record_id: Recording ID
            publish: True to publish, False to unpublish

        Returns:
            API response data
        """
        params = {
            'recordID': record_id,
            'publish': 'true' if publish else 'false',
        }

        url = self._build_url('publishRecordings', params)
        response = requests.get(url, timeout=30)

        return self._parse_xml_response(response.text)

    def delete_recording(self, record_id: str) -> Dict:
        """
        Delete a recording permanently

        Args:
            record_id: Recording ID

        Returns:
            API response data
        """
        params = {'recordID': record_id}
        url = self._build_url('deleteRecordings', params)
        response = requests.get(url, timeout=30)

        return self._parse_xml_response(response.text)

    def sync_recordings(self, session: LiveSession) -> int:
        """
        Sync recordings from BBB to database

        Args:
            session: LiveSession instance

        Returns:
            Number of recordings synced
        """
        recordings = self.get_recordings(session.meeting_id)
        synced_count = 0

        for recording_data in recordings:
            record_id = recording_data.get('recordID')
            if not record_id:
                continue

            # Check if recording already exists
            recording, created = SessionRecording.objects.get_or_create(
                record_id=record_id,
                defaults={
                    'session': session,
                    'name': recording_data.get('name', session.title),
                    'published': recording_data.get('published', 'false') == 'true',
                    'start_time': self._parse_timestamp(recording_data.get('startTime')),
                    'end_time': self._parse_timestamp(recording_data.get('endTime')),
                    'duration_minutes': int(recording_data.get('playback', {}).get('duration', 0)) // 60,
                    'playback_url': recording_data.get('playback', {}).get('format', {}).get('url', ''),
                    'playback_format': recording_data.get('playback', {}).get('format', {}).get('type', 'presentation'),
                }
            )

            if created:
                synced_count += 1
                session.has_recording = True
                session.save()

        return synced_count

    def _parse_xml_response(self, xml_text: str) -> Dict:
        """
        Parse XML response from BBB API

        Args:
            xml_text: XML response text

        Returns:
            Parsed data as dictionary
        """
        try:
            import xml.etree.ElementTree as ET
            root = ET.fromstring(xml_text)

            def element_to_dict(element):
                result = {}
                for child in element:
                    if len(child) == 0:
                        result[child.tag] = child.text
                    else:
                        result[child.tag] = element_to_dict(child)
                return result

            return element_to_dict(root)
        except Exception as e:
            return {'error': str(e), 'raw': xml_text}

    def _parse_timestamp(self, timestamp_str: str) -> datetime:
        """
        Parse BBB timestamp to datetime

        Args:
            timestamp_str: Timestamp string (milliseconds since epoch)

        Returns:
            datetime object
        """
        try:
            timestamp_ms = int(timestamp_str)
            return datetime.fromtimestamp(timestamp_ms / 1000, tz=timezone.utc)
        except (ValueError, TypeError):
            return timezone.now()


class InstructorSessionManager:
    """Manager for instructor-specific session operations"""

    @staticmethod
    def create_session_for_course(
        instructor,
        course_id: int,
        course_type: str,
        title: str,
        scheduled_start: datetime,
        scheduled_end: datetime,
        description: str = '',
        **kwargs
    ) -> LiveSession:
        """
        Create a new live session for a course

        Args:
            instructor: User instance (instructor)
            course_id: Course ID
            course_type: Type of course (course, masterclass, learnership)
            title: Session title
            scheduled_start: When session starts
            scheduled_end: When session ends
            description: Session description
            **kwargs: Additional session settings

        Returns:
            Created LiveSession instance
        """
        # Select BBB server
        service = BBBService()

        # Create session
        session = LiveSession.objects.create(
            instructor=instructor,
            course_id=course_id,
            course_type=course_type,
            title=title,
            description=description,
            scheduled_start=scheduled_start,
            scheduled_end=scheduled_end,
            bbb_server=service.server,
            status='scheduled',
            **kwargs
        )

        # Send announcement to course chat and 1-on-1 chats
        InstructorSessionManager.send_session_announcement_to_chat(session)

        return session

    @staticmethod
    def start_session(session: LiveSession) -> str:
        """
        Start a live session and get moderator join URL

        Args:
            session: LiveSession instance

        Returns:
            Moderator join URL
        """
        service = BBBService(session.bbb_server)

        # Create meeting in BBB
        service.create_meeting(session)

        # Update session status
        session.status = 'live'
        session.actual_start = timezone.now()
        session.save()

        # Increment server load
        session.bbb_server.current_load += 1
        session.bbb_server.save()

        # Generate join URL for instructor
        instructor_name = session.instructor.get_full_name() or session.instructor.email
        join_url = service.get_join_url(session, instructor_name, is_moderator=True)

        return join_url

    @staticmethod
    def end_session(session: LiveSession) -> None:
        """
        End a live session

        Args:
            session: LiveSession instance
        """
        service = BBBService(session.bbb_server)
        service.end_meeting(session)

        # Decrement server load
        if session.bbb_server.current_load > 0:
            session.bbb_server.current_load -= 1
            session.bbb_server.save()

        # Sync recordings
        service.sync_recordings(session)

        # Notify students that recording is available (if any new recordings)
        if session.has_recording:
            InstructorSessionManager.notify_recording_available(session)

        # Auto-accrue for Instructor
        from apps.facilitators.models import FacilitatorProfile, FacilitatorAttendance, CourseAssignment
        from django.contrib.contenttypes.models import ContentType
        
        try:
            profile = FacilitatorProfile.objects.get(user=session.instructor)
            
            # Find closest assignment
            # Map course_type to ContentType if needed
            ctype = None
            if session.course_type == 'masterclass':
                ctype = ContentType.objects.get(app_label='masterclasses', model='masterclass')
            elif session.course_type == 'learnership':
                ctype = ContentType.objects.get(app_label='learnerships', model='learnershipprogramme')
                
            assignment = None
            if ctype:
                assignment = CourseAssignment.objects.filter(
                    facilitator=profile,
                    content_type=ctype,
                    object_id=session.course_id,
                    status__in=['assigned', 'ongoing']
                ).first()
            
            if not assignment:
                # Fallback to legacy Course if course_type is 'course'
                assignment = CourseAssignment.objects.filter(
                    facilitator=profile,
                    course_id=session.course_id,
                    status__in=['assigned', 'ongoing']
                ).first()

            if assignment:
                attendance, created = FacilitatorAttendance.objects.get_or_create(
                    facilitator=profile,
                    assignment=assignment,
                    type='online',
                    status='active',
                    defaults={'clock_in': session.actual_start or timezone.now()}
                )
                attendance.clock_out = session.actual_end or timezone.now()
                attendance.process_clock_out(justification=f"Online Session: {session.title}")
                
        except Exception as e:
            # Don't break session ending if accrual fails
            print(f"DEBUG: Failed auto-accrual for session {session.id}: {e}")

    @staticmethod
    def get_session_join_url(session: LiveSession, user, is_moderator: bool = False) -> str:
        """
        Get join URL for a user

        Args:
            session: LiveSession instance
            user: User instance
            is_moderator: Whether user should join as moderator

        Returns:
            Join URL
        """
        service = BBBService(session.bbb_server)
        user_name = user.get_full_name() or user.email

        # Track attendance
        SessionAttendance.objects.get_or_create(
            session=session,
            user=user,
            defaults={'joined_as_moderator': is_moderator}
        )

        return service.get_join_url(session, user_name, is_moderator)

    @staticmethod
    def get_instructor_sessions(instructor, status: str = None) -> List[LiveSession]:
        """
        Get all sessions for an instructor

        Args:
            instructor: User instance
            status: Optional status filter

        Returns:
            QuerySet of LiveSession instances
        """
        queryset = LiveSession.objects.filter(instructor=instructor)

        if status:
            queryset = queryset.filter(status=status)

        return queryset.order_by('-scheduled_start')

    @staticmethod
    def invite_students_to_session(
        session: LiveSession,
        students: List[Dict],
        send_chat_invite: bool = True
    ) -> int:
        """
        Invite students to a session via email

        Args:
            session: LiveSession instance
            students: List of dicts with 'email' and 'name' keys
            send_chat_invite: Whether to send 1-on-1 chat invitations

        Returns:
            Number of invitations sent
        """
        return BBBSessionEmailService.invite_all_enrolled_students(
            session=session,
            enrolled_students=students,
            send_chat_invite=send_chat_invite,
        )

    @staticmethod
    def auto_invite_enrolled_students(session: LiveSession) -> int:
        """
        Automatically invite all enrolled students to a session

        Args:
            session: LiveSession instance

        Returns:
            Number of invitations sent
        """
        from apps.payments.models import Enrollment
        from django.contrib.contenttypes.models import ContentType
        from apps.masterclasses.models import Masterclass
        from apps.learnerships.models import LearnershipProgramme
        from apps.aicerts_courses.models import AiCertsCourse

        students = []
        seen_emails = set()

        # Get content type for the session's course
        try:
            if session.course_type == 'masterclass':
                ctype = ContentType.objects.get(app_label='masterclasses', model='masterclass')
                course_model = Masterclass
            elif session.course_type == 'learnership':
                ctype = ContentType.objects.get(app_label='learnerships', model='learnershipprogramme')
                course_model = LearnershipProgramme
            elif session.course_type == 'industry_training':
                ctype = ContentType.objects.get(app_label='aicerts_courses', model='aicertscourse')
                course_model = AiCertsCourse
            else:
                # Generic course type - try all
                enrollments = Enrollment.objects.filter(
                    content_type__model__in=['masterclass', 'learnershipprogramme', 'aicertscourse']
                ).select_related('user')
                for enrollment in enrollments:
                    if enrollment.user.email not in seen_emails:
                        students.append({
                            'email': enrollment.user.email,
                            'name': enrollment.user.get_full_name() or enrollment.user.email,
                        })
                        seen_emails.add(enrollment.user.email)
                return BBBSessionEmailService.invite_all_enrolled_students(
                    session=session,
                    enrolled_students=students,
                    send_chat_invite=True,
                )

            # Get enrollments for this specific course
            enrollments = Enrollment.objects.filter(
                content_type=ctype,
                object_id=session.course_id,
                status='enrolled'
            ).select_related('user')

            for enrollment in enrollments:
                if enrollment.user.email not in seen_emails:
                    students.append({
                        'email': enrollment.user.email,
                        'name': enrollment.user.get_full_name() or enrollment.user.email,
                    })
                    seen_emails.add(enrollment.user.email)

        except Exception as e:
            print(f"DEBUG: Failed to get enrolled students for session {session.id}: {e}")

        # Send invitations
        if students:
            return BBBSessionEmailService.invite_all_enrolled_students(
                session=session,
                enrolled_students=students,
                send_chat_invite=True,
            )
        
        return 0

    @staticmethod
    def send_session_announcement_to_chat(session: LiveSession) -> int:
        """
        Send BBB session announcement to course chat room and 1-on-1 chats
        
        Args:
            session: LiveSession instance
            
        Returns:
            Number of messages sent
        """
        from apps.communication.models import ChatRoom, ChatParticipant, Message
        from apps.learnerships.models import LearnershipEnrollment, LearnershipProgramme
        from django.contrib.contenttypes.models import ContentType
        
        messages_sent = 0
        
        try:
            # 1. Find or create course chat room
            course_app = 'learnerships' if session.course_type == 'learnership' else 'aicerts_courses'
            course_model = 'LearnershipProgramme' if session.course_type == 'learnership' else 'AiCertsCourse'
            
            chat_room, created = ChatRoom.objects.get_or_create(
                chat_type='course',
                course_app=course_app,
                course_model=course_model,
                course_id=session.course_id,
                defaults={
                    'name': f'{session.title} - Discussion',
                    'course_title': session.title,
                    'upcoming_bbb_session': session,
                    'bbb_session_info': {
                        'id': session.id,
                        'title': session.title,
                        'scheduled_start': session.scheduled_start.isoformat(),
                        'scheduled_end': session.scheduled_end.isoformat(),
                        'instructor_name': session.instructor.name if session.instructor else 'TBD',
                    }
                }
            )
            
            # Update upcoming session if room exists
            if not created:
                chat_room.upcoming_bbb_session = session
                chat_room.bbb_session_info = {
                    'id': session.id,
                    'title': session.title,
                    'scheduled_start': session.scheduled_start.isoformat(),
                    'scheduled_end': session.scheduled_end.isoformat(),
                    'instructor_name': session.instructor.name if session.instructor else 'TBD',
                }
                chat_room.save()
            
            # 2. Send announcement message to course chat
            announcement_text = f"""📺 **LIVE SESSION ANNOUNCEMENT**

**{session.title}**
📅 Date: {session.scheduled_start.strftime('%A, %d %B %Y')}
🕐 Time: {session.scheduled_start.strftime('%H:%M')} - {session.scheduled_end.strftime('%H:%M')}
👨‍🏫 Instructor: {session.instructor.name if session.instructor else 'TBD'}

Join the live session to interact with your instructor and ask questions in real-time!"""
            
            # Get all enrolled students for this course
            student_ids = []
            if session.course_type == 'learnership':
                student_ids = list(LearnershipEnrollment.objects.filter(
                    programme_id=session.course_id, active=True
                ).values_list('user_id', flat=True))
            
            # Send to course chat (broadcast)
            Message.objects.create(
                sender=session.instructor,
                receiver_id=student_ids[0] if student_ids else None,  # First student as placeholder
                chat_room=chat_room,
                message=announcement_text,
                message_type='announcement',
                bbb_session=session,
                type=False,  # System announcement
                metadata={'session_announcement': True}
            )
            messages_sent += 1
            
            # 3. Send to 1-on-1 chats with each student
            for student_id in student_ids:
                from apps.users.models import User
                student = User.objects.get(id=student_id)
                
                # Find or create 1-on-1 chat room
                one_on_one_room, _ = ChatRoom.objects.get_or_create(
                    chat_type='one_on_one',
                    defaults={'name': f'{session.instructor.email} <-> {student.email}'}
                )
                
                # Add participants
                instructor_participant, _ = ChatParticipant.objects.get_or_create(
                    chat_room=one_on_one_room,
                    user=session.instructor
                )
                student_participant, _ = ChatParticipant.objects.get_or_create(
                    chat_room=one_on_one_room,
                    user=student
                )
                
                # Send personalized message
                personal_message = f"""Hi {student.name or student.first_name},

You're invited to join the upcoming live session:

**{session.title}**
📅 {session.scheduled_start.strftime('%A, %d %B %Y')} at {session.scheduled_start.strftime('%H:%M')}
👨‍🏫 With {session.instructor.name if session.instructor else 'your instructor'}

See you there!"""
                
                Message.objects.create(
                    sender=session.instructor,
                    receiver=student,
                    chat_room=one_on_one_room,
                    message=personal_message,
                    message_type='text',
                    bbb_session=session,
                    metadata={'session_invite': True, 'session_id': session.id}
                )
                messages_sent += 1
            
        except Exception as e:
            print(f"Error sending session announcement: {e}")
        
        return messages_sent

    @staticmethod
    def notify_recording_available(session: LiveSession):
        """
        Notify all invited students that recording is available

        Args:
            session: LiveSession instance
        """
        try:
            # Get session recording
            recording = session.recordings.filter(published=True).order_by('-start_time').first()
            if not recording:
                return

            # Get all invitations
            invitations = session.invitations.filter(status__in=['sent', 'opened', 'joined'])
            
            site_domain = settings.FRONTEND_URL if hasattr(settings, 'FRONTEND_URL') else 'http://localhost:3000'
            recording_url = f"{site_domain}/student/recordings/{recording.id}/"

            for invitation in invitations:
                try:
                    BBBSessionEmailService.send_recording_available(
                        invitation=invitation,
                        session=session,
                        recording_url=recording_url,
                    )
                except Exception as e:
                    print(f"Failed to notify {invitation.email}: {e}")

        except Exception as e:
            print(f"DEBUG: Failed to notify recording available for session {session.id}: {e}")
