# LMS Production Build & Deployment Guide

**Build Date:** March 12, 2026  
**Version:** v2026.03.12  
**Status:** ✅ Built Successfully

---

## Build Summary

### Images Built

| Image | Tag | Size | Status |
|-------|-----|------|--------|
| lms-prod-backend | latest | 906 MB | ✅ Ready |
| lms-prod-backend | v2026.03.12 | 906 MB | ✅ Ready |
| lms-prod-frontend | latest | 172 MB | ✅ Ready |
| lms-prod-frontend | v2026.03.12 | 172 MB | ✅ Ready |

---

## What's Included in This Build

### Backend Changes (v2026.03.12)

#### Payment Security Fixes
1. ✅ **Async Provisioning** - Enrollment provisioning moved to Celery tasks
2. ✅ **Idempotency Checks** - Webhook retries handled safely
3. ✅ **Row Locking** - `select_for_update()` prevents race conditions
4. ✅ **Raw Body Signature** - Proper webhook signature verification

#### Payment Endpoint Fixes
1. ✅ `/api/v1/payments/verify/<id>/` - Added missing endpoint
2. ✅ `/api/v1/payments/enrollments/` - Added missing endpoint
3. ✅ `/api/v1/student-portal/cart/active/` - Fixed 500 error

#### BBB Configuration
1. ✅ Configured entailabs BBB server
2. ✅ API credentials updated
3. ✅ Connection tested and verified

### Frontend Changes
1. ✅ Fixed nginx proxy configuration
2. ✅ Updated socket.io proxy to backend:8000
3. ✅ Static assets serving correctly

---

## Publishing to Docker Hub

### Option 1: Manual Push (Recommended)

```bash
# Login to Docker Hub
docker login -u hosiacademy

# Push backend images
docker push hosiacademy/lms-prod-backend:latest
docker push hosiacademy/lms-prod-backend:v2026.03.12

# Push frontend images
docker push hosiacademy/lms-prod-frontend:latest
docker push hosiacademy/lms-prod-frontend:v2026.03.12
```

### Option 2: Automated Script

Create `publish.sh`:
```bash
#!/bin/bash
set -e

VERSION="v2026.03.12"
REGISTRY="hosiacademy"

echo "🔐 Logging in to Docker Hub..."
docker login -u $REGISTRY

echo "📤 Pushing backend images..."
docker push $REGISTRY/lms-prod-backend:latest
docker push $REGISTRY/lms-prod-backend:$VERSION

echo "📤 Pushing frontend images..."
docker push $REGISTRY/lms-prod-frontend:latest
docker push $REGISTRY/lms-prod-frontend:$VERSION

echo "✅ Publish complete!"
```

Run:
```bash
chmod +x publish.sh
./publish.sh
```

---

## Deploying to Production Server

### Step 1: Pull Images on Remote Server

```bash
# SSH to production server
ssh user@production-server

# Pull latest images
docker pull hosiacademy/lms-prod-backend:latest
docker pull hosiacademy/lms-prod-frontend:latest
```

### Step 2: Stop Current Services

```bash
cd /path/to/lms-prod
docker-compose -f docker-compose.yml -f docker-compose.prod.yml down
```

### Step 3: Update Environment Variables

Ensure `.env` file has correct values:
```bash
# Payment Configuration
PAYNOW_CONSUMER_KEY=your_key
PAYNOW_CONSUMER_SECRET=your_secret

# BBB Configuration
BBB_API_URL=https://bbb.entailabs.com/bigbluebutton/api/
BBB_SECRET=2zbumSPuJqP3jhVrQXNM6HV72An5CYlZsLB8uplC

# Database
DB_NAME=hosiacademylms
DB_USER=postgres
DB_PASSWORD=secure_password
```

### Step 4: Start Services

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Step 5: Verify Deployment

```bash
# Check container status
docker ps --format "table {{.Names}}\t{{.Status}}"

# Check backend logs
docker logs lms-prod-backend-1 --tail 50

# Test endpoints
curl http://localhost:7001/api/v1/payments/providers/
curl http://localhost:7000/api/v1/student-portal/cart/active/
```

---

## Rollback Procedure

If issues occur, rollback to previous version:

```bash
# Pull previous version
docker pull hosiacademy/lms-prod-backend:v2026.03.11
docker pull hosiacademy/lms-prod-frontend:v2026.03.11

# Stop current services
docker-compose down

# Start with previous version
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

---

## Testing Checklist

### Payment Flow
- [ ] Add items to cart
- [ ] Initiate payment
- [ ] Complete payment (sandbox mode)
- [ ] Verify enrollment created
- [ ] Check email/SMS notifications

### BBB Integration
- [ ] Create BBB session
- [ ] Join session as moderator
- [ ] Join session as student
- [ ] Verify recording works

### Security
- [ ] Test webhook idempotency (send duplicate webhook)
- [ ] Test concurrent payments (race condition)
- [ ] Verify signature verification works

---

## Monitoring Post-Deployment

### Check Celery Tasks
```bash
# View provisioning tasks
docker logs lms-prod-celery-1 2>&1 | grep "provision_enrollment_async"

# Check for failures
docker logs lms-prod-celery-1 2>&1 | grep "ERROR"
```

### Check Payment Webhooks
```bash
# Monitor webhook processing
docker logs lms-prod-backend-1 2>&1 | grep "Webhook processed"
```

### Database Health
```bash
docker exec lms_db psql -U postgres -d hosiacademylms -c "
SELECT COUNT(*) FROM payments_paymenttransaction WHERE status='successful' 
AND webhook_processed_at > NOW() - INTERVAL '1 hour';
"
```

---

## Image Details

### Backend Image (lms-prod-backend)
- **Base:** python:3.11-slim-bookworm
- **Includes:**
  - Django 4.2.16
  - Celery workers
  - Payment adapters (Paynow, Flutterwave, Paystack, etc.)
  - BBB integration
  - Sentry error tracking
- **Ports:** 8000 (internal) → 7001 (host)

### Frontend Image (lms-prod-frontend)
- **Base:** nginx:alpine
- **Includes:**
  - Flutter web app
  - Nginx reverse proxy
  - Gzip compression
- **Ports:** 80 (internal) → 7000 (host)

---

## Support Contacts

| Issue | Contact |
|-------|---------|
| Payment Issues | bbb@entailabs.com |
| BBB Issues | bbb@entailabs.com |
| Deployment Issues | Support Team |

---

## Changelog

### v2026.03.12 (March 12, 2026)

#### Security Fixes
- ✅ Async enrollment provisioning (prevents "paid but not enrolled")
- ✅ Webhook idempotency (prevents duplicate enrollments)
- ✅ Database row locking (prevents race conditions)
- ✅ Raw body signature verification (prevents auth failures)

#### Bug Fixes
- ✅ Fixed `/api/v1/payments/verify/` endpoint (was 404)
- ✅ Fixed `/api/v1/payments/enrollments/` endpoint (was 404)
- ✅ Fixed `/api/v1/student-portal/cart/active/` endpoint (was 500)

#### Configuration
- ✅ Updated BBB server to entailabs.com
- ✅ Fixed frontend nginx proxy configuration

---

## Next Steps

1. **Publish to Docker Hub:**
   ```bash
   docker login -u hosiacademy
   docker push hosiacademy/lms-prod-backend:latest
   docker push hosiacademy/lms-prod-frontend:latest
   ```

2. **Deploy to Production:**
   - Pull images on production server
   - Run migrations
   - Restart services
   - Verify endpoints

3. **Monitor:**
   - Watch Celery task logs
   - Monitor payment webhooks
   - Check error rates in Sentry

---

**Build Complete!** ✅

Ready for deployment to production.
