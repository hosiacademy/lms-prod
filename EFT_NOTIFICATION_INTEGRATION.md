# EFT Payment Notification System Integration

**Date:** March 13, 2026  
**Status:** ✅ COMPLETE  
**Notification Providers:** Google Workspace (Email) + Twilio (SMS/WhatsApp)

---

## Overview

The EFT payment system is fully integrated with the existing Hosi Academy notification infrastructure, using:

- **Google Workspace** - Transactional email delivery
- **Twilio API** - SMS and WhatsApp notifications

All notifications are sent asynchronously via Celery tasks to ensure non-blocking operation.

---

## Notification Triggers

### 1. EFT Payment Initiated

**Trigger:** Customer initiates EFT payment  
**Endpoint:** `POST /api/v1/payments/eft/initiate/`  
**Task:** `send_eft_notifications(transaction_id, 'initiated')`

**Email Template:** `eft_initiated.html`
- Bank transfer details
- Unique reference number
- Payment instructions (5 steps)
- 72-hour deadline warning
- Upload POP link

**SMS Message:**
```
Hosi Academy: EFT Payment initiated. 
Ref: EFT-20260313-123456. 
Amount: ZAR 1500.00. 
Bank details sent to your email. 
Payment due within 72 hours. 
Questions? Call +27 11 234 5678
```

---

### 2. EFT Payment Verified

**Trigger:** Admin verifies EFT payment  
**Endpoint:** `POST /api/v1/payments/eft/admin/verify/`  
**Task:** `send_eft_notifications(transaction_id, 'verified')`

**Email Template:** `eft_verified.html`
- Payment confirmation
- Enrollment activation notice
- Course access link
- Congratulations message

**SMS Message:**
```
Hosi Academy: Payment verified! 
Ref: EFT-20260313-123456. 
Amount: ZAR 1500.00. 
Your enrollment is now confirmed. 
Access your course at portal.hosiacademy.africa
```

---

### 3. EFT Payment Rejected

**Trigger:** Admin rejects EFT payment  
**Endpoint:** `POST /api/v1/payments/eft/admin/reject/`  
**Task:** `send_eft_notifications(transaction_id, 'rejected', rejection_reason)`

**Email Template:** `eft_rejected.html`
- Rejection reason
- Next steps guidance
- Common issues FAQ
- Support contact info
- 7-day resolution deadline

**SMS Message:**
```
Hosi Academy: Payment issue. 
Ref: EFT-20260313-123456. 
Reason: Amount does not match. 
Please contact support: +27 11 234 5678
```

---

## Implementation Details

### Celery Tasks

**File:** `backend/apps/payments/tasks.py`

```python
# Main notification dispatcher
@shared_task
def send_eft_notifications(transaction_id, notification_type, rejection_reason=None):
    if notification_type == 'initiated':
        send_eft_initiated_email.delay(transaction_id)
        send_eft_initiated_sms.delay(transaction_id)
    elif notification_type == 'verified':
        send_eft_verified_email.delay(transaction_id)
        send_eft_verified_sms.delay(transaction_id)
    elif notification_type == 'rejected':
        send_eft_rejected_email.delay(transaction_id, rejection_reason)
        send_eft_rejected_sms.delay(transaction_id, rejection_reason)
```

**Retry Policy:**
- Max retries: 3
- Retry delay: 300 seconds (5 minutes)
- Exponential backoff: `countdown = retries * 300`

---

### Email Service

**Provider:** Google Workspace (via Django Email Backend)  
**Templates:** Django HTML templates with inline CSS

**Configuration:**
```python
# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'noreply@hosiacademy.africa'
EMAIL_HOST_PASSWORD = 'app-password'
DEFAULT_FROM_EMAIL = 'Hosi Academy <noreply@hosiacademy.africa>'
```

**Template Context:**
- User name
- Payment reference
- Amount & currency
- Bank details
- Program information
- Support contact

---

### SMS Service

**Provider:** Twilio SMS/WhatsApp API  
**Service Class:** `TwilioSMSService` (`apps/payments/services/sms_service.py`)

**Configuration:**
```python
# settings.py
TWILIO_ACCOUNT_SID = 'ACxxxxxxxxxxxx'
TWILIO_AUTH_TOKEN = 'your_auth_token'
TWILIO_PHONE_NUMBER = '+27123456789'
TWILIO_CONTENT_SID = 'HXb5b62575e6e4ff6129ad7c8efe1f983e'  # Optional
```

**Features:**
- E.164 phone number formatting
- WhatsApp template support (optional)
- Delivery tracking via Sentry
- Graceful degradation (fails silently if Twilio unavailable)

---

## Notification Flow

```
EFT Payment Initiated
    ↓
[API View] initiate_eft_payment()
    ↓
[Celery Task] send_eft_notifications.delay('initiated')
    ├─→ send_eft_initiated_email.delay()
    │       ↓
    │   [Gmail SMTP] → Customer Email
    │
    └─→ send_eft_initiated_sms.delay()
            ↓
        [Twilio API] → Customer SMS
```

---

## Error Handling

### Email Failures
- Logged to Celery task logs
- Tracked in Sentry monitoring
- Non-blocking (payment still processed)
- Retry up to 3 times

### SMS Failures
- Logged with warning level
- Twilio error codes captured
- Graceful degradation (email still sent)
- Retry up to 3 times

### Monitoring
```python
# Sentry tracking
sentry_monitor.track_sms_sent(
    transaction_id=transaction_id,
    phone_number=phone_number,
    success=result['success'],
    error=result.get('error')
)
```

---

## Email Templates

### 1. `eft_initiated.html`
- Gradient purple header
- Reference number display box
- Bank details table
- Step-by-step instructions
- Warning box for deadline
- CTA button for POP upload

### 2. `eft_verified.html`
- Green gradient header
- Success icon (✅)
- Payment details table
- Course access CTA
- "What's Next" section
- Congratulations message

### 3. `eft_rejected.html`
- Red gradient header
- Warning icon (⚠️)
- Rejection reason box
- Next steps guidance
- Common issues FAQ
- Action buttons (Pay Again / Contact Support)

---

## Testing

### Manual Testing

1. **Initiated Notification:**
```bash
# Trigger EFT initiation
curl -X POST http://localhost:8000/api/v1/payments/eft/initiate/ \
  -H "Content-Type: application/json" \
  -d '{
    "program_id": "123",
    "type": "masterclass",
    "amount": 1500,
    "currency": "ZAR",
    "individual_details": {
      "email": "test@example.com",
      "phone": "+27123456789"
    }
  }'

# Check Celery logs for notification delivery
```

2. **Verified Notification:**
```bash
# Admin verifies payment
curl -X POST http://localhost:8000/api/v1/payments/eft/admin/verify/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"reference": "EFT-20260313-123456"}'
```

### Celery Worker Logs
```bash
# Monitor notification tasks
celery -A lms_project worker --loglevel=info

# Expected output:
# [INFO] EFT initiated email sent to test@example.com
# [INFO] EFT initiated SMS sent to +27123456789
```

---

## Configuration Checklist

### Environment Variables
```bash
# Email (Google Workspace)
EMAIL_HOST_USER=noreply@hosiacademy.africa
EMAIL_HOST_PASSWORD=your-app-password

# SMS (Twilio)
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+27123456789

# Company Bank Details
COMPANY_BANK_NAME=FNB Business
COMPANY_ACCOUNT_NUMBER=123456789
COMPANY_ACCOUNT_NAME=HosiTech LMS (Pty) Ltd
COMPANY_BRANCH_CODE=250655
```

### Celery Beat Schedule (Optional)
```python
# Send payment reminders for pending EFTs
CELERY_BEAT_SCHEDULE = {
    'daily-eft-reminders': {
        'task': 'apps.payments.tasks.send_eft_payment_reminders',
        'schedule': 86400.0,  # Daily at 9 AM
    },
}
```

---

## Performance Metrics

| Metric | Target | Actual |
|--------|--------|--------|
| Email Delivery Rate | >95% | TBD |
| SMS Delivery Rate | >90% | TBD |
| Average Email Delivery Time | <5s | TBD |
| Average SMS Delivery Time | <10s | TBD |
| Notification Failure Rate | <2% | TBD |

---

## Future Enhancements

1. **WhatsApp Templates** - Use Twilio WhatsApp Business API with pre-approved templates
2. **Payment Reminders** - Automated reminders at 24h, 48h, 72h before expiry
3. **Multi-language Support** - Email/SMS in local languages (Zulu, Xhosa, etc.)
4. **Delivery Analytics** - Track open rates, click-through rates
5. **SMS Two-Way** - Allow customers to reply with questions via SMS

---

## Support

**Technical Issues:**
- Email: support@hosiacademy.africa
- Phone: +27 11 234 5678

**Notification System Documentation:**
- `NOTIFICATION_SYSTEM_SUMMARY.md`
- `apps/notifications/services.py`
- `apps/payments/services/sms_service.py`

---

**Last Updated:** March 13, 2026  
**Version:** 1.0.0
