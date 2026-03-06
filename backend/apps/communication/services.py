# apps/communication/services.py
import logging
import socketio
import uuid
from django.conf import settings
from django.utils import timezone
from .models import ChatRoom, ChatParticipant, Notification, Message

logger = logging.getLogger(__name__)

class SocketService:
    """Service to handle real-time communications via Socket.IO"""
    _emitter = None

    @classmethod
    def get_emitter(cls):
        """Initialize and return the Socket.IO Redis emitter"""
        if cls._emitter is None:
            # Check if we should use Redis (usually production or when running separate processes)
            # We use the Emitter class to send messages from a non-socketio process
            redis_url = getattr(settings, 'SOCKETIO_REDIS_URL', 'redis://localhost:6379/1')
            try:
                # Use RedisManager as writer-only emitter
                cls._emitter = socketio.RedisManager(redis_url, write_only=True)
                logger.info("SocketIO Emitter initialized with Redis")
            except Exception as e:
                logger.error(f"Failed to initialize SocketIO Emitter: {e}")
                cls._emitter = None
        return cls._emitter

    @classmethod
    def emit_event(cls, event, data, room=None, namespace='/'):
        """Emit a real-time event through the Socket.IO emitter"""
        emitter = cls.get_emitter()
        if emitter:
            try:
                emitter.emit(event, data, room=room, namespace=namespace)
                return True
            except Exception as e:
                logger.error(f"SocketIO emit failed: {e}")
        return False

    @classmethod
    def notify_payment_status(cls, user_id, status, transaction_data):
        """Send real-time payment status update to a specific user"""
        return cls.emit_event(
            'payment_status_update',
            {
                'status': status,
                'transaction': transaction_data,
                'timestamp': timezone.now().isoformat()
            },
            room=f'user_{user_id}'
        )

    @classmethod
    def notify_enrollment_success(cls, user_id, enrollment_data):
        """Send real-time enrollment success notification"""
        return cls.emit_event(
            'enrollment_complete',
            {
                'success': True,
                'enrollment': enrollment_data,
                'timestamp': timezone.now().isoformat()
            },
            room=f'user_{user_id}'
        )


class ChatEnforcerService:
    """Service to automatically enroll students in relevant chat rooms"""

    @classmethod
    def enforce_enrollment_chats(cls, enrollment):
        """
        Ensures a student is added to:
        1. The Hosi Academy Community chat (global)
        2. A specific training/course chat
        3. A direct chat with their instructor
        """
        user = enrollment.user
        item = enrollment.get_enrolled_item()
        
        if not item:
            logger.warning(f"Could not find enrolled item for enrollment {enrollment.id}")
            return

        # 1. Ensure global community room
        cls._ensure_community_room(user)

        # 2. Course-specific room
        cls._ensure_course_room(user, enrollment, item)

        # 3. Direct chat with instructor
        cls._ensure_instructor_direct_chat(user, enrollment, item)

    @classmethod
    def _ensure_community_room(cls, user):
        """Adds user to global community room"""
        room_id = 'community_global'
        room, created = ChatRoom.objects.get_or_create(
            id=room_id,
            defaults={
                'name': f"CHART: {room_name}",
                'description': f"Official discussion room for {room_name}",
                'chat_type': 'course',
                'course_app': app_label,
                'course_model': model_name,
                'course_id': item_id,
                'course_title': room_name
            }
        )
        ChatParticipant.objects.get_or_create(
            chat_room=room,
            user=user,
            defaults={'role': 'learner'}
        )
        
        # Determine instructor name for the welcome message
        instructor_name = "your Instructor"
        if hasattr(item, 'instructor') and item.instructor:
            instructor_name = getattr(item.instructor, 'first_name', '') + ' ' + getattr(item.instructor, 'last_name', '')
            if not instructor_name.strip():
                instructor_name = item.instructor.username
        
        # Welcome message to the course chat room
        if created:
            try:
                from apps.users.models import User
                system_user = User.objects.filter(is_superuser=True).first() or user
                Message.objects.create(
                    sender=system_user,
                    chat_room=room,
                    message=f"Welcome to the {room_name} Chat Group! {instructor_name} will be guiding you. Say hello to your classmates!",
                    message_type='text'
                )
            except Exception as e:
                logger.error(f"Failed to generate course welcome message: {e}")


    @classmethod
    def _ensure_course_room(cls, user, enrollment, item):
        """Adds user to course-specific room"""
        # Determine room ID based on content object type and ID
        app_label = item._meta.app_label
        model_name = item._meta.model_name
        item_id = item.id
        
        room_id = f"course_{app_label}_{model_name}_{item_id}"
        room_name = getattr(item, 'title', getattr(item, 'name', 'Course Discussion'))
        
        room, created = ChatRoom.objects.get_or_create(
            id=room_id,
            defaults={
                'name': f"CHART: {room_name}",
                'description': f"Official discussion room for {room_name}",
                'chat_type': 'course',
                'course_app': app_label,
                'course_model': model_name,
                'course_id': item_id,
                'course_title': room_name
            }
        )
        ChatParticipant.objects.get_or_create(
            chat_room=room,
            user=user,
            defaults={'role': 'learner'}
        )
        
        # Determine instructor name for the welcome message
        instructor_name = "your Instructor"
        if hasattr(item, 'instructor') and item.instructor:
            instructor_name = getattr(item.instructor, 'first_name', '') + ' ' + getattr(item.instructor, 'last_name', '')
            if not instructor_name.strip():
                instructor_name = item.instructor.username
        
        # Welcome message to the course chat room
        if created:
            try:
                from apps.users.models import User
                system_user = User.objects.filter(is_superuser=True).first() or user
                Message.objects.create(
                    sender=system_user,
                    chat_room=room,
                    message=f"Welcome to the {room_name} Chat Group! {instructor_name} will be guiding you. Say hello to your classmates!",
                    message_type='text'
                )
            except Exception as e:
                logger.error(f"Failed to generate course welcome message: {e}")


    @classmethod
    def _ensure_instructor_direct_chat(cls, user, enrollment, item):
        """Ensures a direct chat between student and instructor exists"""
        # Find instructor. This depends on how the item links to instructors.
        instructor = None

        # Check standard fields for instructors
        if hasattr(item, 'instructor'):
            instructor = item.instructor
        elif hasattr(item, 'instructors'):
            instructor = item.instructors.first()
        elif hasattr(item, 'coordinator'):
            instructor = item.coordinator
        elif hasattr(item, '_meta') and item._meta.model_name == 'learnershipprogramme':
            # For LearnershipProgramme, find instructor from enrollment metadata or related data
            # Try to get from enrollment's payment order metadata
            try:
                from apps.payments.models import Order
                order = Order.objects.filter(
                    user=user,
                    metadata__programme_id=item.id
                ).order_by('-created_at').first()
                
                if order and order.metadata.get('instructor_id'):
                    from apps.users.models import User
                    instructor = User.objects.filter(
                        id=order.metadata['instructor_id'],
                        role_id=2  # Instructor role
                    ).first()
                    
                # If not found in order, try to find any instructor assigned to this programme
                if not instructor:
                    from apps.learnerships.models import LearnershipEnrollment
                    # Get all enrollments for this programme and find instructor references
                    programme_enrollments = LearnershipEnrollment.objects.filter(
                        programme=item,
                        active=True
                    ).values_list('user_id', flat=True)
                    
                    # Check if any enrollment has instructor metadata
                    for enroll_id in programme_enrollments[:10]:  # Check first 10
                        try:
                            order = Order.objects.filter(
                                user_id=enroll_id,
                                metadata__instructor_id__isnull=False
                            ).first()
                            if order and order.metadata.get('instructor_id'):
                                from apps.users.models import User
                                instructor = User.objects.filter(
                                    id=order.metadata['instructor_id'],
                                    role_id=2
                                ).first()
                                if instructor:
                                    break
                        except:
                            pass
            except Exception as e:
                logger.warning(f"Error finding instructor for learnership {item.id}: {e}")

        if not instructor:
            logger.info(f"No specific instructor found for {item}")
            return

        # Create 1-on-1 room ID (sorted to be unique regardless of order)
        user_ids = sorted([str(user.id), str(instructor.id)])
        room_id = f'direct_{"_".join(user_ids)}'

        room, created = ChatRoom.objects.get_or_create(
            id=room_id,
            defaults={
                'name': f"{user.get_full_name() or user.username} & {instructor.get_full_name() or instructor.username}",
                'chat_type': 'one_on_one',
            }
        )

        # Add both to the room
        ChatParticipant.objects.get_or_create(chat_room=room, user=user, defaults={'role': 'learner'})
        ChatParticipant.objects.get_or_create(chat_room=room, user=instructor, defaults={'role': 'instructor'})

        
        # Send a welcome message from the instructor if it's the first time
        if created:
            Message.objects.create(
                sender=instructor,
                receiver=user,
                chat_room=room,
                message=f"Hello {user.first_name or user.username}, welcome to Hosi Academy! I am your instructor for this course. Feel free to reach out here if you have any questions.",
                message_type='text'
            )

        # Autogenerated message to instructor about student joining
        Message.objects.create(
            sender=user,
            receiver=instructor,
            chat_room=room,
            message=f"System Notification: Student {user.first_name or user.username} {user.last_name or ''} has joined your course.",
            message_type='text'
        )

