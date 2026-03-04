"""
Django settings for lms_project project.
Generated and customized for Hosi Academy LMS monorepo (Django + Flutter).
Africa-focused, culturally resonant, and impact-driven.
Partner integration with AI Certs - courses synced automatically.
Facilitators & Trainers Analytics and Assignment System.
"""
import os
from datetime import timedelta
from pathlib import Path
from decouple import config, Csv

# ==================== CELERY CONFIGURATION ====================
# Must be at the top for proper module loading
# from celery import Celery  # Temporarily disabled due to circular import

# Set the default Django settings module for the Celery app
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

# ==================== BUILD PATHS ====================
BASE_DIR = Path(__file__).resolve().parent.parent

# ==================== AICERTS PARTNERSHIP INTEGRATION ====================
# SSO API Configuration
AICERTS_SSO_BASE_URL = config('AICERTS_SSO_BASE_URL', default='https://learn.aicerts.io/webservice/rest/server.php')
AICERTS_WSTOKEN = config('AICERTS_WSTOKEN', default='')
AICERTS_SECRET_KEY = config('AICERTS_SECRET_KEY', default='')
AICERTS_PARTNER_ID = config('AICERTS_PARTNER_ID', default='', cast=int)

# Course Data API Configuration
AICERTS_COURSE_API_BASE_URL = config('AICERTS_COURSE_API_BASE_URL', default='https://www.aicerts.ai/wp-json/aicerts-api/v1')

# Sync and Automation Settings
AICERTS_SYNC_ENABLED = config('AICERTS_SYNC_ENABLED', default=True, cast=bool)
AICERTS_SYNC_INTERVAL_HOURS = config('AICERTS_SYNC_INTERVAL_HOURS', default=24, cast=int)
AICERTS_AUTO_ENROLL = config('AICERTS_AUTO_ENROLL', default=True, cast=bool)
AICERTS_AUTO_CREATE_USERS = config('AICERTS_AUTO_CREATE_USERS', default=True, cast=bool)

# API Constants
AICERTS_STUDENT_ROLE_ID = 5  # Role ID for students in AICERTs LMS
AICERTS_TEACHER_ROLE_ID = 3  # Role ID for teachers/instructors in AICERTs LMS
AICERTS_REST_FORMAT = 'json'
AICERTS_REQUEST_TIMEOUT = 30  # Timeout for API requests in seconds

# ==================== SECURITY & BASIC SETTINGS ====================
SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-me-in-production-please')
DEBUG = config('DEBUG', default=True, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1', cast=Csv())

# ==================== INSTALLED APPS ====================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    'corsheaders',
    'rest_framework',
    'rest_framework_simplejwt',

    'apps.users.apps.UsersConfig',
    'core',
    'apps.aicerts_courses',
    'apps.aicerts_integration',
    'apps.courses',
    'apps.learnerships',
    'apps.payments',
    'apps.enrollments',  # Provisional enrollments for cash/learnership verification
    'apps.learner_portal.apps.StudentPortalConfig',  # Student portal with wishlist, cart, and marketing features
    'apps.communication',
    'apps.referrals',
    'apps.reviews',
    'apps.notifications',
    'apps.content',
    'apps.appearance',
    'apps.frontend_manage',
    'apps.localization',
    'apps.organizations',
    'apps.analytics',
    'apps.facilitators',
    'apps.industry_based_training',
    'apps.masterclasses',
    'apps.bbb_integration',  # BigBlueButton live sessions
    'apps.video_content',
    'apps.certificates',
    'django_countries',
]

# ==================== MIDDLEWARE ====================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # Currency detection for automatic price conversion
    'apps.payments.middleware.CurrencyDetectionMiddleware',
]

# ==================== TEMPLATES & URLS ====================
ROOT_URLCONF = 'lms_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            BASE_DIR / 'templates',
            BASE_DIR / 'core' / 'templates',
            BASE_DIR / 'apps/facilitators/templates',
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'lms_project.wsgi.application'
ASGI_APPLICATION = 'lms_project.asgi.application'

# ==================== DATABASE ====================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='hosiacademylms'),
        'USER': config('DB_USER', default='postgres'),
        'PASSWORD': config('DB_PASSWORD', default='MAZAtaka@45'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
        'OPTIONS': {
            'options': '-c search_path=public',
            'connect_timeout': 10,
        },
        # Connection pooling: keep connections alive for 5 minutes (production)
        # Set to 0 in DEBUG mode to avoid stale connections during development
        'CONN_MAX_AGE': config('DB_CONN_MAX_AGE', default=300 if not DEBUG else 0, cast=int),
        # Health checks to prevent stale connections
        'CONN_HEALTH_CHECKS': True,
    }
}

# ==================== AUTH & INTERNATIONALIZATION ====================
AUTH_USER_MODEL = 'users.User'

# Password Validation (Issue #4: Strong password requirements)
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 12,  # FIXED: 12 chars minimum instead of 6
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Johannesburg'  # SAST
USE_I18N = True
USE_TZ = True

# ==================== STATIC & MEDIA ====================
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'assets'),  # Your logo location
]


MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ==================== REST FRAMEWORK ====================
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
        # REMOVED: BasicAuthentication (security issue #11 - insecure over non-HTTPS)
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',  # FIXED: Changed from AllowAny (issue #12)
    ],
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': config('THROTTLE_ANON_RATE', default='1000/day'),
        'user': config('THROTTLE_USER_RATE', default='5000/day'),
        'registration': config('THROTTLE_REGISTRATION_RATE', default='10/hour'),
    },
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
        'rest_framework.renderers.BrowsableAPIRenderer' if DEBUG else 'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
        'rest_framework.parsers.FormParser',
        'rest_framework.parsers.MultiPartParser',
    ],
}

# ==================== CORS ====================
# Development and Production CORS Configuration
# Includes AICerts domains for API integration
CORS_ALLOWED_ORIGINS = config(
    'CORS_ALLOWED_ORIGINS',
    default='http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000,http://127.0.0.1:8000,http://localhost:8001',
    cast=Csv()
)

# Allow credentials for authenticated requests
CORS_ALLOW_CREDENTIALS = True

# Custom headers for API integration (AICerts, SSO, Socket.IO)
CORS_ALLOW_HEADERS = [
    'authorization',
    'content-type',
    'user-id',
    'client-type',
    'x-requested-with',
    'socket-io',
    'access-control-allow-origin',
    'x-api-key',  # For API authentication
    'x-partner-id',  # AICerts partner ID
    'x-signature',  # HMAC signature for AICerts
    'x-timestamp',  # Timestamp for signature validation
    'cache-control',
    'pragma',
]

# Allowed HTTP methods
CORS_ALLOW_METHODS = [
    'GET',
    'POST',
    'PUT',
    'PATCH',
    'DELETE',
    'OPTIONS',
    'HEAD',
]

# Expose headers that frontend can access
CORS_EXPOSE_HEADERS = [
    'content-length',
    'content-type',
    'x-api-version',
    'x-rate-limit-remaining',
    'x-rate-limit-reset',
]

# Preflight request caching (24 hours)
CORS_PREFLIGHT_MAX_AGE = 86400

# In development, allow all origins for easier testing
# In production, this is overridden by CORS_ALLOWED_ORIGINS from environment
if DEBUG:
    CORS_ALLOW_ALL_ORIGINS = True

# ==================== SIMPLE JWT ====================
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=config('JWT_ACCESS_TOKEN_LIFETIME', default=15, cast=int)),  # FIXED: 15 min instead of 60 (issue #10)
    'REFRESH_TOKEN_LIFETIME': timedelta(days=config('JWT_REFRESH_TOKEN_LIFETIME', default=7, cast=int)),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# ==================== EMAIL CONFIGURATION ====================
EMAIL_BACKEND = config('EMAIL_BACKEND', default='django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='noreply@hosiacademy.com')

# Email Verification Settings (Issue #5)
EMAIL_VERIFICATION_REQUIRED = config('EMAIL_VERIFICATION_REQUIRED', default=True, cast=bool)
EMAIL_VERIFICATION_TOKEN_EXPIRY_HOURS = config('EMAIL_VERIFICATION_TOKEN_EXPIRY_HOURS', default=24, cast=int)
FRONTEND_EMAIL_VERIFY_URL = config('FRONTEND_EMAIL_VERIFY_URL', default='http://localhost:5000/verify-email')

# ==================== REDIS CACHE CONFIGURATION ====================
# Redis for caching (online users, messages, chat rooms)
REDIS_HOST = config('REDIS_HOST', default='localhost')
REDIS_PORT = config('REDIS_PORT', default=6379, cast=int)
REDIS_DB = config('REDIS_DB', default=0, cast=int)
REDIS_PASSWORD = config('REDIS_PASSWORD', default='')
REDIS_CACHE_TTL = config('REDIS_CACHE_TTL', default=300, cast=int)  # 5 minutes

# Django Caching with Redis
if not DEBUG:
    CACHES = {
        'default': {
            'BACKEND': 'django_redis.cache.RedisCache',
            'LOCATION': f'redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}',
            'OPTIONS': {
                'CLIENT_CLASS': 'django_redis.client.DefaultClient',
                'password': REDIS_PASSWORD if REDIS_PASSWORD else None,
            },
            'KEY_PREFIX': 'hosi_lms',
            'TIMEOUT': REDIS_CACHE_TTL,
        }
    }
else:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'unique-snowflake',
        }
    }

# ==================== CELERY SETTINGS ====================
CELERY_BROKER_URL = config('CELERY_BROKER_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND = config('CELERY_RESULT_BACKEND', default='redis://localhost:6379/0')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Africa/Johannesburg'  # SAST

# Scheduled tasks (Beat) - autosyncing your AICERTs courses
CELERY_BEAT_SCHEDULE = {
    'daily-raw-aicerts-sync': {
        'task': 'apps.aicerts_courses.tasks.sync_aicerts_courses',
        'schedule': 86400.0,  # Every 24 hours (daily)
        'options': {'expires': 3600},
    },
    'hourly-facilitator-course-sync': {
        'task': 'apps.facilitators.tasks.sync_facilitator_courses',
        'schedule': 3600.0,  # Every hour
        'options': {'expires': 1800},
    },
    # AICERTs Partnership Integration Tasks
    'daily-aicerts-course-sync': {
        'task': 'aicerts.sync_courses',
        'schedule': 86400.0,  # Daily at 2:00 AM (configured in crontab if needed)
        'options': {'expires': 3600},
    },
    'retry-failed-enrollments': {
        'task': 'aicerts.retry_failed_enrollments',
        'schedule': 21600.0,  # Every 6 hours
        'options': {'expires': 3600},
    },
    'cleanup-old-sso-sessions': {
        'task': 'aicerts.cleanup_old_sso_sessions',
        'schedule': 86400.0,  # Daily
        'options': {'expires': 3600},
    },
    'cleanup-old-sync-logs': {
        'task': 'aicerts.cleanup_old_sync_logs',
        'schedule': 604800.0,  # Weekly (7 days)
        'options': {'expires': 3600},
    },
    'verify-enrollment-status': {
        'task': 'aicerts.verify_enrollment_status',
        'schedule': 604800.0,  # Weekly
        'options': {'expires': 3600},
    },
    # Provisional Enrollment Tasks
    'expire-provisional-enrollments': {
        'task': 'apps.enrollments.tasks.expire_provisional_enrollments',
        'schedule': 86400.0,  # Daily at midnight
        'options': {'expires': 3600},
    },
    'send-expiry-warning-emails': {
        'task': 'apps.enrollments.tasks.send_expiry_warning_emails',
        'schedule': 86400.0,  # Daily
        'options': {'expires': 3600},
    },
}

# ==================== FACILITATORS CONFIG ====================
FACILITATORS_CONFIG = {
    'API_BASE_URL': '/api/v1/facilitators/',
    'PERFORMANCE_UPDATE_INTERVAL': 24,
    'AUTO_ASSIGNMENT_ENABLED': config('FACILITATORS_AUTO_ASSIGNMENT_ENABLED', default=True, cast=bool),
    'SUGGESTION_ALGORITHM': 'weighted',
    'MIN_RATINGS_FOR_PERFORMANCE': 3,
    'RATING_WEIGHTS': {
        'knowledge': 0.25,
        'communication': 0.20,
        'responsiveness': 0.20,
        'support': 0.20,
        'materials': 0.15,
    },
    'MAX_ASSIGNMENTS_PER_FACILITATOR': 5,
    'ASSIGNMENT_OVERLAP_BUFFER': 7,
    'DEFAULT_ASSIGNMENT_DURATION': 30,
    'SEND_ASSIGNMENT_NOTIFICATIONS': True,
    'SEND_PERFORMANCE_REVIEW_REMINDERS': True,
    'NOTIFICATION_DAYS_BEFORE_REVIEW': 7,
    'ANALYTICS_UPDATE_FREQUENCY': 'daily',
    'KEEP_ANALYTICS_HISTORY': 365,
    'GENERATE_REPORTS': True,
    'SYNC_WITH_AICERTS': True,
    'AICERTS_SYNC_FREQUENCY': 24,
    'ENABLE_ZOOM_INTEGRATION': False,
    'ENABLE_CALENDAR_INTEGRATION': False,
    'DASHBOARD_REFRESH_INTERVAL': 300,
    'SHOW_PERFORMANCE_TRENDS': True,
    'ENABLE_COMPARISON_VIEWS': True,
    'API_RATE_LIMIT': '100/hour',
    'REQUIRE_SSL_FOR_API': not DEBUG,
    'ENABLE_API_KEY_AUTH': True,
    'EXECUTIVE_DASHBOARD_ENABLED': True,
    'EXECUTIVE_DASHBOARD_ROLES': ['admin', 'executive', 'manager'],
    'EXECUTIVE_DASHBOARD_FEATURES': [
        'performance_overview',
        'assignment_analytics',
        'course_utilization',
        'facilitator_comparison',
        'revenue_impact',
    ],
}

COURSE_ASSIGNMENT_CONFIG = {
    'ENABLE_BULK_ASSIGNMENT': True,
    'ENABLE_AUTO_SUGGESTIONS': True,
    'SUGGESTION_ALGORITHM': {
        'specialization_weight': 0.4,
        'performance_weight': 0.3,
        'availability_weight': 0.2,
        'experience_weight': 0.1,
    },
    'ALLOW_OVERLAPPING_ASSIGNMENTS': False,
    'MAX_WORKLOAD_PERCENTAGE': 150,
    'MINIMUM_RATING_FOR_ASSIGNMENT': 3.0,
    'REQUIRE_CONTRACT_VALIDITY': True,
}

PERFORMANCE_APPRAISAL_CONFIG = {
    'APPRAISAL_CYCLE': 'quarterly',
    'AUTO_SCHEDULE_APPRAISALS': True,
    'APPRAISAL_REMINDER_DAYS': [30, 15, 7, 3, 1],
    'ALLOW_SELF_ASSESSMENT': True,
    'REQUIRE_REVIEWER_APPROVAL': True,
    'ENABLE_360_FEEDBACK': True,
    'COMPETENCY_WEIGHTS': {
        'knowledge_expertise': 0.15,
        'teaching_effectiveness': 0.20,
        'student_engagement': 0.15,
        'content_development': 0.10,
        'assessment_design': 0.10,
        'communication_skills': 0.10,
        'technology_use': 0.05,
        'collaboration': 0.05,
        'professionalism': 0.10,
    },
}

# ==================== SOCKET.IO CONFIGURATION ====================
SOCKETIO_CONFIG = {
    'ENABLED': config('SOCKETIO_ENABLED', default=True, cast=bool),
    'HOST': config('SOCKETIO_HOST', default='0.0.0.0'),
    'PORT': config('SOCKETIO_PORT', default=8001, cast=int),
    'REDIS_URL': config('SOCKETIO_REDIS_URL', default='redis://localhost:6379/1'),
    'CORS_ALLOWED_ORIGINS': config(
        'SOCKETIO_CORS_ORIGINS', 
        default='http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000,http://127.0.0.1:8000,http://localhost:8001,http://127.0.0.1:8001',
        cast=Csv()
    ),
    'PING_TIMEOUT': config('SOCKETIO_PING_TIMEOUT', default=25, cast=int),
    'PING_INTERVAL': config('SOCKETIO_PING_INTERVAL', default=10, cast=int),
    'MAX_HTTP_BUFFER_SIZE': config('SOCKETIO_MAX_BUFFER', default=104857600, cast=int),
    'ASYNC_MODE': config('SOCKETIO_ASYNC_MODE', default='asgi'),
    'LOGGING': config('SOCKETIO_LOGGING', default=DEBUG, cast=bool),
    'JWT_AUTH_ENABLED': config('SOCKETIO_JWT_AUTH', default=True, cast=bool),
    'HEARTBEAT_INTERVAL': config('SOCKETIO_HEARTBEAT', default=15, cast=int),
}

# Socket.io frontend URL
SOCKETIO_FRONTEND_URL = config('SOCKETIO_FRONTEND_URL', default='http://localhost:3000')

# ==================== LOGGING ====================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': True,
        },
        'apps.facilitators': {
            'handlers': ['console'],
            'level': 'DEBUG' if DEBUG else 'INFO',
            'propagate': False,
        },
        'apps.payments': {
            'handlers': ['console'],
            'level': 'DEBUG' if DEBUG else 'INFO',
            'propagate': False,
        },
    },
}

# ==================== AICERTS API ====================
AICERTS_CONFIG = {
    'BASE_URL': config('AICERTS_BASE_URL', default='https://www.aicerts.ai/wp-json/aicerts-api/v1'),
    'COURSES_ENDPOINT': '/courses',
    'COURSE_DETAIL_ENDPOINT': '/course/{id}',
    'API_TIMEOUT': config('AICERTS_API_TIMEOUT', default=30, cast=int),
    'MAX_RETRIES': config('AICERTS_MAX_RETRIES', default=3, cast=int),
    'RETRY_DELAY': config('AICERTS_RETRY_DELAY', default=1, cast=int),
    'PER_PAGE': config('AICERTS_PER_PAGE', default=100, cast=int),
    'ENABLE_AUTO_SYNC': config('AICERTS_ENABLE_AUTO_SYNC', default=True, cast=bool),
    'SYNC_ON_STARTUP': config('AICERTS_SYNC_ON_STARTUP', default=False, cast=bool),
    'FILTER_SELF_PACED': config('AICERTS_FILTER_SELF_PACED', default=True, cast=bool),
    'INDUSTRY_MAPPING_ENABLED': config('AICERTS_INDUSTRY_MAPPING_ENABLED', default=True, cast=bool),
}

# Industry mapping
INDUSTRY_MAPPING = {
    'Healthcare': ['healthcare', 'health', 'doctor', 'medical', 'pharma', 'nurse'],
    'Mining': ['mining'],
    'Real Estate': ['real estate'],
    'Telecommunications': ['telecommunications', 'telecom'],
    'Finance': ['finance', 'banking', 'accounting', 'investment'],
    'Legal': ['legal', 'law', 'attorney', 'compliance'],
    'Sustainability': ['sustainability', 'environment', 'green'],
    'AI Agent': ['agent', 'automation', 'bot'],
    'Data & Robotics': ['data', 'robotics', 'machine learning', 'ai'],
    'Cloud Computing': ['cloud', 'aws', 'azure', 'google cloud'],
    'Software Development': ['development', 'developer', 'vibe coder', 'programming', 'coding'],
    'AI Ethics': ['ethics', 'responsible ai'],
    'Project Management': ['project management', 'project manager', 'program director', 'scrum'],
    'Product Management': ['product manager', 'product owner'],
    'Education': ['educator', 'learning', 'teacher', 'training'],
    'Executive': ['executive', 'chief', 'officer', 'ceo', 'cto', 'cfo'],
    'Supply Chain': ['supply chain', 'logistics', 'inventory'],
    'Marketing': ['marketing', 'digital marketing', 'seo', 'social media'],
    'Sales': ['sales', 'business development', 'bd'],
    'Customer Service': ['customer service', 'support', 'helpdesk'],
    'Human Resources': ['human resources', 'hr', 'recruitment', 'talent'],
    'Research': ['researcher', 'scientist', 'r&d'],
    'Government': ['government', 'policy maker', 'public sector'],
    'Security': ['security', 'hacker', 'network', 'compliance', 'cybersecurity'],
    'Audio': ['audio', 'sound', 'music'],
    'General AI': [],
}

# ==================== BIGBLUEBUTTON CONFIGURATION ====================
BBB_API_URL = config('BBB_API_URL', default='https://learn.hosiacademy.com/bigbluebutton/api/')
BBB_SECRET = config('BBB_SECRET', default='')

# Frontend/Backend URLs for redirects
FRONTEND_URL = config('FRONTEND_URL', default='http://localhost:5000')
BACKEND_URL = config('BACKEND_URL', default='http://localhost:8000')

# ==================== SECURITY (PRODUCTION) ====================
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_SSL_REDIRECT = True
else:
    CORS_ALLOW_ALL_ORIGINS = True
    CORS_ALLOW_CREDENTIALS = True

# ==================== FILE UPLOAD & MEDIA ====================
FILE_UPLOAD_MAX_MEMORY_SIZE = 10485760  # 10MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 10485760

FACILITATOR_MEDIA_ROOT = MEDIA_ROOT / 'facilitators'
FACILITATOR_MEDIA_URL = MEDIA_URL + 'facilitators/'

# Create logs directory
log_dir = BASE_DIR / 'logs'
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

# ==================== ENVIRONMENT INFO ====================
ENVIRONMENT = config('ENVIRONMENT', default='development')

if DEBUG:
    print(f"\n{'='*60}")
    print(f"Environment: {ENVIRONMENT}")
    print(f"Debug: {DEBUG}")
    print(f"Facilitators Module: ENABLED")
    print(f"Auto Assignment: {FACILITATORS_CONFIG['AUTO_ASSIGNMENT_ENABLED']}")
    print(f"AICerts Sync: {AICERTS_CONFIG['ENABLE_AUTO_SYNC']}")
    print(f"Socket.io Enabled: {SOCKETIO_CONFIG['ENABLED']}")
    print(f"Socket.io Port: {SOCKETIO_CONFIG['PORT']}")
    print(f"{'='*60}\n")