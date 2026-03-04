"""
ASGI config for lms_project project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

application = get_asgi_application()





# lms_project/asgi.py
import os
import django
from django.core.asgi import get_asgi_application
from socketio import ASGIApp
import socketio

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

# Initialize Django ASGI application
django_asgi_app = get_asgi_application()

# Create Socket.IO server
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins=os.environ.get('SOCKETIO_CORS_ORIGINS', '').split(',') or [
        'http://localhost:3000',
        'http://localhost:5555',
        'http://127.0.0.1:8000',
        'http://192.168.1.100:8000',
        'http://10.0.2.2:8000',  # Android emulator
    ],
    ping_timeout=25,
    ping_interval=10,
    max_http_buffer_size=104857600,  # 100MB
    logger=True,
    engineio_logger=os.environ.get('DEBUG', 'False') == 'True',
)

# Create ASGI app that combines Django and Socket.IO
app = ASGIApp(sio, django_asgi_app)

# Import and register socket events after Django is ready
from apps.communication.socket_events import register_socket_events
register_socket_events(sio)

# Optional: Redis adapter for production scaling
if os.environ.get('ENVIRONMENT') == 'production':
    import socketio.redis_manager
    sio = socketio.AsyncServer(
        async_mode='asgi',
        client_manager=socketio.redis_manager.RedisManager(
            os.environ.get('SOCKETIO_REDIS_URL', 'redis://localhost:6379/1')
        ),
        cors_allowed_origins=os.environ.get('ALLOWED_HOSTS', '').split(','),
        ping_timeout=25,
        ping_interval=10,
    )