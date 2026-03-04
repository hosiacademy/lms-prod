# LMS Development Progress Tracker

**Last Updated**: 2026-03-03 09:45 UTC  
**Status**: PARTIAL COMPLETION - AICERTS IMAGE PROXY CRITICAL ISSUE

---

## 🚨 CRITICAL ISSUE: AICERTS Course Images Not Loading

**Problem**: AICERTS course images are not displaying on the onboarding page

**Symptom**: Image proxy endpoint returns 404
```
GET /api/v1/courses/masterclasses/proxy/image/?url=<aicerts_image_url> → 404
```

**Status**:
- ✅ Endpoint exists: `apps/masterclasses/urls.py` line 11
- ✅ View exists: `apps/masterclasses/views.py` line 118
- ❌ URL not resolving — returns 404

**Debug Steps Taken**:
1. Confirmed URL pattern in masterclasses/urls.py
2. Confirmed masterclasses included in root urls at line 12
3. Direct curl to backend returns 404
4. SVG pathway images deployed successfully (unrelated to AICERTS course images)

**Next Steps**:
- [ ] Read full `apps/masterclasses/views.py` lines 118-160
- [ ] Check `apps/masterclasses/urls.py` urlpatterns structure
- [ ] Test endpoint from inside backend container using Django test client
- [ ] Check nginx config for `/api/v1/courses/masterclasses/` location block
- [ ] Review backend logs for import errors or exceptions

**See**: `SESSION_RESTORE_POINT.md` for full debug checklist

---

## Current Session Objectives

### 1. Africa Map Contacts Implementation ❌ NOT IMPLEMENTED
**Status**: Pending proper implementation from pre-scp-overwrite session logs

**Requirement**:
- Interactive Africa map in footer with clickable regions
- Contacts dialog on region tap showing local office details
- Implementation details lost in Feb 28 scp overwrite incident
- **Action**: Research session logs from `/root/.claude/debug/*.txt` dated before Feb 28, 2026

**Files to Check**:
- `frontend/lib/src/presentation/widgets/footer/footer_africa_map.dart`
- `frontend/lib/src/presentation/widgets/contacts/africa_contacts_dialog.dart`
- Backend: `apps/communication/views.py` (contacts API)

---

### 2. BBB Integration - Instructor Portal ❌ CRITICAL FIX NEEDED

**Current Issue**:
- Instructor portal has dummy data
- Instructors cannot schedule live sessions for specific courses/modules
- No BBB integration for actual live session creation

**Requirements**:
1. **Instructor Profile**: Create profile for **Takawira Mazando** (Learnership Instructor across all learnerships)
2. **Course-Module Scheduling**: Instructor must schedule BBB sessions for:
   - Specific course
   - Specific course module
3. **BBB Functionality**:
   - Schedule live sessions
   - Start sessions at any time
   - Students can join scheduled sessions
4. **Test Data**: Create 5 student accounts enrolled in one learnership to demonstrate

**Implementation Plan**:

#### Phase 1: Backend Models & API
- [ ] Review `apps/bbb_integration/models.py`
- [ ] Add `BBBSession` model with course/module FK
- [ ] Create serializer for session scheduling
- [ ] API endpoints:
  - `POST /api/v1/bbb/sessions/` — Schedule session
  - `GET /api/v1/bbb/sessions/` — List sessions (instructor/student views)
  - `POST /api/v1/bbb/sessions/{id}/start/` — Start session
  - `POST /api/v1/bbb/sessions/{id}/join/` — Join session (student)

#### Phase 2: Instructor Profile
- [ ] Create User: Takawira Mazando
  - Email: `takawira@hosiacademy.africa` (or similar)
  - Role: Instructor (learnership)
  - Assign to all learnerships
- [ ] Instructor dashboard view
- [ ] Remove all dummy data from instructor portal

#### Phase 3: Frontend Implementation
- [ ] Instructor scheduling UI (course + module selection)
- [ ] Session list view (upcoming/past)
- [ ] Start/Join session buttons
- [ ] Student view: enrolled course sessions

#### Phase 4: Test Data
- [ ] Create 5 student accounts
- [ ] Enroll in same learnership (e.g., "AI Foundations")
- [ ] Schedule test BBB session
- [ ] Verify instructor can start, students can join

**Files to Modify**:
- Backend: `apps/bbb_integration/` (models, views, serializers, urls)
- Frontend: `lib/src/presentation/pages/instructor/` (create new)
- Frontend: `lib/src/core/api/bbb_api_client.dart` (create)

---

### 3. AICERTS Image Proxy ❌ 404 ERROR

**Issue**: Image proxy endpoint returning 404
```
GET /api/v1/courses/masterclasses/proxy/image/?url=<aicerts_image_url> → 404
```

**Status**:
- Endpoint exists: `apps/masterclasses/urls.py` line 11
- View exists: `apps/masterclasses/views.py` line 118
- **Problem**: URL not resolving — possible routing issue in `lms_project/urls.py`

**Debug Steps Taken**:
- Confirmed URL pattern in masterclasses/urls.py
- Confirmed masterclasses included in root urls at line 12
- Direct curl to backend container returns 404
- Need to check if nginx is routing `/api/v1/courses/masterclasses/` correctly

**Next Steps**:
- [ ] Check nginx config for `/api/v1/courses/masterclasses/` location block
- [ ] Verify backend container logs for the request
- [ ] Test endpoint from inside backend container using Python requests

---

## Completed Tasks ✅

### Onboarding Page SVG Assets ✅ COMPLETED
**Status**: **DONE** - 2026-03-03 09:40

**Implementation**:
1. Created 4 SVG pathway images:
   - `corporate_training.svg` - Corporate/Business training with building icon
   - `custom_selection.svg` - Course catalog with shopping cart
   - `industry_training.svg` - Industry-specific training with gear icon
   - `masterclasses.svg` - Graduation cap and certificate

2. Updated `learning_pathways_compact.dart`:
   - Added `flutter_svg` import
   - Modified pathway cards to display SVG images (80x80)
   - Learnerships pathway uses icon only (no SVG)
   - Enhanced card styling with shadows and better spacing

3. Updated `pubspec.yaml`:
   - Added `assets/images/pathways/` directory
   - Registered all 4 SVG files

4. Built and deployed:
   - Flutter web build completed at 09:33
   - Files copied to container, nginx reloaded at 09:39
   - SVG files verified accessible via HTTPS

**Files Modified**:
- `frontend/assets/images/pathways/corporate_training.svg` (new)
- `frontend/assets/images/pathways/custom_selection.svg` (new)
- `frontend/assets/images/pathways/industry_training.svg` (new)
- `frontend/assets/images/pathways/masterclasses.svg` (new)
- `frontend/lib/src/presentation/pages/onboarding/widgets/sections/learning_pathways_compact.dart`
- `frontend/pubspec.yaml`

**Verify at**: https://hosiacademy.africa (scroll to "Explore Training Pathways" section)

---

### Environment Documentation ✅ COMPLETED
**Status**: **DONE** - 2026-03-03

**Created `qwen.md`** with:
- Quick reference (services, URLs, ports)
- Tech stack overview
- Directory structure
- Common commands (Docker, Flutter, Django)
- Running containers list
- Key configuration files
- **AICERTS API Integration** comprehensive section

**Location**: `/home/tk/lms-prod/qwen.md`

---

### Session Restore Point ✅ COMPLETED
**Status**: **DONE** - 2026-03-03 09:45

**Created `SESSION_RESTORE_POINT.md`** with:
- Complete session objectives and outcomes
- AICERTS image proxy debug checklist
- System state and running containers
- Priority issues for next agent
- Key commands and reference documentation
- Critical warnings and lessons learned

**Location**: `/home/tk/lms-prod/SESSION_RESTORE_POINT.md`

---

### Recent Sessions
- [x] Created `qwen.md` with full environment documentation
- [x] Added comprehensive AICERTS API documentation to `qwen.md`
- [x] Created SVG assets for 4 enrollment pathways (Corporate, Custom, Industry, Masterclasses)
- [x] Deployed new build to production
- [x] Created `SESSION_RESTORE_POINT.md` for next agent
- [ ] Africa map contacts — **BLOCKED** (need pre-overwrite implementation)
- [ ] BBB instructor portal — **IN PROGRESS**
- [ ] AICERTS image proxy — **CRITICAL BLOCKING ISSUE**

---

## Critical Blockers

### 1. AICERTS Course Images Not Loading 🔴 CRITICAL
**Impact**: All AICERTS courses display without images on onboarding page  
**Root Cause**: Proxy endpoint `/api/v1/courses/masterclasses/proxy/image/` returns 404  
**Debug Checklist**: See `SESSION_RESTORE_POINT.md` for full checklist  
**Next Action**: Debug URL routing in masterclasses app

### 2. Session Logs Lost (Africa Map)
**Status**: BLOCKED - Implementation lost in Feb 28 scp overwrite  
**Recovery**: Search `/root/.claude/debug/*.txt` for pre-Feb 28 code  
**Impact**: Cannot implement Africa map contacts without original implementation

### 3. AICERTS Credentials Missing ⚠️
**Status**: Not set in `backend/.env`  
**Missing**: `AICERTS_WSTOKEN`, `AICERTS_SECRET_KEY`, `AICERTS_PARTNER_ID`  
**Impact**: Cannot create users or enroll in AICERTS courses via API

---

## System Status

### Running Containers
```
lms_nginx         — Port 7000, 7001 (SSL)
lms_frontend      — Flutter web
lms_backend       — Django + Gunicorn
lms_socketio      — Socket.IO
lms_db            — PostgreSQL
lms_redis         — Redis
lms_celery_beat   — Scheduler
lms-prod-celery-* — Workers
lms_flower        — Monitor (7003)
lms_sentry        — Sentry (9000)
```

### Domain Access
- Production: https://hosiacademy.africa
- Direct: https://154.66.211.3:7000
- Admin: https://hosiacademy.africa/admin/

---

## Next Actions

### IMMEDIATE: Fix AICERTS Image Proxy (Priority 1)
```bash
# 1. Check masterclasses urls.py structure
cat /home/tk/lms-prod/backend/apps/masterclasses/urls.py

# 2. Verify proxy URL pattern is in urlpatterns
grep -A 2 -B 2 'proxy/image' /home/tk/lms-prod/backend/apps/masterclasses/urls.py

# 3. Test endpoint from inside backend container
docker exec -it lms-prod-backend-1 python3 << 'EOF'
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()
from django.test import Client
client = Client()
response = client.get('/api/v1/courses/masterclasses/proxy/image/?url=https://www.aicerts.ai/test.png')
print(f"Status: {response.status_code}")
EOF

# 4. Check backend logs
docker logs lms-prod-backend-1 --tail=200 | grep -i "proxy\|masterclasses"
```

### HIGH PRIORITY: Africa Map Recovery
Search Claude debug logs for pre-Feb 28 implementation

### MEDIUM: BBB Integration
Start implementation per plan in this document

---

## Notes

- **DO NOT** use `scp` for overwrites without backup
- Always commit working code to git before major changes
- Session logs in `/root/.claude/debug/` are critical — preserve pre-change logs
- **RESTORE POINT**: See `SESSION_RESTORE_POINT.md` for complete handoff document
