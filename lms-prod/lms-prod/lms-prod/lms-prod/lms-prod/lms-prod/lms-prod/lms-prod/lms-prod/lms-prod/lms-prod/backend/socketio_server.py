# socketio_server.py
import os
import json
import logging
from django.utils import timezone
from datetime import datetime
from typing import Dict, Any
import socketio
from django.conf import settings
from django.contrib.auth.models import User
from django.core.asgi import get_asgi_application
import jwt
from asgiref.sync import sync_to_async

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'your_project.settings')

# Get Django ASGI application
django_asgi_app = get_asgi_application()

# Create Socket.IO server
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins='*' if settings.DEBUG else [
        'http://localhost:3000',      # Flutter web dev
        'http://localhost:5555',      # Flutter mobile dev
        'http://192.168.1.100:8000',  # Your dev IP
        'http://10.0.2.2:8000',       # Android emulator
        'https://hosi.academy',       # Production domain
    ],
    # Mobile optimization
    ping_timeout=25,
    ping_interval=10,
    max_http_buffer_size=1e8,  # 100MB for file uploads
    logger=True,
    engineio_logger=True,
)

# Redis adapter for production scaling (optional)
# if settings.DEBUG == False:
#     import socketio.redis_manager
#     sio = socketio.AsyncServer(
#         async_mode='asgi',
#         client_manager=socketio.redis_manager.RedisManager(
#             'redis://localhost:6379/0'
#         ),
#         cors_allowed_origins=settings.ALLOWED_HOSTS,
#     )

# Mount Socket.IO app
app = socketio.ASGIApp(sio, django_asgi_app)

# In-memory storage for online users (use Redis in production)
online_users: Dict[str, Dict[str, Any]] = {}

# Authentication middleware
@sio.event
async def connect(sid, environ, auth=None):
    """
    Handle new Socket.IO connections with Django authentication
    """
    try:
        # 1. Extract token from either headers or auth payload
        token = None
        auth_header = environ.get('HTTP_AUTHORIZATION', '')
        
        if auth and isinstance(auth, dict):
            token = auth.get('token') or auth.get('Authorization') or auth.get('bearer')
            if token and token.startswith('Bearer '):
                token = token.split('Bearer ')[1]
        
        if not token and auth_header.startswith('Bearer '):
            token = auth_header.split('Bearer ')[1]
            
        user_id = (auth or {}).get('userId') if auth else environ.get('HTTP_USER_ID')
        client_type = (auth or {}).get('clientType') if auth else environ.get('HTTP_CLIENT_TYPE', 'unknown')

        logger.info(f'Connection attempt from {sid}: user_id={user_id}, token_provided={bool(token)}')
        
        # 2. Authentication Logic
        user = None
        if token:
            try:
                from rest_framework_simplejwt.tokens import AccessToken
                access_token = AccessToken(token)
                user_id = str(access_token['user_id'])
                user = await sync_to_async(User.objects.get)(id=user_id)
            except Exception as auth_error:
                logger.error(f'JWT Auth failed for {sid}: {auth_error}')
                if not settings.DEBUG:
                    await sio.disconnect(sid)
                    return False

        # 3. Development Fallback
        if not user and settings.DEBUG:
            logger.info(f'DEBUG MODE: Using fallback authentication for {sid}')
            @sync_to_async
            def get_fallback_user():
                target_id = user_id if user_id and str(user_id).isdigit() else None
                if target_id:
                    try: return User.objects.get(id=target_id)
                    except: pass
                return User.objects.all().first()
            
            user = await get_fallback_user()
            if user:
                user_id = str(user.id)
            else:
                logger.error("No users found for fallback")
                await sio.disconnect(sid)
                return False

        if not user:
            logger.warning(f'Unauthorized connection attempt for {sid}')
            await sio.disconnect(sid)
            return False
        
        # Save user session
        await sio.save_session(sid, {
            'user_id': user_id,
            'username': user.username,
            'email': user.email,
            'authenticated': True,
            'connected_at': timezone.now().isoformat(),
            'client_type': client_type,
        })
        
        # Add to online users
        online_users[user_id] = {
            'sid': sid,
            'username': user.username,
            'status': 'online',
            'last_seen': timezone.now().isoformat(),
        }
        
        # Join user's personal room
        await sio.enter_room(sid, f'user_{user_id}')
        
        # Broadcast user online status
        await sio.emit('user_online', {
            'userId': user_id,
            'username': user.username,
            'timestamp': timezone.now().isoformat(),
        }, skip_sid=sid)
        
        logger.info(f'User {user.username} ({user_id}) connected with sid {sid}')
        return True
        
    except Exception as e:
        logger.error(f'Connect error for {sid}: {e}')
        await sio.disconnect(sid)
        return False

@sio.event
async def disconnect(sid):
    """
    Handle user disconnection
    """
    try:
        session = await sio.get_session(sid)
        user_id = session.get('user_id')
        
        if user_id and user_id in online_users:
            # Remove from online users
            user_data = online_users.pop(user_id)
            
            # Broadcast user offline status
            await sio.emit('user_offline', {
                'userId': user_id,
                'username': user_data['username'],
                'timestamp': timezone.now().isoformat(),
            })
            
            logger.info(f'User {user_data["username"]} ({user_id}) disconnected')
            
    except Exception as e:
        logger.error(f'Disconnect error for {sid}: {e}')

# Chat Events
@sio.event
async def join_user(sid, data):
    """
    User joins the system - join their courses and groups
    """
    session = await sio.get_session(sid)
    user_id = session.get('user_id')
    
    if not user_id:
        return
    
    logger.info(f'User {user_id} joining rooms')
    
    # Join user's enrolled course rooms
    # This would typically query your database
    user_courses = ['course_101', 'course_102']  # Mock data
    
    for course_id in user_courses:
        await sio.enter_room(sid, f'course_{course_id}')
        logger.info(f'User {user_id} joined course room {course_id}')
    
    # Join user's study groups
    user_groups = ['group_1', 'group_2']  # Mock data
    
    for group_id in user_groups:
        await sio.enter_room(sid, f'group_{group_id}')
        logger.info(f'User {user_id} joined group room {group_id}')
    
    await sio.emit('rooms_joined', {
        'userId': user_id,
        'courses': user_courses,
        'groups': user_groups,
        'timestamp': timezone.now().isoformat(),
    }, to=sid)

@sio.event
async def send_message(sid, data):
    """
    Send a chat message
    """
    try:
        session = await sio.get_session(sid)
        user_id = session.get('user_id')
        
        if not user_id:
            await sio.emit('error', {
                'message': 'Not authenticated',
                'code': 'AUTH_ERROR',
            }, to=sid)
            return
        
        # Validate message data
        required_fields = ['chatId', 'content', 'senderId', 'senderName']
        for field in required_fields:
            if field not in data:
                await sio.emit('error', {
                    'message': f'Missing field: {field}',
                    'code': 'VALIDATION_ERROR',
                }, to=sid)
                return
        
        # Create message object
        message = {
            'id': f'msg_{datetime.now().timestamp()}',
            'chatId': data['chatId'],
            'senderId': user_id,
            'senderName': data['senderName'],
            'content': data['content'],
            'type': data.get('type', 'text'),
            'timestamp': timezone.now().isoformat(),
            'isRead': False,
            'isEdited': False,
            'isDeleted': False,
            'attachments': data.get('attachments', []),
            'replyToId': data.get('replyToId'),
        }
        
        # Save to database (async)
        await save_message_to_db(message)
        
        # Broadcast to chat room
        await sio.emit('new_message', message, room=f'chat_{data["chatId"]}')
        
        # Send acknowledgment
        await sio.emit('message_sent', {
            'success': True,
            'message': message,
            'timestamp': timezone.now().isoformat(),
        }, to=sid)
        
        logger.info(f'Message sent by {user_id} in chat {data["chatId"]}')
        
    except Exception as e:
        logger.error(f'Error sending message: {e}')
        await sio.emit('error', {
            'message': str(e),
            'code': 'SERVER_ERROR',
        }, to=sid)

async def save_message_to_db(message: Dict[str, Any]):
    """
    Save message to Django database
    """
    # This is where you'd save to your Django models
    # Example:
    # from chat.models import ChatMessage
    # await sync_to_async(ChatMessage.objects.create)(
    #     chat_id=message['chatId'],
    #     sender_id=message['senderId'],
    #     content=message['content'],
    #     message_type=message['type'],
    #     created_at=datetime.fromisoformat(message['timestamp']),
    # )
    pass

@sio.event
async def update_presence(sid, data):
    """
    Update user presence status
    """
    session = await sio.get_session(sid)
    user_id = session.get('user_id')
    
    if not user_id or user_id not in online_users:
        return
    
    status = data.get('status', 'online')
    
    # Update online users
    online_users[user_id]['status'] = status
    online_users[user_id]['last_seen'] = timezone.now().isoformat()
    
    # Broadcast presence update
    await sio.emit('user_presence', {
        'userId': user_id,
        'status': status,
        'timestamp': timezone.now().isoformat(),
        'username': online_users[user_id]['username'],
    }, skip_sid=sid)
    
    logger.info(f'User {user_id} presence updated to {status}')

@sio.event
async def typing(sid, data):
    """
    Handle typing indicators
    """
    session = await sio.get_session(sid)
    user_id = session.get('user_id')
    
    if not user_id:
        return
    
    typing_data = {
        'userId': user_id,
        'chatId': data.get('chatId'),
        'isTyping': data.get('isTyping', False),
        'timestamp': timezone.now().isoformat(),
        'username': session.get('username'),
    }
    
    # Broadcast to chat room (excluding sender)
    await sio.emit('typing_indicator', typing_data, 
                   room=f'chat_{data.get("chatId")}', 
                   skip_sid=sid)

# BigBlueButton Integration Events
@sio.event
async def create_bbb_session(sid, data):
    """
    Create a new BigBlueButton session
    """
    session = await sio.get_session(sid)
    user_id = session.get('user_id')
    
    if not user_id:
        return
    
    # Generate meeting ID
    meeting_id = f"bbb_{data.get('courseId', 'general')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Call BBB API to create meeting
    bbb_data = {
        'meetingId': meeting_id,
        'meetingName': data.get('title', 'Hosi Academy Session'),
        'attendeePW': 'attendee123',
        'moderatorPW': 'moderator123',
        'duration': data.get('duration', 120),
        'record': data.get('record', True),
    }
    
    # Make API call to BBB server
    # response = await create_bbb_meeting(bbb_data)
    
    # For now, return mock data
    response = {
        'success': True,
        'meetingId': meeting_id,
        'joinUrl': f'https://bbb.hosi.academy/b/{meeting_id}',
        'moderatorPassword': 'moderator123',
        'attendeePassword': 'attendee123',
    }
    
    await sio.emit('bbb_session_created', response, to=sid)

@sio.event
async def join_bbb_session(sid, data):
    """
    Join an existing BBB session
    """
    meeting_id = data.get('meetingId')
    password = data.get('password', 'attendee123')
    
    # Verify user has access to this meeting
    # This would check your database
    
    join_url = f'https://bbb.hosi.academy/b/{meeting_id}?password={password}'
    
    await sio.emit('bbb_join_url', {
        'meetingId': meeting_id,
        'joinUrl': join_url,
        'timestamp': timezone.now().isoformat(),
    }, to=sid)

# Utility functions
async def get_online_users_count():
    """Get count of online users"""
    return len(online_users)

async def get_user_rooms(user_id: str):
    """Get all rooms a user is in"""
    # This would query your database
    return [f'user_{user_id}', 'course_101', 'group_1']

# Run with: uvicorn socketio_server:app --host 0.0.0.0 --port 8000