# 🔍 Sentry Integration - Complete Guide

## 📊 Overview

Sentry is now fully integrated into your LMS payment system with optimal configuration for:

- ✅ **Error Tracking** - Automatic exception capture with full context
- ✅ **Performance Monitoring** - Transaction timing and bottleneck detection
- ✅ **Payment Monitoring** - Custom payment event tracking
- ✅ **SMS/Email Tracking** - Notification delivery monitoring
- ✅ **Webhook Monitoring** - Provider webhook reception tracking
- ✅ **Breadcrumbs** - Step-by-step debugging trail
- ✅ **Custom Context** - Payment-specific debugging data
- ✅ **Smart Sampling** - 100% payment transactions, 10% other requests

---

## 🏗️ What Was Integrated

### 1. **Core Sentry Service** (`apps/payments/services/sentry_service.py`)

**SentryPaymentMonitor Class:**
- `track_payment_initiation()` - Track when payment starts
- `track_payment_success()` - Track successful payments
- `track_payment_failure()` - Track failed payments with reasons
- `track_webhook_received()` - Track provider webhooks
- `track_sms_sent()` - Track SMS delivery status
- `track_email_sent()` - Track email delivery status
- `capture_payment_exception()` - Capture exceptions with full context
- `start_transaction()` - Performance monitoring
- `@monitor_payment_performance` - Decorator for automatic monitoring

### 2. **Payment Service Integration** (`apps/payments/services/payment_service.py`)

**Tracking Points:**
- ✅ Payment initiation (line ~165)
- ✅ Payment initiation errors (line ~220)
- ✅ Webhook reception (line ~251)
- ✅ Payment success via webhook (line ~305)
- ✅ Payment failure via webhook (line ~310)

### 3. **Celery Task Integration** (`apps/payments/tasks.py`)

**Tracking Points:**
- ✅ Email sent successfully
- ✅ Email send failure (with retry tracking)
- ✅ SMS sent successfully
- ✅ SMS send failure (with error details)

### 4. **Optimal Settings Configuration** (`lms_project/settings.py`)

**Features:**
- ✅ Django integration (URL patterns, middleware, cache spans)
- ✅ Celery integration (task monitoring, beat tasks)
- ✅ Redis integration (cache monitoring)
- ✅ Logging integration (auto-capture logs as breadcrumbs)
- ✅ Dynamic sampling (100% payments, 10% other)
- ✅ Custom event filtering (`before_send`)
- ✅ PII scrubbing (sensitive data removal)
- ✅ Request body capture (medium: 10KB)
- ✅ Stacktrace attachment
- ✅ 50 breadcrumbs per event

---

## 🚀 Setup Instructions

### Step 1: Create Sentry Account

1. **Sign up at Sentry:**
   - Visit https://sentry.io/signup/
   - Choose plan:
     - **Developer** (Free): 5K errors/month
     - **Team** ($26/month): 50K errors/month
     - **Business** ($80/month): 250K errors/month

2. **Create New Project:**
   - Click "Create Project"
   - Select Platform: **Django**
   - Name: `hosi-academy-lms` or `lms-production`
   - Team: Default team

3. **Get Your DSN:**
   - After project creation, you'll see your DSN
   - Format: `https://abc123@o123456.ingest.sentry.io/7890123`
   - **Keep this secret!** Don't commit to Git

### Step 2: Configure Environment Variables

Edit your `.env` file:

```bash
# Sentry Configuration
SENTRY_DSN=https://your-dsn-here@o123456.ingest.sentry.io/7890123
SENTRY_ENABLED=True
SENTRY_TRACES_SAMPLE_RATE=0.1     # 10% of non-payment transactions
SENTRY_PROFILES_SAMPLE_RATE=0.1   # 10% profiling
SENTRY_DEBUG=False                 # Set to True for troubleshooting
SENTRY_DEBUG_MODE=False            # Send events even in DEBUG mode

# Optional: Track deployments
SENTRY_RELEASE=v1.0.0              # Or use git commit SHA
```

### Step 3: Test Sentry Locally

```powershell
# Rebuild backend with Sentry
docker compose down
docker compose build --no-cache backend
docker compose up -d

# Check logs for Sentry initialization
docker compose logs backend | Select-String "Sentry"
# Should see: "Sentry initialized"
```

### Step 4: Trigger Test Error

**Option 1: Django Shell**
```powershell
docker compose exec backend python manage.py shell
```

```python
# Test Sentry connection
import sentry_sdk
sentry_sdk.capture_message("Test message from LMS", level='info')

# Test exception capture
try:
    1 / 0
except Exception as e:
    sentry_sdk.capture_exception(e)

print("Check Sentry dashboard: https://sentry.io/")
```

**Option 2: Test Payment Monitoring**
```python
from apps.payments.services.sentry_service import sentry_monitor
from apps.payments.models import PaymentTransaction

# Get a test transaction
transaction = PaymentTransaction.objects.first()

# Test tracking
sentry_monitor.track_payment_initiation(transaction)
sentry_monitor.track_payment_success(transaction)

# Test error capture
try:
    raise Exception("Test payment error")
except Exception as e:
    sentry_monitor.capture_payment_exception(
        exception=e,
        transaction=transaction,
        context={'test': True}
    )
```

### Step 5: Verify in Sentry Dashboard

1. **Go to Sentry Dashboard:**
   - https://sentry.io/organizations/your-org/issues/

2. **Check Issues Tab:**
   - You should see the test error
   - Click on it to see full details

3. **Check Performance Tab:**
   - View transaction performance
   - See traces for payment operations

4. **Check Breadcrumbs:**
   - Each error shows step-by-step execution trail

---

## 📈 Sentry Dashboard Guide

### Understanding the Dashboard

**1. Issues Tab**
- Lists all captured errors/exceptions
- Grouped by error type
- Shows frequency, last seen, users affected

**2. Performance Tab**
- Transaction performance monitoring
- Shows slowest operations
- Identifies bottlenecks

**3. Discover Tab**
- Custom queries and analytics
- Filter by tags, user, transaction

**4. Alerts**
- Set up alerts for critical errors
- Email/Slack notifications
- Custom thresholds

### Key Metrics to Monitor

**Payment-Specific:**
- `payment.provider` - Which provider failed
- `payment.currency` - Currency of failed transactions
- `payment.status` - Success/failed/pending
- `payment.amount_range` - micro/small/medium/large

**Notification-Specific:**
- `notification.type` - sms/email
- `notification.success` - true/false

**Webhook-Specific:**
- `webhook.provider` - Provider sending webhook
- `webhook.event_type` - Event type received

### Setting Up Alerts

**Example: Alert on Payment Failures**

1. Go to **Alerts** → **Create Alert**
2. Set conditions:
   - **When:** Error count is above 10
   - **Within:** 1 hour
   - **Where:** `payment.status:failed`
3. Set notifications:
   - Email: your-email@hosiacademy.com
   - Slack: #payments-alerts
4. Save alert

**Example: Alert on High SMS Failure Rate**

1. **When:** Error count is above 5
2. **Within:** 15 minutes
3. **Where:** `notification.type:sms AND notification.success:false`
4. Send to: #tech-team

---

## 🔍 Debugging with Sentry

### Reading a Sentry Error Report

**1. Exception Details**
```
PaymentError: Payment initiation failed: Invalid API key
```

**2. Stack Trace**
```
File "payment_service.py", line 178, in initiate_payment
  result = adapter.initiate_payment(...)
                   ↑ Error occurred here
```

**3. Breadcrumbs (Execution Trail)**
```
10:30:01 - [payment] Payment initiated (amount: 150.00 ZAR)
10:30:02 - [http] POST /api/payments/initiate/
10:30:02 - [payment] Using provider: paystack
10:30:03 - [error] Payment initiation failed
```

**4. Context Data**
```json
{
  "transaction": {
    "id": "abc-123-def",
    "amount": 150.00,
    "currency": "ZAR",
    "provider": "paystack"
  },
  "user": {
    "id": "user-456",
    "email": "student@example.com"
  }
}
```

**5. Tags**
```
payment.provider: paystack
payment.currency: ZAR
payment.country: ZA
environment: production
```

### Common Error Patterns

**1. Payment Initiation Failures**
- **Tag:** `payment.status:failed`
- **Common Causes:** Invalid API keys, network timeout, provider downtime
- **Action:** Check provider status page, verify credentials

**2. SMS Delivery Failures**
- **Tag:** `notification.type:sms`
- **Common Causes:** Invalid phone number, Twilio account balance low
- **Action:** Check Twilio dashboard, verify phone format

**3. Webhook Signature Failures**
- **Tag:** `webhook.provider:*`
- **Common Causes:** Wrong webhook secret, payload tampering
- **Action:** Verify webhook secret in provider settings

---

## 🎯 Performance Monitoring

### Understanding Transactions

**What is a Transaction?**
A complete operation from start to finish, like:
- Payment initiation (user clicks "Pay" → payment provider response)
- Webhook processing (webhook received → database updated)
- SMS sending (task queued → SMS delivered)

**Transaction Sampling:**
- **Payment operations:** 100% sampled (every payment tracked)
- **Webhooks:** 100% sampled (every webhook tracked)
- **API endpoints:** 50% sampled
- **Other requests:** 10% sampled

### Viewing Performance Data

**1. Go to Performance Tab**
- See overview of all transactions
- Identify slowest operations

**2. View Transaction Detail**
- Span breakdown (what took time)
- Database queries
- External API calls
- Redis operations

**3. Example: Payment Initiation**
```
Total: 2.3 seconds
├─ Django middleware: 50ms
├─ Database query (get provider config): 15ms
├─ External API call (Paystack): 2.1s ← Bottleneck
└─ Database update: 100ms
```

**Action:** Provider API is slow → Consider implementing retry with timeout

---

## 💡 Best Practices

### 1. **Use Tags Effectively**
```python
from sentry_sdk import set_tag

set_tag('payment.provider', 'paystack')
set_tag('payment.amount_range', 'medium')
set_tag('feature', 'course_enrollment')
```

### 2. **Add Custom Context**
```python
from sentry_sdk import set_context

set_context('payment_details', {
    'course_id': '123',
    'course_name': 'Python Mastery',
    'discount_applied': True,
    'coupon_code': 'SAVE20'
})
```

### 3. **Set User Identity**
```python
from sentry_sdk import set_user

set_user({
    'id': str(user.id),
    'email': user.email,
    'username': user.username,
    'ip_address': request.META.get('REMOTE_ADDR')
})
```

### 4. **Add Breadcrumbs**
```python
from sentry_sdk import add_breadcrumb

add_breadcrumb(
    category='payment',
    message='Validating payment amount',
    level='info',
    data={'amount': 150.00, 'currency': 'ZAR'}
)
```

### 5. **Capture Messages for Analytics**
```python
from sentry_sdk import capture_message

# Track business events
capture_message(
    f"High-value payment: {amount} {currency}",
    level='info'
)
```

---

## 🔧 Advanced Configuration

### Filtering Sensitive Data

**Already Configured:**
- Authorization headers → `[Filtered]`
- Cookie headers → `[Filtered]`
- API keys → `[Filtered]`

**Add More Filters:**
Edit `settings.py` → `before_send()` function:

```python
def before_send(event, hint):
    # Filter credit card numbers
    if 'request' in event:
        data = event['request'].get('data', {})
        if 'card_number' in data:
            data['card_number'] = '****'

    return event
```

### Custom Error Grouping

**Problem:** Similar errors grouped separately

**Solution:** Add fingerprinting

```python
import sentry_sdk

with sentry_sdk.push_scope() as scope:
    scope.fingerprint = ['payment-error', '{{ transaction.provider }}']
    sentry_sdk.capture_exception(error)
```

### Release Tracking

**Track which code version caused errors:**

```bash
# In .env
SENTRY_RELEASE=v1.2.0  # Or use: $(git rev-parse HEAD)
```

**Associate commits with releases:**
```bash
# After deployment
sentry-cli releases new v1.2.0
sentry-cli releases set-commits v1.2.0 --auto
sentry-cli releases finalize v1.2.0
```

---

## 📊 Cost Optimization

### Sentry Pricing Breakdown

**Error Events:**
- Developer (Free): 5,000/month
- Team ($26/month): 50,000/month
- Business ($80/month): 250,000/month

**Performance Transactions:**
- $0.00015 per transaction (after free tier)
- Free tier: 10K transactions/month

### Reducing Costs

**1. Adjust Sample Rates**
```bash
# In .env
SENTRY_TRACES_SAMPLE_RATE=0.05  # 5% instead of 10%
```

**2. Filter Noisy Errors**
```python
# In settings.py
ignore_errors=[
    'DisallowedHost',
    'PermissionDenied',
    'Http404',
]
```

**3. Use Error Grouping**
- Group similar errors together
- Reduces event count

**4. Set Spike Protection**
- Sentry Dashboard → Settings → Spike Protection
- Automatically throttle during traffic spikes

---

## 🧪 Testing Checklist

### Before Production

- [ ] Sentry DSN configured in `.env`
- [ ] Test error captured successfully
- [ ] Test payment tracking working
- [ ] Test SMS tracking working
- [ ] Test webhook tracking working
- [ ] Breadcrumbs appearing in events
- [ ] Custom context visible in events
- [ ] Tags properly set
- [ ] Alerts configured
- [ ] Team members added to Sentry project
- [ ] Slack integration set up (optional)
- [ ] Email notifications configured

### Production Verification

- [ ] Make test payment → Check Sentry for tracking
- [ ] Trigger test error → Verify alert sent
- [ ] Check Performance tab for transactions
- [ ] Review error grouping
- [ ] Verify PII scrubbing working
- [ ] Check sampling rates in effect
- [ ] Monitor Sentry quota usage

---

## 🆘 Troubleshooting

### "Sentry not capturing events"

**Check 1: Is Sentry initialized?**
```bash
docker compose logs backend | grep "Sentry"
# Should see: "Sentry initialized"
```

**Check 2: Is DSN correct?**
```python
docker compose exec backend python manage.py shell
>>> from django.conf import settings
>>> print(settings.SENTRY_DSN)
```

**Check 3: Is DEBUG mode enabled?**
```python
>>> print(settings.DEBUG)
False  # Should be False for Sentry to work
```

**Check 4: Force enable in DEBUG mode**
```bash
# In .env
SENTRY_DEBUG_MODE=True
```

### "Too many events - quota exceeded"

**Solution 1: Reduce sample rate**
```bash
SENTRY_TRACES_SAMPLE_RATE=0.05
```

**Solution 2: Add ignore filters**
```python
# In settings.py
ignore_errors=[
    'common_error_type',
]
```

**Solution 3: Upgrade Sentry plan**
- Team plan: 50K events/month
- Business plan: 250K events/month

### "Performance data not showing"

**Check:**
```python
>>> from django.conf import settings
>>> print(settings.SENTRY_DSN)  # Must be set
>>> print(settings.SENTRY_ENABLED)  # Must be True
```

**Force transaction:**
```python
import sentry_sdk

with sentry_sdk.start_transaction(op="test", name="test_transaction"):
    # Do something
    pass
```

---

## 📚 Resources

**Official Documentation:**
- Sentry Django: https://docs.sentry.io/platforms/python/guides/django/
- Sentry Celery: https://docs.sentry.io/platforms/python/guides/celery/
- Performance Monitoring: https://docs.sentry.io/product/performance/

**Sentry Dashboard:**
- Production: https://sentry.io/organizations/your-org/issues/
- Settings: https://sentry.io/settings/

**Support:**
- Community Forum: https://forum.sentry.io/
- Discord: https://discord.gg/sentry
- Email: support@sentry.io

---

## ✅ Summary

**What You Now Have:**

1. ✅ **Comprehensive error tracking** - Every error captured with context
2. ✅ **Performance monitoring** - Identify slow operations
3. ✅ **Payment-specific tracking** - Custom monitoring for payments
4. ✅ **SMS/Email tracking** - Notification delivery monitoring
5. ✅ **Smart sampling** - 100% payments, efficient for other requests
6. ✅ **Breadcrumbs** - Step-by-step debugging trail
7. ✅ **PII scrubbing** - Sensitive data removed automatically
8. ✅ **Alerts** - Get notified of critical issues
9. ✅ **Team collaboration** - Assign issues, comment, resolve

**Next Steps:**

1. ✅ Create Sentry account
2. ✅ Get DSN
3. ✅ Add to `.env`
4. ✅ Deploy and test
5. ✅ Set up alerts
6. ✅ Monitor dashboard

---

**Sentry is now your production safety net!** 🛡️

Every error, every slow transaction, every failed payment - you'll know about it instantly, with full context to debug and fix quickly.
