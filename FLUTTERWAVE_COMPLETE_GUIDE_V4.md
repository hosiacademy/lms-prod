# 🌊 Flutterwave Integration - COMPLETE GUIDE

**Date:** March 17, 2026  
**Status:** ✅ **FULLY DOCUMENTED**  
**Version:** v4 API

---

## 📋 Table of Contents

1. [Authentication](#authentication)
2. [Webhooks](#webhooks)
3. [Idempotency](#idempotency)
4. [Testing](#testing)
5. [Bank Transfers](#bank-transfers)
6. [Mobile Money Transfers](#mobile-money-transfers)
7. [Refunds](#refunds)
8. [Best Practices](#best-practices)

---

## 🔐 Authentication

### **OAuth 2.0 Authentication**

Flutterwave uses OAuth 2.0 for API authentication. You need to generate an access token before making API requests.

#### **Get Access Token**

```bash
curl -X POST 'https://idp.flutterwave.com/realms/flutterwave/protocol/openid-connect/token' \
  --header 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'client_id={{CLIENT_ID}}' \
  --data-urlencode 'client_secret={{CLIENT_SECRET}}' \
  --data-urlencode 'grant_type=client_credentials'
```

#### **Response**

```json
{
  "access_token": "SAMPLE_TOKEN",
  "expires_in": 600,
  "refresh_expires_in": 0,
  "token_type": "Bearer",
  "not-before-policy": 0,
  "scope": "profile email"
}
```

**Important:**
- ✅ Token expires in **10 minutes** (600 seconds)
- ✅ Refresh token **1 minute before expiry**
- ✅ Store tokens securely as environment variables
- ✅ Never commit tokens to Git or expose in frontend code

#### **Using Access Token**

```bash
curl -X GET https://{{ENVIRONMENT}}.flutterwave.com/endpoint \
     -H "Authorization: Bearer {{ACCESS_TOKEN}}" \
     -H "Content-Type: application/json"
```

#### **Token Refresh Implementation (Python)**

```python
import axios
from datetime import datetime, timedelta

access_token = None
expires_in = 0
last_token_refresh_time = 0

async def refresh_token():
    try:
        response = await axios.post(
            'https://idp.flutterwave.com/realms/flutterwave/protocol/openid-connect/token',
            {
                'client_id': CLIENT_ID,
                'client_secret': CLIENT_SECRET,
                'grant_type': 'client_credentials'
            },
            headers={'Content-Type': 'application/x-www-form-urlencoded'}
        )
        
        access_token = response.data['access_token']
        expires_in = response.data['expires_in']
        last_token_refresh_time = datetime.now()
        
        print(f'New Token: {access_token}')
        print(f'Expires in: {expires_in} seconds')
    except Exception as error:
        print(f'Error refreshing token: {error}')

async def ensure_token_is_valid():
    current_time = datetime.now()
    time_since_last_refresh = (current_time - last_token_refresh_time).total_seconds()
    time_left = expires_in - time_since_last_refresh
    
    if not access_token or time_left < 60:  # Refresh if < 1 minute remains
        print('Refreshing token...')
        await refresh_token()
    else:
        print(f'Token is still valid for {int(time_left)} seconds.')

# Check every 5 seconds
setInterval(ensure_token_is_valid, 5000)
```

---

## 🔔 Webhooks

### **Overview**

Webhooks notify you about events that happen on your account (successful payments, failed transactions, etc.).

### **When to Use Webhooks**

Especially useful for asynchronous payment methods:
- ✅ Mobile Money payments
- ✅ USSD payments
- ✅ Bank transfers
- ✅ Subscription charges
- ✅ Pending payment updates

### **Enabling Webhooks**

1. Log in to Flutterwave dashboard
2. Navigate to **Settings → Webhooks**
3. Add your webhook URL
4. Check all event boxes
5. Save settings

**Testing Tip:** Use [webhook.site](https://webhook.site) for instant webhook URLs during testing.

### **Webhook Payload Structure**

```json
{
  "data": {
    "amount": 2500,
    "created_datetime": 1735116842.116,
    "currency": "KES",
    "customer": {
      "address": null,
      "created_datetime": 1732977179.938,
      "email": "olaobajua@gmail.com",
      "id": "cus_csm0pcQim4",
      "meta": {},
      "name": null,
      "phone": null
    },
    "description": null,
    "id": "chg_Hq4oBRTJ4r",
    "meta": {},
    "payment_method": {
      "client_ip": null,
      "created_datetime": 1735116842.107,
      "customer_id": "cus_csm0pcQim4",
      "device_fingerprint": null,
      "id": "pmd_sG5zwZBN4L",
      "meta": {},
      "mobile_money": {
        "country_code": "234",
        "network": "MTN",
        "phone_number": "9067985861"
      },
      "type": "mobile_money"
    },
    "processor_response": {
      "code": "00",
      "type": "approved"
    },
    "redirect_url": "https://custom-redirect.com",
    "reference": "49c3c6f5-aedd-4443-9eb4-92c51758f04a",
    "status": "succeeded"
  },
  "id": "wbk_W5p6ktwU0jQ8RO4By860",
  "timestamp": 1735116884019,
  "type": "charge.completed"
}
```

### **Verifying Webhook Signatures**

When enabling webhooks, set a **secret hash** in your dashboard. Flutterwave uses this to hash the webhook response using **HMAC-SHA256**.

The encrypted value is returned as `flutterwave-signature` in the header.

#### **Python Implementation**

```python
import hmac
import hashlib
import base64
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt  # Exclude from CSRF protection
def flutterwave_webhook(request):
    # Get signature from header
    signature = request.headers.get('flutterwave-signature')
    secret_hash = settings.FLUTTERWAVE_WEBHOOK_SECRET
    
    # Get raw body
    raw_body = request.body
    
    # Compute hash
    computed_hash = hmac.new(
        secret_hash.encode('utf-8'),
        raw_body,
        hashlib.sha256
    ).digest()
    computed_signature = base64.b64encode(computed_hash).decode('utf-8')
    
    # Verify signature
    if not signature or signature != computed_signature:
        return HttpResponse('Invalid signature', status=401)
    
    # Process webhook
    payload = request.json
    process_webhook_event(payload)
    
    # Return 200 OK (MUST respond within 60 seconds)
    return HttpResponse(status=200)
```

### **Responding to Webhooks**

**Requirements:**
- ✅ Return **200 HTTP status code**
- ✅ Respond within **60 seconds** (timeout)
- ✅ Any other status = failure (will retry)

**Webhook Retries:**
- Enable retries in dashboard
- 3 retry attempts
- 30-minute interval between retries

### **Best Practices**

#### **1. Always Verify Critical Transaction Data**

```python
# Before giving value, verify with Flutterwave API
payload = request.json
response = flutterwave.Transaction.verify(id=payload['data']['id'])

if (
    response.data.status == "successful"
    and response.data.amount == expected_amount
    and response.data.currency == expected_currency
    and response.data.tx_ref == expected_reference
):
    # Success! Confirm customer's payment
    confirm_order()
else:
    # Inform customer payment failed
    notify_failure()
```

#### **2. Don't Rely Solely on Webhooks**

Set up a background job to poll pending transactions:

```python
# Poll every hour for pending transactions
def poll_pending_transactions():
    pending = PaymentTransaction.objects.filter(status='pending')
    for tx in pending:
        response = flutterwave.Transaction.verify(id=tx.provider_reference)
        if response.data.status != 'pending':
            update_transaction_status(tx, response.data.status)
```

#### **3. Be Idempotent**

Record processed events to avoid duplicates:

```python
payload = request.json
existing_event = PaymentEvent.objects.filter(id=payload['id']).first()

if existing_event and existing_event.status == payload['data']['status']:
    # Status hasn't changed - duplicate event
    return HttpResponse(status=200)

# Record and process
PaymentEvent.objects.create(
    id=payload['id'],
    status=payload['data']['status'],
    data=payload
)
process_event(payload)
```

---

## 🔁 Idempotency

### **Overview**

Prevent duplicate transactions by including an idempotency key in POST requests.

### **Usage**

```bash
curl --request POST \
  --url 'https://developersandbox-api.flutterwave.com/customers' \
  --header 'Authorization: Bearer {{YOUR_ACCESS_TOKEN}}' \
  --header 'Content-Type: application/json' \
  --header 'X-Idempotency-Key: {{YOUR_UNIQUE_IDEMPOTENCY_KEY}}' \
  --data '{
     "email": "james@example.com"
  }'
```

### **Behavior**

- Same key = same response (no duplicate created)
- Response includes `X-Idempotency-Cache-Hit: true` for cached responses
- Use **UUID** for uniqueness

### **Best Practices**

1. ✅ Always use idempotency keys for:
   - Transaction creation
   - Transfers
   - Customer creation
   - Refunds

2. ✅ Use UUID strings:
   ```python
   import uuid
   idempotency_key = str(uuid.uuid4())
   ```

3. ✅ Safe to retry with same key on:
   - Network errors
   - 5xx status codes

---

## 🧪 Testing

### **Overview**

Use `X-Scenario-Key` header to simulate different test scenarios in sandbox.

**Note:** Test data archived after 30 days.

### **Card Testing**

#### **Scenario Format**
```
scenario:<value>&issuer:<value>
```

- `scenario` = authentication flow
- `issuer` = processor response

**Default:** No `X-Scenario-Key` = `noauth` flow

#### **Supported Scenarios**

| Scenario | Meaning |
|----------|---------|
| `auth_pin` | Mock PIN authentication (PIN + OTP) |
| `auth_pin_3ds` | PIN → 3DS failover |
| `auth_3ds` | 3DS authentication (redirect URL) |
| `auth_avs` | AVS flow (billing address) |

#### **Mock Issuer Responses**

```
approved, declined, insufficient_funds, expired_card, 
incorrect_pin, invalid_cvv, fraud_suspected, etc.
```

**Full list:** 40+ issuer response codes available

#### **Example: Successful 3DS**

```bash
curl --request POST \
  --url 'https://developersandbox-api.flutterwave.com/charges' \
  --header 'Authorization: Bearer {{TOKEN}}' \
  --header 'X-Scenario-Key: scenario:auth_3ds&issuer:approved' \
  --data '{}'
```

#### **Example: Incorrect PIN**

```bash
curl --request POST \
  --url 'https://developersandbox-api.flutterwave.com/charges' \
  --header 'Authorization: Bearer {{TOKEN}}' \
  --header 'X-Scenario-Key: scenario:auth_pin&issuer:incorrect_pin' \
  --data '{
    "amount": 1000,
    "currency": "NGN",
    "reference": "test-ref-123"
  }'
```

### **Mobile Money Testing**

#### **Two Flows:**

1. **Default:** Notification on mobile device (no header needed)
2. **Redirect:** Authorization page

```bash
# Redirect flow
curl --request POST \
  --url 'https://developersandbox-api.flutterwave.com/charges' \
  --header 'Authorization: Bearer {{TOKEN}}' \
  --header 'X-Scenario-Key: scenario:auth_redirect' \
  --data '{}'
```

### **Transfer Testing**

#### **Available Scenarios:**

```
successful, insufficient_balance, invalid_currency,
invalid_amount, account_not_found, limit_exceeded, etc.
```

#### **Example: Successful Transfer**

```bash
curl --request POST \
  --url 'https://developersandbox-api.flutterwave.com/transfers' \
  --header 'Authorization: Bearer {{TOKEN}}' \
  --header 'X-Scenario-Key: scenario:successful' \
  --data '{
    "amount": 3500,
    "currency": "USD"
  }'
```

#### **Example: Insufficient Balance**

```bash
curl --request POST \
  --url 'https://developersandbox-api.flutterwave.com/transfers' \
  --header 'Authorization: Bearer {{TOKEN}}' \
  --header 'X-Scenario-Key: scenario:insufficient_balance' \
  --data '{}'
```

**Note:** Without `X-Scenario-Key`, transfer stays pending (no webhook).

---

## 🏦 Bank Transfers

### **Overview**

Transfer funds from Flutterwave balance to bank accounts (local or international).

### **Prerequisites**

1. ✅ Whitelist IP addresses
2. ✅ Sufficient balance (fund via collections or wallet-to-wallet)

### **Payout Flow**

```
1. Initiate Payout → 2. Verify Payout
```

### **Initiate Payout**

```bash
curl --request POST \
  --url 'https://developersandbox-api.flutterwave.com/direct-transfers' \
  --header 'Authorization: Bearer {{TOKEN}}' \
  --header 'Content-Type: application/json' \
  --header 'X-Trace-Id: {{TRACE_ID}}' \
  --header 'X-Idempotency-Key: {{IDEMPOTENCY_KEY}}' \
  --data '{
    "action": "instant",
    "type": "bank",
    "reference": "REF-UNIQUE-123",
    "narration": "Testing transfers",
    "callback_url": "https://company.com/callback",
    "payment_instruction": {
      "amount": {
        "value": 1000,
        "applies_to": "destination_currency"
      },
      "source_currency": "USD",
      "destination_currency": "ZAR",
      "recipient": {
        "bank": {
          "account_number": "123456789",
          "name": "Standard Bank",
          "swift_code": "SBZA",
          "routing_number": "062123"
        },
        "name": {
          "first": "John",
          "last": "Doe"
        },
        "email": "user@example.com",
        "phone": {
          "country_code": "27",
          "number": "821234567"
        },
        "address": {
          "line1": "123 Main St",
          "city": "Johannesburg",
          "country": "ZA",
          "postal_code": "2000"
        }
      }
    }
  }'
```

### **Response**

```json
{
  "status": "success",
  "message": "Transfer created",
  "data": {
    "id": "trf_HHB2Yrc3LUyooR",
    "type": "bank",
    "action": "instant",
    "reference": "REF-UNIQUE-123",
    "status": "NEW",
    "source_currency": "USD",
    "destination_currency": "ZAR",
    "amount": {"value": 1000},
    "recipient": {
      "type": "bank",
      "id": "rcb_v3jeBmSUxC",
      "bank": {
        "account_number": "123456789",
        "name": "Standard Bank"
      }
    }
  }
}
```

**Note:** `data.status` = `NEW` (not yet completed)

### **Verify Payout**

#### **Method 1: Webhooks (Recommended)**

```json
{
  "webhook_id": "wbk_rp0bjKyAWA52ViM8xlZ0",
  "type": "transfer.disburse",
  "data": {
    "id": "trf_yMZATJ11yVPNkZ",
    "status": "SUCCESSFUL",
    "amount": 50000,
    "fee": {"currency": "ZAR", "value": 500},
    "debit_information": {
      "actual_debit_amount": 50000,
      "rate_used": 0.00123,
      "vat": 3750
    }
  }
}
```

#### **Method 2: Callback URL**

Include `callback_url` in request → POST on completion

#### **Method 3: Manual Query**

```bash
curl --request GET \
  --url 'https://developersandbox-api.flutterwave.com/transfers/trf_HHB2Yrc3LUyooR' \
  --header 'Authorization: Bearer {{TOKEN}}'
```

### **Transfer Types**

| Type | Description |
|------|-------------|
| `instant` | Immediate processing |
| `deferred` | Process later (specify time) |
| `scheduled` | Scheduled for specific date/time |

---

## 📱 Mobile Money Transfers

### **Overview**

Transfer funds to mobile money wallets (M-Pesa, MTN MoMo, Airtel Money, etc.)

### **Initiate Payout**

```bash
curl --request POST \
  --url 'https://developersandbox-api.flutterwave.com/direct-transfers' \
  --header 'Authorization: Bearer {{TOKEN}}' \
  --header 'Content-Type: application/json' \
  --header 'X-Trace-Id: {{TRACE_ID}}' \
  --header 'X-Idempotency-Key: {{IDEMPOTENCY_KEY}}' \
  --data '{
    "action": "instant",
    "type": "mobile_money",
    "reference": "REF-MOMO-123",
    "narration": "M-Pesa payout",
    "payment_instruction": {
      "source_currency": "NGN",
      "destination_currency": "KES",
      "amount": {
        "value": 1000,
        "applies_to": "destination_currency"
      },
      "recipient": {
        "name": {
          "first": "John",
          "last": "Doe"
        },
        "mobile_money": {
          "network": "MPS",
          "msisdn": "254701234567"
        }
      }
    }
  }'
```

**Important:**
- ✅ `msisdn` must include country code (e.g., `254` for Kenya)
- ✅ For XAF/XOF, include `country` field explicitly

### **Response**

```json
{
  "status": "success",
  "message": "Transfer created",
  "data": {
    "id": "trf_5JnyBhdTdj42zA",
    "type": "mobile_money",
    "status": "NEW",
    "recipient": {
      "type": "mobile_money",
      "mobile_money": {
        "network": "MTN",
        "msisdn": "2339012345678"
      }
    }
  }
}
```

### **Verify Payout**

Same 3 methods as bank transfers:
1. Webhooks (recommended)
2. Callback URL
3. Manual query

### **Completion Times**

| Method | Time |
|--------|------|
| Mobile Money | 3-5 days |
| Bank Account | 24 hours |
| Card | 3-15 days |

---

## 💰 Refunds

### **Overview**

Process full or partial refunds to customers.

### **Why Refunds Happen**

- Customer dissatisfaction
- Accidental overpayment
- Out-of-stock items
- Order cancellation

### **Initiate Refund**

```bash
curl --request POST \
  --url 'https://developersandbox-api.flutterwave.com/refunds' \
  --header 'Authorization: Bearer {{TOKEN}}' \
  --header 'Content-Type: application/json' \
  --header 'X-Trace-Id: {{TRACE_ID}}' \
  --header 'X-Idempotency-Key: {{IDEMPOTENCY_KEY}}' \
  --data '{
    "amount": 2000,
    "reason": "duplicate",
    "charge_id": "chg_Jwb2Y7ZbJQ"
  }'
```

### **Response**

```json
{
  "message": "Refund Initiated",
  "data": {
    "id": "rfd_eHwAkSdZ48",
    "amount_refunded": 2000,
    "reason": "duplicate",
    "status": "completed",
    "charge_id": "chg_Jwb2Y7ZbJQ",
    "created_datetime": "2025-02-13T12:12:22.013Z"
  }
}
```

### **Refund Status Flow**

```
new → pending → succeeded/failed
```

### **Partial Refunds**

- ✅ Multiple partial refunds allowed
- ✅ Sum must not exceed original amount
- ✅ Deducted from balance or next settlement

### **Track Refund Status**

1. **Callback URL:** Include in request
2. **Manual Check:** Query refund endpoint
3. **Webhooks:** Automatic notifications

### **View Refund History**

```bash
curl --request GET \
  --url 'https://developersandbox-api.flutterwave.com/refunds?page=1&size=10' \
  --header 'Authorization: Bearer {{TOKEN}}'
```

**Filters:**
- `page`: Page number
- `from`: Start date
- `to`: End date
- `size`: Results per page

---

## ✅ Best Practices

### **Security**

1. ✅ Store credentials as environment variables
2. ✅ Never commit keys to Git
3. ✅ Use webhook signature verification
4. ✅ Verify transaction data before giving value
5. ✅ Use HTTPS for all callbacks

### **Reliability**

1. ✅ Implement idempotency for all POST requests
2. ✅ Use webhooks + polling (don't rely solely on webhooks)
3. ✅ Handle retries gracefully
4. ✅ Log all webhook events
5. ✅ Respond to webhooks within 60 seconds

### **Testing**

1. ✅ Test all scenarios (success, failure, edge cases)
2. ✅ Use sandbox credentials for development
3. ✅ Test webhook signature verification
4. ✅ Test idempotency (retry with same key)
5. ✅ Archive test data after 30 days

### **Production**

1. ✅ Rotate API keys every 90 days
2. ✅ Monitor webhook delivery rates
3. ✅ Set up alerts for failed payments
4. ✅ Enable webhook retries
5. ✅ Use separate credentials for prod/sandbox

---

## 📞 Support & Resources

### **Documentation**
- Main Docs: https://developer.flutterwave.com/
- API Reference: https://developer.flutterwave.com/reference
- Status Page: https://status.flutterwave.com/

### **Dashboard**
- Sandbox: https://developersandbox.flutterwave.com/
- Production: https://app.flutterwave.com/

### **Test Credentials**

**Card:**
- Number: `5531 8866 5214 2950`
- CVV: `564`
- Expiry: `09/32`
- PIN: `3310`
- OTP: `12345`

**M-Pesa:**
- Phone: `254708374149`
- PIN: Sent via SMS

---

**Documentation:** `/home/tk/lms-prod/FLUTTERWAVE_COMPLETE_GUIDE_V4.md`  
**Last Updated:** March 17, 2026  
**API Version:** v4  
**Status:** ✅ **PRODUCTION READY**
