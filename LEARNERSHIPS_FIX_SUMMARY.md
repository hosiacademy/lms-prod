# Learnerships $5 Courses Fix Summary

**Date:** March 18, 2026  
**Issue:** $5 courses not appearing on learnership pages despite backend having the courses

## Root Cause

**Category Mismatch:** The $5 learnerships were created with `category='AI & Digital Literacy'`, but the frontend `AIBlockchainLearnershipsPage` was filtering by `categoryFilter='AI & Blockchain'`. The actual AI learnerships in the backend use `category='Technical AI'`.

### What Was Broken:
1. **Backend:** $5 learnerships had wrong category (`'AI & Digital Literacy'` instead of `'Technical AI'`)
2. **Frontend:** `AIBlockchainLearnershipsPage` filtered by non-existent category `'AI & Blockchain'`
3. **Routing:** No direct routes for `/enroll/learnerships` and `/enroll/cybersecurity` - only worked through onboarding page internal navigation
4. **Duplicate Files:** Unused duplicate `cybersecurity_learnerships_page.dart` at root level

## Fixes Applied

### 1. Backend - Fixed Category in Creation Commands
**Files Modified:**
- `backend/apps/learnerships/management/commands/create_production_five_dollar_learnership.py`
  - Changed `category='AI & Digital Literacy'` → `category='Technical AI'`
  - Fixed syntax error: `datetime.date(2026, 06, 01)` → `datetime.date(2026, 6, 1)`
  - Removed non-existent `notes` field

- `backend/apps/learnerships/management/commands/create_test_five_dollar_learnership.py`
  - Changed `category='AI & Digital Literacy'` → `category='Technical AI'`

- `backend/apps/learnerships/management/commands/create_five_dollar_learnership.py`
  - Changed `category='AI & Digital Literacy'` → `category='Technical AI'`

**Database Update:**
- Ran `create_production_five_dollar_learnership` command to create new $5 learnership
- Updated existing $5 learnerships to use `category='Technical AI'`
- All 3 $5 learnerships now have correct category

### 2. Frontend - Fixed Category Filter
**Files Modified:**
- `frontend/lib/src/presentation/pages/onboarding/ai_blockchain_learnerships/ai_blockchain_learnerships_page.dart`
  - Changed `categoryFilter: 'AI & Blockchain'` → `categoryFilter: 'Technical AI'`

### 3. Frontend - Added Direct Routes
**Files Modified:**
- `frontend/lib/src/core/navigation/app_router.dart`
  - Added imports for `CybersecurityLearnershipsPage` and `AIBlockchainLearnershipsPage`
  - Added routes:
    - `/enroll/learnerships` → `AIBlockchainLearnershipsPage`
    - `/enroll/cybersecurity` → `CybersecurityLearnershipsPage`
    - `/enroll/ai-blockchain` → `AIBlockchainLearnershipsPage`
  - Updated redirect logic to allow `/enroll/*` routes publicly

### 4. Cleanup
**Files Removed:**
- `frontend/lib/src/presentation/pages/cybersecurity_learnerships/` (duplicate directory - unused)

## Verification

### Backend Verification:
```bash
cd /home/tk/lms-prod/backend
source venv_linux/bin/activate
python manage.py shell -c "from apps.learnerships.models import LearnershipProgramme; learnerships = LearnershipProgramme.objects.filter(cost_usd=5.0); print(f'Found {learnerships.count()} $5 learnerships'); [print(f'  - {l.title} | Category: {l.category}') for l in learnerships]"
```

**Result:** All 3 $5 learnerships now have `category='Technical AI'`

### Frontend Routes:
- `/enroll/learnerships` - Shows Technical AI category (includes $5 courses) ✓
- `/enroll/cybersecurity` - Shows Cybersecurity category ✓
- `/enroll/ai-blockchain` - Shows Technical AI category (includes $5 courses) ✓

## Deployment

To deploy these fixes to production:

```bash
cd /home/tk/lms-prod
./deploy-prod.sh <server_ip> <user> <ssh_key>
```

After deployment, verify:
1. Navigate to `/enroll/learnerships` - should show $5 courses
2. Navigate to `/enroll/cybersecurity` - should show Cybersecurity learnerships
3. Check that $5 courses display correctly with $5 pricing

## Categories Reference

| Category Name | Used By |
|--------------|---------|
| `Technical AI` | AI/ML learnerships, $5 promotional courses |
| `Cybersecurity` | Security-focused learnerships |
| `AI & Digital Literacy` | **DEPRECATED** - no longer used |
| `AI & Blockchain` | **DEPRECATED** - was never used in backend |
