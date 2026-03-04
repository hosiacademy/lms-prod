# Qwen Context — LMS Production Environment

**Repository**: `/home/tk/lms-prod` (Main Production Repo)  
**Project**: Hosi Academy LMS (Learning Management System)  
**Domain**: https://hosiacademy.africa  
**Last Updated**: 2026-03-03

---

## Quick Reference

| Service | URL / Port |
|---------|-----------|
| Frontend + API | https://hosiacademy.africa (port 7000) |
| API Only | https://154.66.211.3:7001 |
| Admin Panel | https://hosiacademy.africa/admin/ |
| Celery Flower | http://154.66.211.3:7003 |
| Sentry | http://154.66.211.3:9000 |

---

## Tech Stack

- **Backend**: Django + DRF (Gunicorn, 4 workers)
- **Frontend**: Flutter Web (release build)
- **Database**: PostgreSQL (`hosiacademylms`)
- **Cache/Broker**: Redis
- **Async Tasks**: Celery + Celery Beat
- **Realtime**: Socket.IO (ASGI/uvicorn)
- **Web Server**: Nginx (host + Docker)
- **Monitoring**: Sentry (self-hosted), Flower
- **SSL**: Let's Encrypt (expires 2026-05-21)

---

## Directory Structure

```
/home/tk/lms-prod/          # ← You are here (MAIN REPO)
├── backend/                # Django project
│   ├── apps/               # Django apps
│   ├── lms_project/        # Django settings & URLs
│   ├── gunicorn.conf.py
│   ├── requirements.txt
│   └── .env                # Environment variables
├── frontend/               # Flutter web source
│   ├── lib/
│   ├── web/
│   └── build/web/          # Built output
├── nginx/
│   ├── nginx.prod.conf
│   └── ssl/                # SSL certificates
├── docker-compose.yml      # Base compose
├── docker-compose.prod.yml # Production overrides
├── scripts/                # Deployment & utility scripts
└── docs/                   # Documentation
```

---

## Common Commands

### Start/Restart Services
```bash
# Start all services
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Restart single service
docker compose -f docker-compose.yml -f docker-compose.prod.yml restart backend

# Force-recreate nginx (after config changes)
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --force-recreate nginx
```

### View Logs
```bash
docker logs lms_backend --tail=50 -f
docker logs lms_nginx --tail=50
docker logs lms_socketio --tail=50 -f
```

### Django Commands
```bash
docker exec -it lms_backend python manage.py <command>
docker exec -it lms_backend python manage.py shell
docker exec -it lms_backend python manage.py createsuperuser
```

### Flutter Build
```bash
cd frontend
flutter build web --release \
  --dart-define=ENV=production \
  "--dart-define=API_BASE_URL=https://hosiacademy.africa" \
  "--dart-define=SOCKET_URL=https://hosiacademy.africa"

docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --force-recreate frontend
```

---

## Running Containers

| Container | Purpose |
|-----------|---------|
| `lms_nginx` | Nginx reverse proxy (ports 7000, 7001) |
| `lms_frontend` | Flutter web static server |
| `lms_backend` | Django + Gunicorn |
| `lms_socketio` | Socket.IO ASGI server |
| `lms_db` | PostgreSQL |
| `lms_redis` | Redis broker |
| `lms_celery_beat` | Task scheduler |
| `lms-prod-celery-*` | Celery workers |
| `lms_flower` | Celery monitor |
| `lms_sentry` | Sentry monitoring |

---

## Key Configuration Files

| File | Purpose |
|------|---------|
| `backend/.env` | Django env vars (DB, secrets, allowed hosts) |
| `backend/lms_project/settings.py` | Django settings |
| `nginx/nginx.prod.conf` | Docker nginx config |
| `docker-compose.prod.yml` | Production overrides |
| `frontend/lib/src/core/config/environment.dart` | Flutter API/socket URLs |

---

## Related Documentation

- `AGENT.md` — Detailed agent handoff document with architecture diagrams and known issues
- `README.md` — Project readme
- `DEPLOYMENT_GUIDE.md` — Deployment procedures
- `docs/` — Additional documentation

---

## Notes for Qwen

- This is the **production** environment — verify changes before applying
- SSL certs in `nginx/ssl/` must be manually copied from `/etc/letsencrypt/` when renewed
- Flutter builds require `--dart-define` flags for production URLs
- Backend `.env` contains sensitive credentials — do not expose
- See `AGENT.md` for comprehensive architecture details and outstanding issues

---

## AICERTS API Integration

### Overview

Hosi Academy integrates with **AICERTS** (AI certification partner) via SSO and enrollment synchronization. Students access AICERTS courses directly from the Hosi Academy portal without separate login credentials.

### API Surfaces

| Surface | Purpose | Base URL |
|---------|---------|----------|
| **LMS SSO API** | User management, enrollment, authentication | `https://learn.aicerts.io/webservice/rest/server.php` |
| **Course Data API** | Course catalog, metadata, assets | `https://www.aicerts.ai/wp-json/aicerts-api/v1` |

### Authentication

All SSO API calls require HMAC-SHA256 signatures:

```python
import hmac, hashlib, time

secret = 'your_secret_key'
email = 'user@example.com'
timestamp = int(time.time())
data = f"{email}:{timestamp}"
signature = hmac.new(secret.encode(), data.encode(), hashlib.sha256).hexdigest()
```

**Credentials** (stored in `backend/.env`):
- `AICERTS_WSTOKEN` — Partner API token
- `AICERTS_SECRET_KEY` — Partner secret for HMAC signing
- `AICERTS_PARTNER_ID` — Unique partner integer ID

### Integration Flow

```
1. Create User → POST core_user_create_users → returns aicerts_user_id
2. Enroll User → POST enrol_manual_enrol_users → confirms enrollment
3. SSO Login  → GET authenticate_user → auto-logs in, redirects to course
```

### Key Endpoints

#### 1. Create User
```
POST https://learn.aicerts.io/webservice/rest/server.php
  ?wstoken={wstoken}
  &wsfunction=core_user_create_users
  &moodlewsrestformat=json
  &users[0][firstname]=Jane
  &users[0][lastname]=Doe
  &users[0][email]=jane@example.com
  &users[0][username]=jane@example.com
  &users[0][partner_id]={partner_id}
  &users[0][source]=sso
  &timestamp={timestamp}
  &signature={hmac_sha256}
```

#### 2. Enroll User
```
POST https://learn.aicerts.io/webservice/rest/server.php
  ?wsfunction=enrol_manual_enrol_users
  &enrolments[0][roleid]=5
  &enrolments[0][userid]={aicerts_user_id}
  &enrolments[0][courseid]={course_id}
  &enrolments[0][enrollmentsourcefrom]=hosi-academy
  &timestamp={timestamp}
  &signature={hmac_sha256}
```

#### 3. SSO Authentication (Browser Redirect)
```
GET https://learn.aicerts.io/webservice/rest/server.php
  ?wsfunction=local_myauthplugin_authenticate_user
  &username={user_email}
  &courseid={course_id}
  &timestamp={timestamp}
  &signature={hmac_sha256}
```

#### 4. List Courses
```
GET https://www.aicerts.ai/wp-json/aicerts-api/v1/courses?page=1&per_page=100
```

#### 5. Get Course Details
```
GET https://www.aicerts.ai/wp-json/aicerts-api/v1/course/{id}
```

### Backend Implementation

**Models:**
- `apps/aicerts_courses/models.py` — Course catalog sync
- `apps/aicerts_integration/models.py` — `AICertsEnrollment` tracking

**Services:**
- `apps/aicerts_integration/services.py` — `EnrollmentSyncService.enroll_user_in_course()`
- `apps/aicerts_integration/sso.py` — `SSOService.create_user()`, `generate_sso_url()`

**Management Commands:**
- `backfill_aicerts_enrollments` — Sync past enrollments to AICERTS

### Frontend Implementation

**Flutter Files:**
- `lib/src/core/api/aicerts_api_client.dart` — Direct API client (course catalog, test users)
- `lib/src/core/services/aicerts_service.dart` — Business logic, course matching, caching
- `lib/src/core/config/aicerts_config.dart` — Configuration constants
- `lib/src/data/models/aicerts_enrollment.dart` — Enrollment model

**Key Features:**
- Course catalog fetch with 1-hour cache
- Smart course matching by name/keywords
- Test student/instructor account creation (for QA)

### Course Asset URLs

| Asset | API Field | Example |
|-------|-----------|---------|
| Certificate badge | `certificate_badge_url` | `https://cdn.aicerts.ai/badges/ai-foundations.png` |
| Course hero image | `feature_image_url` | `https://cdn.aicerts.ai/images/ai-foundations.png` |
| AI tool logo | `ai_tools[].tool_image` | `https://cdn.aicerts.ai/tools/tensorflow.png` |

### Known Course IDs (Production)

| Course | External ID |
|--------|-------------|
| AI Foundation | 14800 |
| AI Professional | 14801 |
| AI Specialist | 14802 |

### Error Handling

| Error | Cause | Resolution |
|-------|-------|------------|
| `Invalid Token` | Bad `wstoken` | Verify with AICERTS support |
| `Authentication Failed` | Invalid/expired signature | Regenerate timestamp + signature |
| `User Not Found` | Email not in AICERTS | Run Create User first |
| `Course Not Found` | Invalid course ID | Verify ID from Course Data API |
| CORS errors | Missing CORS headers | AICERTS must allow `hosi.africa` domain |

### Testing

**Create test student:**
```bash
curl -X POST https://www.aicerts.ai/wp-json/aicerts-api/v1/test-users/student \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","first_name":"Test","last_name":"User","source":"hosi_africa"}'
```

**Health check:**
```bash
curl https://www.aicerts.ai/wp-json/aicerts-api/v1/courses?limit=1
```

### Documentation References

- `docs/AICERTS_PARTNER_API_DOCUMENTATION.md` — Full API spec with PHP/Python examples
- `backend/STUDENT_AICERTS_ACCESS_GUIDE.md` — Student registration workflow
- `backend/test_aicerts_integration.py` — Integration test suite
