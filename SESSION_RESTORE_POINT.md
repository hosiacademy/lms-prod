# LMS Development Session Restore Point

**Session Date**: 2026-03-03  
**Last Updated**: 2026-03-03 09:45 UTC  
**Status**: PARTIAL COMPLETION - AICERTS IMAGE PROXY CRITICAL ISSUE

---

## 🎯 Session Objectives & Outcomes

### ✅ COMPLETED: Onboarding Page SVG Pathway Assets

**Objective**: Add custom SVG image assets for enrollment pathways on onboarding page

**Implementation**:
1. Created 4 custom SVG pathway images in `frontend/assets/images/pathways/`:
   - `corporate_training.svg` - Corporate training with building icon (Hosi colors #F79150, #8C4928)
   - `custom_selection.svg` - Course catalog grid with shopping cart overlay
   - `industry_training.svg` - Industry-specific training with gear icon (blue #1E88E5)
   - `masterclasses.svg` - Graduation cap, certificate, and sparkles

2. Updated `learning_pathways_compact.dart`:
   - Added `flutter_svg` import
   - Modified pathway cards to display 80x80 SVG images
   - **Learnerships** intentionally uses icon-only (no SVG) as per requirements
   - Enhanced card styling with shadows, better spacing, centered text

3. Updated `pubspec.yaml`:
   - Added `assets/images/pathways/` directory
   - Registered all 4 SVG files explicitly

4. Built and deployed:
   - Flutter web build completed at 09:33
   - Files copied to frontend container via `docker cp`
   - Nginx reloaded in container

**Files Modified**:
```
frontend/assets/images/pathways/corporate_training.svg (NEW - 1926 bytes)
frontend/assets/images/pathways/custom_selection.svg (NEW - 3111 bytes)
frontend/assets/images/pathways/industry_training.svg (NEW - 2626 bytes)
frontend/assets/images/pathways/masterclasses.svg (NEW - 2020 bytes)
frontend/lib/src/presentation/pages/onboarding/widgets/sections/learning_pathways_compact.dart
frontend/pubspec.yaml
```

**Verification**:
```bash
# All SVGs accessible via domain
curl -sk https://hosiacademy.africa/assets/assets/images/pathways/corporate_training.svg
curl -sk https://hosiacademy.africa/assets/assets/images/pathways/custom_selection.svg
curl -sk https://hosiacademy.africa/assets/assets/images/pathways/industry_training.svg
curl -sk https://hosiacademy.africa/assets/assets/images/pathways/masterclasses.svg
```

**View at**: https://hosiacademy.africa/ (scroll to "Explore Training Pathways" section)

---

### ✅ COMPLETED: Environment Documentation

**Created `qwen.md`** - Comprehensive environment reference document including:
- Quick reference table (services, URLs, ports)
- Tech stack overview
- Directory structure
- Common commands (Docker, Flutter, Django)
- Running containers list
- Key configuration files
- **AICERTS API Integration section** with:
  - API surfaces (SSO + Course Data)
  - HMAC-SHA256 authentication
  - Integration flow diagram
  - All key endpoints with examples
  - Backend/Flutter implementation details
  - Course asset URLs
  - Known course IDs (14800, 14801, 14802)
  - Error handling reference
  - Testing commands

**Location**: `/home/tk/lms-prod/qwen.md`

---

### ❌ CRITICAL ISSUE: AICERTS Course Images Not Loading

**Problem**: AICERTS course images are not displaying on the onboarding page

**Symptoms**:
- AICERTS courses section loads but images show placeholder/broken
- Image proxy endpoint returns 404
- CORS issues when fetching directly from aicerts.ai

**Debug Steps Taken**:

1. **Confirmed endpoint exists**:
   ```bash
   grep -n 'proxy' /home/tk/lms-prod/backend/apps/masterclasses/urls.py
   # Line 11: path('proxy/image/', views.proxy_aicerts_image, name='proxy-image')
   
   grep -n 'proxy_aicerts_image' /home/tk/lms-prod/backend/apps/masterclasses/views.py
   # Line 118: def proxy_aicerts_image(request):
   ```

2. **Tested endpoint**:
   ```bash
   # Returns 404
   curl -s -o /dev/null -w '%{http_code}' \
     'http://localhost:8000/api/v1/courses/masterclasses/proxy/image/?url=https%3A%2F%2Fwww.aicerts.ai%2F...'
   # Result: 404
   ```

3. **Checked URL routing**:
   ```bash
   grep -n 'urlpatterns\|masterclasses' /home/tk/lms-prod/backend/lms_project/urls.py
   # Line 12: path('api/v1/courses/masterclasses/', include('apps.masterclasses.urls')),
   ```

4. **Verified container environment**:
   ```bash
   docker exec lms-prod-backend-1 python3 -c "import os; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings'); import django; django.setup(); from django.urls import reverse; print(reverse('proxy-image'))"
   # Error: Module not found / settings issue
   ```

**Root Cause Analysis**:
The proxy endpoint exists in the code but is not accessible. Possible causes:
1. **URL not properly included** in masterclasses/urls.py urlpatterns
2. **Nginx routing issue** - `/api/v1/courses/masterclasses/` location block may not proxy correctly
3. **Django app not loaded** - masterclasses app may not be in INSTALLED_APPS
4. **View function error** - proxy_aicerts_image may have import errors or missing dependencies

**Code Investigation Needed**:
```bash
# Check full masterclasses urls.py
cat /home/tk/lms-prod/backend/apps/masterclasses/urls.py

# Check if proxy view is properly imported
grep -A 5 -B 5 'proxy' /home/tk/lms-prod/backend/apps/masterclasses/urls.py

# Check backend logs for the request
docker logs lms-prod-backend-1 --tail=100 | grep -i proxy

# Test from inside backend container
docker exec -it lms-prod-backend-1 python3 manage.py show_urls | grep proxy
```

**Next Agent Action Required**:
1. Read `/home/tk/lms-prod/backend/apps/masterclasses/views.py` lines 118-160 (proxy_aicerts_image function)
2. Read `/home/tk/lms-prod/backend/apps/masterclasses/urls.py` full file
3. Check if URL pattern is correctly formatted
4. Test endpoint from inside backend container using Django test client
5. Check nginx config for `/api/v1/courses/masterclasses/` location block
6. Review backend logs for any import errors or exceptions

**Related Files**:
- `backend/apps/masterclasses/views.py` (lines 118-160)
- `backend/apps/masterclasses/urls.py`
- `backend/lms_project/urls.py` (line 12)
- `frontend/lib/src/data/models/course.dart` (image URL proxy logic)
- `nginx/nginx.prod.conf` (location blocks)

---

### ❌ BLOCKED: Africa Map Contacts Implementation

**Status**: BLOCKED - Implementation lost in Feb 28 scp overwrite incident

**Requirement**:
- Interactive Africa map in footer with clickable regions
- Contacts dialog on region tap showing local office details
- Was working before scp overwrite on Feb 28

**Recovery Action**:
Search Claude debug logs for pre-Feb 28 implementation:
```bash
grep -C 10 "AfricaContacts\|footer_africa_map\|africa_contacts" \
  /root/.claude/debug/*.txt 2>/dev/null | \
  grep -B 20 -A 20 "2026-02-27\|2026-02-26" | \
  head -500
```

**Files to Recover**:
- `frontend/lib/src/presentation/widgets/footer/footer_africa_map.dart`
- `frontend/lib/src/presentation/widgets/contacts/africa_contacts_dialog.dart`
- Backend contacts API in `apps/communication/views.py`

---

### ❌ IN PROGRESS: BBB Integration - Instructor Portal

**Status**: NOT STARTED - Deferred to next session

**Requirement**:
1. Create instructor profile for Takawira Mazando (Learnership Instructor)
2. Enable BBB session scheduling for specific course + module
3. Remove dummy data from instructor portal
4. Create 5 test student accounts for demonstration

**Implementation Plan**: Documented in `progress.md`

---

## 🖼️ Current State: AICERTS Image Handling

### How Images Should Work

**Flow**:
```
Flutter App → Backend API → AICERTS Course Data
    ↓
Image URL in response → If aicerts.ai domain → Proxy through backend
    ↓
frontend/lib/src/data/models/course.dart constructs proxy URL:
  ${Environment.apiBaseUrl}/api/v1/courses/masterclasses/proxy/image/?url=<encoded_aicerts_url>
```

**Code in `course.dart`** (lines 95-110):
```dart
// Auto-proxy AICerts images to avoid CORS issues
String? proxiedImageUrl = _fixLocalhost(json['feature_image_url'] as String?);
if (proxiedImageUrl != null &&
    (proxiedImageUrl.contains('aicerts.ai') ||
        proxiedImageUrl.contains('wp-content/uploads'))) {
  if (!proxiedImageUrl.contains('proxy/image')) {
    final absoluteUrl = proxiedImageUrl.startsWith('http')
        ? proxiedImageUrl
        : 'https://www.aicerts.ai${proxiedImageUrl.startsWith('/') ? '' : '/'}$proxiedImageUrl';

    proxiedImageUrl =
        '${Environment.apiBaseUrl}/api/v1/courses/masterclasses/proxy/image/?url=${Uri.encodeComponent(absoluteUrl)}';
    if (absoluteUrl.toLowerCase().endsWith('.svg')) {
      proxiedImageUrl += '&format=png';
    }
  }
}
```

**Backend Proxy View** (`apps/masterclasses/views.py`):
```python
def proxy_aicerts_image(request):
    # Fetches image from AICERTS and returns with proper CORS headers
    # Implementation details in lines 118-160
```

### Current Issue

The proxy endpoint is returning 404, which means:
1. Either the URL pattern is not matched
2. Or the view function has an error
3. Or nginx is not routing the request to backend

### Alternative Solutions to Consider

**Option 1: Fix the existing proxy endpoint** (preferred)
- Debug why `/api/v1/courses/masterclasses/proxy/image/` returns 404
- Check URL patterns, nginx config, view imports

**Option 2: Use a different proxy path**
- Create new endpoint at `/api/v1/courses/proxy-image/` (simpler path)
- Update `course.dart` to use new path

**Option 3: Backend serves AICERTS images directly**
- Download and cache AICERTS images on backend
- Serve from `/static/aicerts-images/<course_id>.jpg`
- Requires periodic sync job

**Option 4: Configure CORS on AICERTS side**
- Contact AICERTS team to add CORS headers for `hosiacademy.africa`
- Allows direct browser fetch without proxy
- Depends on external team cooperation

---

## 📋 System State

### Running Containers (as of 09:45)
```
lms-prod-frontend-1   — Port 7000 (Flutter web, nginx:alpine) ✅ UPDATED
lms-prod-backend-1    — Port 7001 (Django + Gunicorn)
lms_nginx             — Ports 7004 (HTTP), 7005 (HTTPS) — Host proxy
lms_socketio          — Port 7002 (Socket.IO)
lms_db                — PostgreSQL (healthy)
lms_redis             — Redis (healthy)
lms-prod-celery-1/2   — Celery workers
lms_celery_beat       — Celery beat scheduler
lms_flower            — Port 7003 (Celery monitor)
lms_sentry            — Port 9000 (Sentry monitoring)
```

### Recent Changes
- **09:33** - Flutter web build completed
- **09:37** - Frontend container recreated
- **09:39** - New build copied to container, nginx reloaded
- **09:40** - SVG files verified accessible via HTTPS

### Environment Variables
```bash
# Backend (.env)
DJANGO_SETTINGS_MODULE=lms_project.settings
DB_NAME=hosiacademylms
DB_USER=postgres
DB_PASSWORD=MAZAtaka@45
DB_HOST=db
ALLOWED_HOSTS=localhost,127.0.0.1,154.66.211.3,hosiacademy.com,www.hosiacademy.com,hosiacademy.africa,www.hosiacademy.africa

# AICERTS (needed for integration)
AICERTS_WSTOKEN=<not set>
AICERTS_SECRET_KEY=<not set>
AICERTS_PARTNER_ID=<not set>
```

---

## 🚨 Critical Issues for Next Agent

### Priority 1: Fix AICERTS Image Proxy (BLOCKING)

**Symptom**: Course images not loading, proxy returns 404

**Debug Checklist**:
```bash
# 1. Check masterclasses urls.py structure
cat /home/tk/lms-prod/backend/apps/masterclasses/urls.py

# 2. Verify proxy URL pattern is in urlpatterns
grep -A 2 -B 2 'proxy/image' /home/tk/lms-prod/backend/apps/masterclasses/urls.py

# 3. Check if masterclasses app is in INSTALLED_APPS
docker exec lms-prod-backend-1 grep -i masterclasses /app/lms_project/settings.py

# 4. Test endpoint from inside backend container
docker exec -it lms-prod-backend-1 python3 << 'EOF'
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
import django
django.setup()
from django.test import Client
client = Client()
response = client.get('/api/v1/courses/masterclasses/proxy/image/?url=https://www.aicerts.ai/test.png')
print(f"Status: {response.status_code}")
print(f"Content: {response.content[:200]}")
EOF

# 5. Check backend logs for the request
docker logs lms-prod-backend-1 --tail=200 | grep -i "proxy\|masterclasses"

# 6. Check nginx routing for masterclasses
grep -A 10 'masterclasses' /home/tk/lms-prod/nginx/nginx.prod.conf
```

**Expected Fix**:
- Likely a URL pattern mismatch or missing import
- May need to add `/proxy/image/` to urlpatterns explicitly
- Or fix nginx location block to route to backend correctly

---

### Priority 2: Africa Map Contacts Recovery

**Action**: Search Claude debug logs for pre-Feb 28 code
```bash
# Search for Africa map implementation
grep -r "AfricaContacts\|footer_africa_map" /root/.claude/debug/ 2>/dev/null | \
  head -100 > /tmp/africa_map_recovery.txt

# Look for dates before Feb 28
grep -B 50 "2026-02-27" /tmp/africa_map_recovery.txt
```

---

### Priority 3: BBB Instructor Portal

**Status**: Not started, full implementation needed

**Starting Point**: Review `backend/apps/bbb_integration/` directory structure

---

## 📝 Key Commands for Next Agent

### Debug AICERTS Image Proxy
```bash
# Test proxy endpoint directly
curl -v "http://localhost:8000/api/v1/courses/masterclasses/proxy/image/?url=https://www.aicerts.ai/test.png"

# Check Django URL resolution
docker exec -it lms-prod-backend-1 python3 manage.py show_urls 2>/dev/null | grep proxy

# View backend logs in real-time
docker logs -f lms-prod-backend-1 --tail=50

# Check if view function has errors
docker exec -it lms-prod-backend-1 python3 -c "
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()
from apps.masterclasses.views import proxy_aicerts_image
print('View imported successfully')
print(proxy_aicerts_image)
"
```

### Deploy Frontend Changes
```bash
# Build Flutter web
cd /home/tk/lms-prod/frontend
/home/tk/flutter/bin/flutter build web --release

# Copy to container
docker cp build/web/. lms-prod-frontend-1:/usr/share/nginx/html/

# Reload nginx
docker exec lms-prod-frontend-1 nginx -s reload

# OR force-recreate container
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --force-recreate frontend
```

### Check Current Deployment
```bash
# Verify SVG files in container
docker exec lms-prod-frontend-1 ls -la /usr/share/nginx/html/assets/assets/images/pathways/

# Test accessibility
curl -sk https://hosiacademy.africa/assets/assets/images/pathways/corporate_training.svg

# Check frontend logs
docker logs lms-prod-frontend-1 --tail=50
```

---

## 📚 Reference Documentation

- `/home/tk/lms-prod/qwen.md` — Environment overview + AICERTS API docs
- `/home/tk/lms-prod/progress.md` — Task tracking
- `/home/tk/lms-prod/AGENT.md` — Detailed architecture & known issues
- `/home/tk/lms-prod/docs/AICERTS_PARTNER_API_DOCUMENTATION.md` — Full AICERTS API spec
- `/home/tk/lms-prod/backend/STUDENT_AICERTS_ACCESS_GUIDE.md` — Student access workflow

---

## ⚠️ Important Warnings

1. **DO NOT use `scp` for overwrites** without backup — caused Feb 28 data loss
2. **Always commit to git** before major changes
3. **Preserve session logs** in `/root/.claude/debug/` — critical for recovery
4. **SSL cert is for domain only** — https://154.66.211.3:7000/ will show SSL errors (expected)
5. **AICERTS credentials not set** — `AICERTS_WSTOKEN`, `AICERTS_SECRET_KEY`, `AICERTS_PARTNER_ID` missing from `.env`

---

## ✅ Quick Status Summary

| Task | Status | Notes |
|------|--------|-------|
| SVG Pathway Assets | ✅ DONE | Deployed, visible at hosiacademy.africa |
| Environment Docs | ✅ DONE | qwen.md created with AICERTS API section |
| AICERTS Image Proxy | ❌ BLOCKING | 404 error, needs debugging |
| Africa Map Contacts | ❌ BLOCKED | Lost in scp overwrite, need log recovery |
| BBB Instructor Portal | ⏳ PENDING | Not started |
| AICERTS Credentials | ⚠️ MISSING | Need to add to backend .env |

---

**Next Agent**: Start with Priority 1 (AICERTS image proxy debug). The code exists but returns 404. Follow the debug checklist above.
