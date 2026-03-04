# lms_project/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Custom admin sites for Masterclasses (analytics + completed)
from apps.masterclasses.admin import analytics_site, completed_site

urlpatterns = [
    # Masterclasses API
    path('api/v1/courses/masterclasses/', include('apps.masterclasses.urls')),

    # Django Default Admin
    path("admin/", admin.site.urls),

    # Custom Masterclasses admin sections
    path('admin/masterclasses/analytics/', analytics_site.urls, name='masterclasses-analytics'),
    path('admin/masterclasses/completed/', completed_site.urls, name='completed-masterclasses'),

    # API v1 - Clean, unique prefixes for each app
    path("api/v1/", include("apps.users.urls")),                           # User registration & authentication
    path("api/v1/courses/", include("apps.aicerts_courses.urls")),          # AICERTs raw courses
    path("api/v1/aicerts/", include("apps.aicerts_integration.urls")),     # AICERTs partnership integration (SSO, enrollment sync)
    path("api/v1/learnerships/", include("apps.learnerships.urls")),       # Learnerships (programmes, enrollments, city autocomplete)
    path("api/v1/payments/", include("apps.payments.urls")),
    path("api/v1/enrollments/", include("apps.enrollments.urls")),        # Provisional enrollments (cash/learnership verification)
    path("api/v1/student-portal/", include("apps.learner_portal.urls")),  # Student portal (wishlist, cart, catalog)
    path("api/v1/facilitators/", include("apps.facilitators.urls")),
    path("api/v1/industry-training/", include("apps.industry_based_training.urls")),
    path("api/v1/referrals/", include("apps.referrals.urls")),             # Referrals & invitations

    # Frontend dynamic content & theme/appearance
    path("api/v1/frontend/", include("apps.frontend_manage.urls")),

    # Localization & Country-sensitive features
    path("api/v1/localization/", include("apps.localization.urls")),

    # Socket.io / Real-time Communication
    path("api/v1/communication/", include("apps.communication.urls")),

    # Architecture Enhancements
    path("api/v1/bbb/", include("apps.bbb_integration.urls")),
    path("api/v1/videos/", include("apps.video_content.urls")),
    path("api/v1/certificates/", include("apps.certificates.urls")),
]

# Serve static & media files in development only
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)