"""
BigBlueButton API URL Configuration
URL routing for BBB API endpoints
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LiveSessionViewSet, SessionRecordingViewSet

# Create API router
router = DefaultRouter()

# Register ViewSets
router.register(r'sessions', LiveSessionViewSet, basename='livesession')
router.register(r'recordings', SessionRecordingViewSet, basename='sessionrecording')

# URL patterns
urlpatterns = [
    path('', include(router.urls)),
]

# Available endpoints:
# GET    /api/bbb/sessions/                    - List all sessions (filtered by role)
# POST   /api/bbb/sessions/                    - Create new session (instructors)
# GET    /api/bbb/sessions/{id}/               - Get session details
# PUT    /api/bbb/sessions/{id}/               - Update session
# PATCH  /api/bbb/sessions/{id}/               - Partial update
# DELETE /api/bbb/sessions/{id}/               - Delete session
# POST   /api/bbb/sessions/{id}/start/         - Start session (instructor)
# POST   /api/bbb/sessions/{id}/end/           - End session (instructor)
# GET    /api/bbb/sessions/{id}/join/          - Get join URL
# GET    /api/bbb/sessions/{id}/attendees/     - Get session attendees (instructor)
# GET    /api/bbb/sessions/{id}/recordings/    - Get session recordings
# GET    /api/bbb/sessions/my_sessions/        - Get instructor's sessions
# GET    /api/bbb/sessions/upcoming/           - Get upcoming sessions (learners)
#
# GET    /api/bbb/recordings/                  - List all recordings (filtered by role)
# GET    /api/bbb/recordings/{id}/             - Get recording details
# POST   /api/bbb/recordings/{id}/publish/     - Publish recording (instructor)
# POST   /api/bbb/recordings/{id}/unpublish/   - Unpublish recording (instructor)
