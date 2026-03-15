# Payment System Monitoring & Alerting Configuration

**Date:** March 13, 2026  
**Status:** Ready for Deployment  
**Purpose:** Configure monitoring alerts for payment system health and reliability

---

## 1. Sentry Alert Configuration

### 1.1 Payment Initiation Failures

**Alert:** `payment_initiation_failure_rate`  
**Threshold:** >5% failure rate over 10 minutes  
**Severity:** HIGH

```python
# apps/payments/services/sentry_service.py
def capture_payment_initiation_failure(transaction, error):
    """Track payment initiation failures in Sentry"""
    with sentry_sdk.push_scope() as scope:
        scope.set_tag("payment.operation", "initiation")
        scope.set_tag("payment.provider", transaction.provider)
        scope.set_tag("payment.currency", transaction.currency)
        scope.set_context("payment", {
            "transaction_id": str(transaction.id),
            "amount": float(transaction.amount),
            "user_email": transaction.user.email if transaction.user else 'unknown',
            "error_message": str(error),
        })
        sentry_sdk.capture_exception(error)
```

**Sentry Alert Rule:**
- **Metric:** `payment_initiation_failure.count`
- **Filter:** `level:error AND tag.payment.operation:initiation`
- **Threshold:** >10 errors in 10 minutes
- **Action:** Send email to payments-team@company.com + Slack notification

---

### 1.2 Webhook Processing Failures

**Alert:** `webhook_processing_failure`  
**Threshold:** Any signature verification failure OR >3 processing errors in 5 minutes  
**Severity:** CRITICAL

```python
# apps/payments/views/webhook_views.py
def provider_webhook(request, provider_code):
    try:
        # ... webhook processing ...
    except SignatureVerificationError as e:
        # CRITICAL: Potential security issue
        sentry_sdk.set_tag("webhook.security", "signature_invalid")
        sentry_sdk.set_tag("webhook.provider", provider_code)
        sentry_sdk.capture_exception(e)
        raise
    except Exception as e:
        # Track processing errors
        sentry_sdk.set_tag("webhook.operation", "processing_error")
        sentry_sdk.capture_exception(e)
        raise
```

**Sentry Alert Rule:**
- **Metric:** `webhook.signature_invalid.count` OR `webhook.processing_error.count`
- **Threshold:** 
  - Signature failures: >0 (immediate alert)
  - Processing errors: >3 in 5 minutes
- **Action:** Page on-call engineer via PagerDuty

---

### 1.3 Provisioning Task Failures

**Alert:** `provisioning_task_failure`  
**Threshold:** >2 failures after max retries in 1 hour  
**Severity:** HIGH

```python
# apps/payments/tasks.py
@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def provision_enrollment_async(self, transaction_id: str):
    try:
        # ... provisioning logic ...
    except Exception as e:
        # Track each failure
        sentry_sdk.set_tag("provisioning.transaction_id", transaction_id)
        sentry_sdk.set_tag("provisioning.attempt", self.request.retries + 1)
        
        if self.request.retries >= self.max_retries:
            # Final failure - requires manual intervention
            sentry_sdk.set_tag("provisioning.final_failure", "true")
            sentry_sdk.capture_exception(e)
        
        raise self.retry(exc=e)
```

**Sentry Alert Rule:**
- **Metric:** `provisioning.final_failure.count`
- **Threshold:** >2 in 1 hour
- **Action:** Create Jira ticket + email payments-team

---

## 2. Prometheus Metrics Configuration

### 2.1 Payment Success Rate Dashboard

**Dashboard:** `payment_operations`  
**Refresh Rate:** 30 seconds

```yaml
# prometheus/payment_metrics.yml
groups:
  - name: payment_alerts
    rules:
      # Payment Success Rate Alert
      - alert: LowPaymentSuccessRate
        expr: |
          (
            sum(rate(payment_transactions_total{status="successful"}[10m])) /
            sum(rate(payment_transactions_total[10m]))
          ) < 0.90
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Payment success rate below 90%"
          description: "Payment success rate is {{ $value | humanizePercentage }} over the last 10 minutes"

      # Payment Initiation Failure Spike
      - alert: PaymentInitiationFailureSpike
        expr: |
          sum(rate(payment_initiation_errors_total[5m])) > 10
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "Payment initiation failure spike detected"
          description: "{{ $value }} payment initiation failures in the last 5 minutes"

      # Webhook Processing Latency
      - alert: HighWebhookLatency
        expr: |
          histogram_quantile(0.95, rate(webhook_processing_duration_seconds_bucket[5m])) > 30
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High webhook processing latency"
          description: "95th percentile webhook processing time is {{ $value }}s"

      # Provisioning Failure Rate
      - alert: HighProvisioningFailureRate
        expr: |
          (
            sum(rate(provisioning_tasks_failed_total[1h])) /
            sum(rate(provisioning_tasks_total[1h]))
          ) > 0.05
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "Provisioning failure rate above 5%"
          description: "Provisioning failure rate is {{ $value | humanizePercentage }} over the last hour"
```

---

### 2.2 Custom Metrics to Instrument

```python
# apps/payments/metrics.py
from prometheus_client import Counter, Histogram, Gauge

# Transaction counters
payment_transactions_total = Counter(
    'payment_transactions_total',
    'Total payment transactions',
    ['status', 'provider', 'currency', 'country']
)

payment_initiation_errors_total = Counter(
    'payment_initiation_errors_total',
    'Total payment initiation errors',
    ['provider', 'error_type']
)

# Webhook metrics
webhook_received_total = Counter(
    'webhook_received_total',
    'Total webhooks received',
    ['provider', 'event_type']
)

webhook_processing_duration_seconds = Histogram(
    'webhook_processing_duration_seconds',
    'Webhook processing duration',
    ['provider', 'status']
)

# Provisioning metrics
provisioning_tasks_total = Counter(
    'provisioning_tasks_total',
    'Total provisioning tasks',
    ['status']
)

provisioning_tasks_failed_total = Counter(
    'provisioning_tasks_failed_total',
    'Total failed provisioning tasks',
    ['error_type']
)

# Active transactions gauge
active_pending_transactions = Gauge(
    'active_pending_transactions',
    'Number of active pending transactions'
)
```

---

## 3. Grafana Dashboard Panels

### 3.1 Payment Operations Overview

**Dashboard ID:** `payment-ops-001`

**Panel 1: Payment Success Rate (Time Series)**
```json
{
  "title": "Payment Success Rate (24h)",
  "type": "timeseries",
  "targets": [
    {
      "expr": "sum(rate(payment_transactions_total{status=\"successful\"}[1h])) / sum(rate(payment_transactions_total[1h])) * 100",
      "legendFormat": "Success Rate %"
    }
  ],
  "thresholds": [
    {"value": 90, "color": "green"},
    {"value": 80, "color": "yellow"},
    {"value": 0, "color": "red"}
  ]
}
```

**Panel 2: Transactions by Provider (Pie Chart)**
```json
{
  "title": "Transactions by Provider (24h)",
  "type": "piechart",
  "targets": [
    {
      "expr": "sum by (provider) (rate(payment_transactions_total[24h]))",
      "legendFormat": "{{provider}}"
    }
  ]
}
```

**Panel 3: Failed Provisioning Queue (Stat)**
```json
{
  "title": "Failed Provisioning (Requires Review)",
  "type": "stat",
  "targets": [
    {
      "expr": "count(payment_transactions{provisioning_status=\"pending_review\"})",
      "legendFormat": "Pending Review"
    }
  ],
  "thresholds": [
    {"value": 0, "color": "green"},
    {"value": 5, "color": "yellow"},
    {"value": 20, "color": "red"}
  ]
}
```

**Panel 4: Webhook Processing Latency (Heatmap)**
```json
{
  "title": "Webhook Processing Latency Distribution",
  "type": "heatmap",
  "targets": [
    {
      "expr": "rate(webhook_processing_duration_seconds_bucket[5m])",
      "format": "heatmap",
      "legendFormat": "{{le}}"
    }
  ]
}
```

**Panel 5: Revenue by Country (Bar Chart)**
```json
{
  "title": "Revenue by Country (24h)",
  "type": "barchart",
  "targets": [
    {
      "expr": "sum by (country) (payment_transactions_total{status=\"successful\"})",
      "legendFormat": "{{country}}"
    }
  ]
}
```

---

## 4. Log Aggregation Rules (ELK/Loki)

### 4.1 Critical Log Patterns to Monitor

```yaml
# loki/payment_alerts.yml
groups:
  - name: payment_logs
    rules:
      - alert: PaymentInitiationError
        expr: |
          sum by (provider, error) (
            rate({app="payments"} |= "Payment initiation failed" [5m])
          ) > 5
        for: 2m
        annotations:
          summary: "High payment initiation errors"

      - alert: WebhookSignatureFailure
        expr: |
          sum by (provider) (
            rate({app="payments"} |= "Invalid webhook signature" [10m])
          ) > 0
        for: 1m
        annotations:
          summary: "Webhook signature verification failures detected"

      - alert: ProvisioningTaskMaxRetries
        expr: |
          sum by (transaction_id) (
            rate({app="celery"} |= "Provisioning failed" |= "max retries" [1h])
          ) > 0
        annotations:
          summary: "Provisioning task failed after max retries - manual intervention required"
```

### 4.2 Log Enrichment

```python
# apps/payments/logging.py
import logging
import structlog

logger = structlog.get_logger()

def log_payment_initiation(transaction, result):
    logger.info(
        "payment_initiated",
        transaction_id=str(transaction.id),
        provider=transaction.provider,
        amount=float(transaction.amount),
        currency=transaction.currency,
        user_email=transaction.user.email if transaction.user else None,
        status=transaction.status,
    )

def log_webhook_received(provider_code, payload, status):
    logger.info(
        "webhook_received",
        provider=provider_code,
        event=payload.get('event'),
        reference=payload.get('reference'),
        status=status,
    )

def log_provisioning_attempt(transaction_id, attempt, success, error=None):
    logger.info(
        "provisioning_attempt",
        transaction_id=transaction_id,
        attempt=attempt,
        success=success,
        error=error,
    )
```

---

## 5. Alert Notification Channels

### 5.1 Slack Integration

```yaml
# alertmanager/slack_config.yml
receivers:
  - name: 'payments-team-slack'
    slack_configs:
      - api_url: 'https://hooks.slack.com/services/YOUR/WEBHOOK/URL'
        channel: '#payments-alerts'
        send_resolved: true
        title: '{{ if eq .Status "firing" }}🚨{{ else }}✅{{ end }} {{ .GroupLabels.alertname }}'
        text: |
          *Alert:* {{ .GroupLabels.alertname }}
          *Severity:* {{ .CommonLabels.severity }}
          *Status:* {{ .Status }}
          *Started:* {{ .StartsAt }}
          *Description:* {{ .Annotations.description }}
          *Details:*
          {{ range .Alerts }}
            {{ range .Labels.SortedPairs }}• *{{ .Name }}:* {{ .Value }}
            {{ end }}
          {{ end }}
```

### 5.2 Email Integration

```yaml
# alertmanager/email_config.yml
receivers:
  - name: 'payments-team-email'
    email_configs:
      - to: 'payments-team@company.com'
        from: 'alerts@company.com'
        smarthost: 'smtp.company.com:587'
        auth_username: 'alerts@company.com'
        auth_password: 'SMTP_PASSWORD'
        send_resolved: true
        headers:
          Subject: '[{{ .Status | toUpper }}] {{ .GroupLabels.alertname }}'
        html: |
          <h2>{{ .GroupLabels.alertname }}</h2>
          <p><strong>Status:</strong> {{ .Status }}</p>
          <p><strong>Severity:</strong> {{ .CommonLabels.severity }}</p>
          <p><strong>Description:</strong> {{ .Annotations.description }}</p>
          <table>
            <tr><th>Metric</th><th>Value</th></tr>
            {{ range .Alerts }}
              {{ range .Labels.SortedPairs }}
              <tr><td>{{ .Name }}</td><td>{{ .Value }}</td></tr>
              {{ end }}
            {{ end }}
          </table>
```

### 5.3 PagerDuty Integration (Critical Alerts Only)

```yaml
# alertmanager/pagerduty_config.yml
receivers:
  - name: 'payments-oncall'
    pagerduty_configs:
      - service_key: 'PAGERDUTY_SERVICE_KEY'
        severity: '{{ if eq .CommonLabels.severity "critical" }}critical{{ else }}error{{ end }}'
        description: '{{ .GroupLabels.alertname }}: {{ .Annotations.description }}'
        details:
          alertname: '{{ .GroupLabels.alertname }}'
          severity: '{{ .CommonLabels.severity }}'
          description: '{{ .Annotations.description }}'
```

---

## 6. Runbook Links

Each alert should link to a runbook:

| Alert | Runbook URL |
|-------|-------------|
| LowPaymentSuccessRate | https://wiki.company.com/runbooks/payment-success-rate |
| WebhookSignatureFailure | https://wiki.company.com/runbooks/webhook-signature-failures |
| HighProvisioningFailureRate | https://wiki.company.com/runbooks/provisioning-failures |
| PaymentInitiationFailureSpike | https://wiki.company.com/runbooks/payment-initiation-errors |

---

## 7. Deployment Steps

1. **Install Prometheus metrics library:**
   ```bash
   pip install prometheus-client
   ```

2. **Add metrics middleware to Django:**
   ```python
   # settings.py
   MIDDLEWARE += ['django_prometheus.middleware.PrometheusAfterMiddleware']
   ```

3. **Add metrics endpoint to urls.py:**
   ```python
   from django_prometheus.exports import ExportToDjangoView
   urlpatterns += [
       path('metrics/', ExportToDjangoView, name='prometheus-django-metrics'),
   ]
   ```

4. **Configure Prometheus to scrape:**
   ```yaml
   # prometheus.yml
   scrape_configs:
     - job_name: 'lms-payments'
       static_configs:
         - targets: ['backend:8000']
       metrics_path: '/metrics/'
   ```

5. **Import Grafana dashboards:**
   ```bash
   # Import dashboard JSON files
   curl -X POST -H "Content-Type: application/json" \
     -d @grafana/payment-ops-dashboard.json \
     http://grafana:3000/api/dashboards/db \
     -u admin:admin
   ```

6. **Configure alertmanager:**
   ```bash
   # Reload alertmanager config
   curl -X POST http://alertmanager:9093/-/reload
   ```

---

## 8. Testing Alerts

### 8.1 Test Payment Failure Alert

```bash
# Trigger test payment failures
for i in {1..15}; do
  curl -X POST http://localhost:8000/api/v1/payments/initiate/ \
    -H "Content-Type: application/json" \
    -d '{"provider":"invalid","amount":100,"currency":"USD"}'
done
```

### 8.2 Test Webhook Alert

```bash
# Send invalid webhook signature
curl -X POST http://localhost:8000/api/payments/webhooks/flutterwave/ \
  -H "Content-Type: application/json" \
  -H "X-Signature: invalid" \
  -d '{"reference":"TEST","status":"successful"}'
```

### 8.3 Verify in Sentry

```bash
# Check Sentry for captured errors
curl -X GET https://sentry.io/api/0/projects/YOUR-ORG/YOUR-PROJECT/events/ \
  -H "Authorization: Bearer YOUR_SENTRY_TOKEN"
```

---

## 9. On-Call Rotation

**Primary Contact:** payments-team@company.com  
**Escalation:** payments-oncall@company.com  
**PagerDuty Schedule:** https://company.pagerduty.com/schedules/payments

**Escalation Policy:**
1. **Immediate (0-5 min):** Slack notification to #payments-alerts
2. **5-15 min:** Email to payments-team@company.com
3. **15+ min:** Page on-call engineer via PagerDuty

---

**Configuration Completed By:** AI Assistant  
**Date:** March 13, 2026  
**Next Review:** April 13, 2026
