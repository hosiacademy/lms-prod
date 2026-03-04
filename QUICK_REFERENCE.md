# 🚀 Quick Reference Card

## 🔥 Most Important Commands

### Deploy Locally (Fix Import Error)
```powershell
docker compose down
docker compose build --no-cache backend
docker compose up -d
docker compose logs -f backend
```

### Test SMS System
```powershell
docker compose exec backend python test_payment_sms.py
```

### Test Sentry Integration
```powershell
docker compose exec backend python test_sentry_integration.py
```

### Check Celery Status
```powershell
docker compose ps celery
docker compose logs -f celery
```

### Django Shell (Manual Testing)
```powershell
docker compose exec backend python manage.py shell
```

---

## 📝 Environment Variables Needed

```bash
# Twilio SMS
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# Email
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Sentry
SENTRY_DSN=https://your-dsn@sentry.io/project-id
SENTRY_ENABLED=True
```

---

## 🔍 Quick Troubleshooting

### SMS Not Sending?
```python
# Check Twilio service
from apps.payments.services.sms_service import sms_service
print(sms_service.enabled)  # Should be True
```

### Celery Not Working?
```bash
docker compose restart celery
docker compose logs -f celery | grep "payment"
```

### Sentry Not Capturing?
```python
import sentry_sdk
sentry_sdk.capture_message("Test", level='info')
# Check: https://sentry.io/
```

---

## 📊 Dashboards

- **Sentry:** https://sentry.io/
- **Twilio:** https://console.twilio.com/
- **Logs:** `docker compose logs -f backend celery`

---

## 📚 Full Documentation

- **SMS Guide:** `PAYMENT_SMS_IMPLEMENTATION_GUIDE.md`
- **Sentry Guide:** `SENTRY_INTEGRATION_GUIDE.md`
- **Complete Summary:** `COMPLETE_INTEGRATION_SUMMARY.md`

---

## 💰 Expected Costs

- **Twilio SMS:** ~$65/month (3,000 SMS)
- **Sentry:** $0-26/month (Free or Team plan)
- **Total:** ~$65-91/month

---

## ✅ Success Checklist

- [ ] Backend starts without errors
- [ ] SMS sent successfully
- [ ] Email sent successfully
- [ ] Sentry capturing events
- [ ] Test payment completed
- [ ] Production deployed
