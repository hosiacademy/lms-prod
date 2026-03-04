# LMS Production Environment — Agent Handoff Document

> Last updated: 2026-02-20
> Purpose: Context for the next agent to continue debugging and improving this deployment

---

## 1. What This Project Is

**Hosi Academy LMS** — a Learning Management System deployed at:
- **Primary domain**: `https://hosiacademy.africa` (and `www.hosiacademy.africa`)
- **Direct HTTPS access**: `https://154.66.211.3:7000` (frontend+API) and `https://154.66.211.3:7001` (API+socket only)
- **Admin panel**: `https://hosiacademy.africa/admin/`
- **Celery Flower monitor**: `http://154.66.211.3:7003`
- **Sentry (self-hosted)**: `http://154.66.211.3:9000`

**Stack**: Django (REST API) + Flutter Web (frontend) + PostgreSQL + Redis + Celery + Socket.IO + Nginx

---

## 2. Directory Structure

```
/home/tk/lms-prod/
├── backend/                    # Django project
│   ├── apps/                   # Django apps (see §4)
│   ├── lms_project/
│   │   ├── settings.py         # Main Django settings
│   │   └── urls.py             # Root URL routing
│   ├── gunicorn.conf.py        # Gunicorn settings (4 workers, 120s timeout)
│   ├── requirements.txt        # Python dependencies
│   └── .env                    # Environment variables (DO NOT COMMIT)
├── frontend/                   # Flutter web app
│   ├── lib/
│   │   └── src/core/
│   │       ├── config/
│   │       │   ├── environment.dart      # API/socket URL config (dart-define driven)
│   │       │   └── payment_config.dart   # Payment base URL = apiBaseUrl + /api/v1
│   │       └── api/
│   │           └── api_client.dart       # Main Dio HTTP client
│   ├── web/
│   │   └── index.html          # Flutter web shell (no Tailwind — clean)
│   └── build/web/              # Built output served by lms_frontend container
├── nginx/
│   ├── nginx.prod.conf         # Docker nginx config (ports 7000 + 7001)
│   └── ssl/
│       ├── fullchain.pem       # Let's Encrypt cert (expires 2026-05-21)
│       └── privkey.pem         # ECDSA P-256 private key (241 bytes — correct)
└── docker-compose.yml          # Base compose
    docker-compose.prod.yml     # Production overrides
```

---

## 3. Architecture: Request Flow

```
User Browser
    │
    ▼
[Host nginx — port 443 SSL]
/etc/nginx/sites-enabled/www.hosiacademy.africa
    │  proxy_pass https://154.66.211.3:7000   ← HTTPS (not HTTP!)
    │  proxy_ssl_verify off
    │  X-Forwarded-Proto: https
    ▼
[Docker nginx — lms_nginx — port 7000 SSL]
nginx/nginx.prod.conf
    │
    ├── /socket.io/  → lms_socketio:8001  (Socket.IO server)
    ├── /api/        → lms_backend:8000   (Django + Gunicorn)
    ├── /admin/      → lms_backend:8000   (Django admin)
    ├── /static/     → served directly from /app/staticfiles/ (Docker volume)
    ├── /media/      → served directly from /app/media/ (Docker volume)
    ├── /health/     → lms_backend:8000
    └── /            → lms_frontend:80   (Flutter web app served by nginx:alpine)

Port 7001 has same backend/socket routing but NO frontend catch-all.
```

**Key insight**: All traffic (including API calls) goes through port 7000. Flutter uses relative paths like `/api/v1/...` so everything is same-origin.

---

## 4. Django Apps & URL Prefixes

| App | URL Prefix |
|-----|-----------|
| masterclasses | `/api/v1/courses/masterclasses/` |
| aicerts_courses | `/api/v1/courses/` |
| learnerships | `/api/v1/learnerships/` |
| users | `/api/v1/users/` |
| users (auth) | `/api/v1/auth/` |
| payments | `/api/v1/payments/` |
| enrollments | `/api/v1/enrollments/` |
| facilitators | `/api/v1/facilitators/` |
| industry_based_training | `/api/v1/industry-training/` |
| learner_portal | `/api/v1/student-portal/` |
| frontend_manage | `/api/v1/frontend/` |
| localization | `/api/v1/localization/` |
| communication | `/api/v1/communication/` |
| Django admin | `/admin/` |

---

## 5. Running Containers

```
lms_nginx         — Docker nginx (ports 7000+7001 → host)
lms_frontend      — nginx:alpine serving Flutter web build/web/
lms_backend       — Django + Gunicorn (4 workers, gthread, 2 threads each)
lms_socketio      — Socket.IO ASGI server (uvicorn)
lms_db            — PostgreSQL (DB: hosiacademylms)
lms_redis         — Redis (broker + socket.io channel)
lms_celery_beat   — Celery beat scheduler
lms-prod-celery-1 — Celery worker
lms-prod-celery-2 — Celery worker
lms_flower        — Celery monitor (port 7003)
lms_sentry        — Self-hosted Sentry (port 9000)
```

Start all: `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d`

Force-recreate nginx (needed when nginx.prod.conf changes due to bind mount):
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --force-recreate nginx
```

---

## 6. Backend Environment Variables (`backend/.env`)

```
DJANGO_SETTINGS_MODULE=lms_project.settings
DB_NAME=hosiacademylms
DB_USER=postgres
DB_PASSWORD=MAZAtaka@45
DB_HOST=db
DB_PORT=5432
DB_CONN_MAX_AGE=600
POSTGRES_DB=hosiacademylms
POSTGRES_USER=postgres
POSTGRES_PASSWORD=MAZAtaka@45
ALLOWED_HOSTS=localhost,127.0.0.1,154.66.211.3,hosiacademy.com,www.hosiacademy.com,hosiacademy.africa,www.hosiacademy.africa
SECRET_KEY='k(Q8Eotn+2G!Nk71Pr0Cb+U*\BjxUHiQ8Q\H0T)3$_Stx\K5$5'
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0
SOCKETIO_ENABLED=True
SOCKETIO_HOST=socketio
SOCKETIO_PORT=8001
SOCKETIO_REDIS_URL=redis://redis:6379/1
```

Variables not yet set but likely needed (add to `.env` when configuring):
- `SENTRY_DSN` — currently empty, Sentry error tracking disabled
- `DEBUG=False` — already defaulted in compose, but can be explicit
- `ENVIRONMENT=production`
- `STRIPE_SECRET_KEY`, `PAYSTACK_SECRET_KEY`, `FLUTTERWAVE_SECRET_KEY` — payment gateways
- `TWILIO_*` — SMS credentials for OTP/notifications
- `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` — email backend

---

## 7. Flutter Web Build

The Flutter web app must be rebuilt whenever source code changes. Always build with these dart-defines:

```bash
cd /home/tk/lms-prod/frontend

# Fix permissions if needed (previous docker builds leave root-owned dirs):
sudo chown -R tk:tk .dart_tool/ build/ 2>/dev/null

flutter build web \
  --release \
  --dart-define=ENV=production \
  "--dart-define=API_BASE_URL=https://hosiacademy.africa" \
  "--dart-define=SOCKET_URL=https://hosiacademy.africa" \
  "--dart-define=FRONTEND_BASE_URL=https://hosiacademy.africa"

# Then restart the frontend container to serve the new build:
docker compose -f ../docker-compose.yml -f ../docker-compose.prod.yml \
  up -d --force-recreate frontend
```

**Flutter version**: 3.41.1 (stable), Dart 3.11.0
**Flutter location**: `/home/tk/flutter/bin/flutter`

### Key Flutter config files:
- `lib/src/core/config/environment.dart` — API/socket URLs driven by `--dart-define`. Production `apiBaseUrl` = `https://hosiacademy.africa`
- `lib/src/core/config/payment_config.dart` — `baseUrl = apiBaseUrl + /api/v1` (used for payment endpoints)
- `lib/src/core/api/api_client.dart` — Dio HTTP client using `Environment.apiBaseUrl`

---

## 8. SSL Certificates

- **Source**: Let's Encrypt via Certbot for `hosiacademy.africa`
- **Host nginx uses**: `/etc/letsencrypt/live/hosiacademy.africa/fullchain.pem` (managed by Certbot)
- **Docker nginx uses**: `/home/tk/lms-prod/nginx/ssl/fullchain.pem` (manually copied)
- **Expires**: 2026-05-21

When certificates renew, copy them to the Docker nginx ssl directory:
```bash
sudo cp --dereference /etc/letsencrypt/live/hosiacademy.africa/fullchain.pem /home/tk/lms-prod/nginx/ssl/
sudo cp --dereference /etc/letsencrypt/live/hosiacademy.africa/privkey.pem /home/tk/lms-prod/nginx/ssl/
docker compose -f /home/tk/lms-prod/docker-compose.yml -f /home/tk/lms-prod/docker-compose.prod.yml \
  up -d --force-recreate nginx
```

**Note**: `privkey.pem` is 241 bytes — this is correct (ECDSA P-256), not truncated.

---

## 9. Known Remaining Issues

### 9.1 `payment_config.dart` baseUrl missing `/v1` — PARTIALLY FIXED IN SOURCE
- **Status**: Fixed in source (`payment_config.dart` now has `baseUrl = apiBaseUrl + /api/v1`)
- **Action needed**: Rebuild Flutter web app (see §7) to deploy the fix
- **Affected**: `GET /api/payments/detect-location/` was hitting the wrong path

### 9.2 Hosi AI Career Architect — External Service Down
- **Error**: `GET https://hosi-ai-career-architect-510764236399.us-west1.run.app/index.tsx 404`
- **Cause**: A Google Cloud Run service hosting an AI career advisor is not running or misconfigured
- **Flutter files**:
  - `lib/src/presentation/pages/onboarding/widgets/onboarding_header.dart` (line 82)
  - `lib/src/presentation/widgets/ai/native_ai_assistant.dart` (line 50)
  - `lib/src/presentation/widgets/chat/ai_header_bubble.dart` (line 74)
- **Action needed**: Either deploy the Cloud Run service properly, or update the iframe URL to a working alternative

### 9.3 Tailwind CDN Warning in Console
- **Error**: `cdn.tailwindcss.com should not be used in production`
- **Cause**: The Cloud Run AI service's HTML uses Tailwind CDN — not the Flutter app itself
- **Action needed**: Fix when fixing the Cloud Run service (issue 9.2)

### 9.4 Service Worker Slow Load Warning
- **Error**: `prepareServiceWorker took more than 4000ms to resolve`
- **Cause**: `main.dart.js` is large (~several MB); on first load the service worker caches everything
- **Non-fatal**: Flutter says "Moving on" — app loads normally after this
- **Action if needed**: Enable Flutter web tree-shaking, split app, or use `--wasm` build target (requires fixing wasm-incompatible packages first)

### 9.5 No Django Superuser Created
- **Cause**: Database was wiped and recreated fresh during debugging
- **Action needed**: Create a superuser to access `/admin/`:
  ```bash
  docker exec -it lms_backend python manage.py createsuperuser
  ```

### 9.6 Sentry DSN Not Configured
- **Status**: Sentry self-hosted is running at `http://154.66.211.3:9000`
- **Action needed**:
  1. Set up a project in Sentry UI
  2. Get DSN
  3. Add `SENTRY_DSN=<dsn>` to `backend/.env`
  4. Restart backend: `docker compose ... restart backend`

### 9.7 Payment Gateway Credentials Missing
- **Status**: No payment provider keys in `.env`
- **Action needed**: Add real keys for Paystack, Flutterwave, M-Pesa etc. to `backend/.env`

---

## 10. Common Operations

### Check logs
```bash
docker logs lms_backend --tail=50 -f
docker logs lms_nginx --tail=50
docker logs lms_socketio --tail=50 -f
```

### Run Django management commands
```bash
docker exec -it lms_backend python manage.py <command>
docker exec -it lms_backend python manage.py shell
docker exec -it lms_backend python manage.py collectstatic --noinput
docker exec -it lms_backend python manage.py migrate
```

### Restart a single service
```bash
docker compose -f /home/tk/lms-prod/docker-compose.yml -f /home/tk/lms-prod/docker-compose.prod.yml restart backend
```

### Reload host nginx (after editing /etc/nginx/sites-enabled/www.hosiacademy.africa)
```bash
sudo nginx -t && sudo systemctl reload nginx
```

### Test endpoints
```bash
curl -sk -o /dev/null -w "%{http_code}" https://hosiacademy.africa/
curl -sk https://hosiacademy.africa/api/v1/courses/
curl -sk https://hosiacademy.africa/api/v1/payments/detect-location/
```

---

## 11. What Was Fixed in This Session (2026-02-20)

A full debugging session brought the system from a completely broken state to working:

1. **DB password mismatch** — `backend/.env` had wrong password
2. **Migration conflicts** — Multiple apps had duplicate `0002_initial.py` migrations; deleted redundant ones for: `communication`, `payments`, `facilitators`, `frontend_manage`, `notifications`, `learnerships`
3. **Missing packages** — Added `gunicorn`, `uvicorn`, `python-socketio`, `python-engineio` to `requirements.txt`
4. **Gunicorn workers** — Reduced from 65 workers (cpu*2+1) to 4; increased timeout from 30s to 120s
5. **SSL certificates** — Copied Let's Encrypt certs to `nginx/ssl/` (were missing)
6. **ALLOWED_HOSTS** — Added `hosiacademy.africa` and `www.hosiacademy.africa`
7. **Django settings** — Fixed `ENVIRONMENT` scope (was used before defined), added `SECURE_PROXY_SSL_HEADER`, `CSRF_TRUSTED_ORIGINS`, updated `CORS_ALLOWED_ORIGINS`, changed `X_FRAME_OPTIONS` to `SAMEORIGIN`
8. **socket_server.py** — Fixed `settings.FRONTEND_URL` → `settings.SOCKETIO_FRONTEND_URL`
9. **nginx frontend upstream** — Fixed `frontend:7000` → `frontend:80`
10. **nginx port 7000 routing** — Added API/admin/socket/static/media routing (was frontend-only)
11. **Static files** — Changed from proxy-to-Django to serve directly from Docker volume (`alias /app/staticfiles/`)
12. **Host nginx 400 errors** — Changed `proxy_pass http://` → `proxy_pass https://` + `proxy_ssl_verify off`
13. **Rate limiting 503s** — Increased burst from 10 to 50 for Flutter asset loading
14. **Flutter build env** — Rebuilt with `--dart-define=ENV=production`, `API_BASE_URL=https://hosiacademy.africa`
15. **Favicon redirect** — Fixed from `/static/favicon.png` → `/favicon.png`
16. **`payment_config.dart`** — Fixed `baseUrl` to include `/v1` (source fixed, needs rebuild to deploy)
