# EFT/Bank Transfer API Documentation

**Version:** 1.0.0  
**Date:** March 13, 2026  
**Base URL:** `/api/v1/payments/eft/`

---

## Table of Contents

1. [Overview](#overview)
2. [Authentication](#authentication)
3. [Customer Endpoints](#customer-endpoints)
4. [Admin Endpoints](#admin-endpoints)
5. [Error Responses](#error-responses)
6. [Webhooks](#webhooks)
7. [Testing](#testing)

---

## Overview

The EFT (Electronic Funds Transfer) API enables customers to make bank transfer payments and allows administrators to verify and manage these payments.

### Payment Flow

```
Customer                          Backend                        Admin
   |                                 |                              |
   |--1. Initiate EFT Payment------->|                              |
   |<--Reference & Bank Details------|                              |
   |                                 |                              |
   |--2. Make Bank Transfer--------->| (External: Banking System)   |
   |                                 |                              |
   |--3. Submit Bank Details (Opt)-->|                              |
   |--4. Upload POP (Optional)------>|                              |
   |                                 |                              |
   |                                 |--5. Pending Verification---->|
   |                                 |                              |
   |                                 |--6. Admin Verifies---------->|
   |<--Payment Confirmed-------------|                              |
   |                                 |                              |
```

### Status Lifecycle

```
PENDING → SUCCESSFUL (verified by admin)
PENDING → FAILED (rejected by admin)
PENDING → EXPIRED (72-hour timeout)
```

---

## Authentication

### Customer Endpoints
Most customer-facing endpoints are **public** (no authentication required) to allow guest checkout.

### Admin Endpoints
All admin endpoints require:
- Authentication via Bearer token
- User role: `admin`, `payment_admin`, or `executive_admin`

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

---

## Customer Endpoints

### 1. Initiate EFT Payment

**Endpoint:** `POST /api/v1/payments/eft/initiate/`

**Authentication:** Not required (public)

**Request Body:**
```json
{
  "program_id": "123",
  "type": "masterclass",
  "amount": 1500.00,
  "currency": "ZAR",
  "country": "ZA",
  "metadata": {
    "enrollment_type": "masterclass",
    "program_title": "Advanced Business Management"
  },
  "individual_details": {
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone": "+27123456789"
  },
  "corporate_details": {
    "company_name": "Acme Corp",
    "contact_email": "finance@acme.com"
  }
}
```

**Response (200 OK):**
```json
{
  "status": "pending",
  "reference": "EFT-20260313-123456",
  "transaction_id": 12345,
  "amount": 1500.00,
  "currency": "ZAR",
  "bank_details": {
    "bank_name": "FNB Business",
    "account_number": "123456789",
    "account_name": "HosiTech LMS (Pty) Ltd",
    "branch_code": "250655",
    "account_type": "Current Account",
    "reference": "EFT-20260313-123456"
  },
  "expires_at": "2026-03-16T10:00:00Z",
  "instructions": [
    "Copy the bank details provided",
    "Open your banking app or visit a branch",
    "Make a transfer for the exact amount",
    "Use reference number: EFT-20260313-123456",
    "Payment will be verified within 24-72 hours",
    "You will receive email confirmation once verified"
  ],
  "next_steps": {
    "make_payment": "Transfer the amount using the bank details provided",
    "submit_proof": "Optionally upload proof of payment for faster verification",
    "wait_verification": "Wait for payment verification (24-72 hours)"
  }
}
```

**Error Responses:**
- `400 Bad Request` - Invalid amount or missing required fields
- `500 Internal Server Error` - Failed to initiate payment

---

### 2. Submit Bank Details

**Endpoint:** `POST /api/v1/payments/eft/submit-bank-details/`

**Authentication:** Not required (public)

**Description:** Submit customer's bank account details for faster verification (optional).

**Request Body:**
```json
{
  "reference": "EFT-20260313-123456",
  "bank_name": "FNB",
  "account_number": "987654321",
  "account_holder": "John Doe",
  "branch_code": "250655"
}
```

**Response (200 OK):**
```json
{
  "status": "success",
  "message": "Bank details submitted successfully",
  "reference": "EFT-20260313-123456"
}
```

**Error Responses:**
- `400 Bad Request` - Missing required fields
- `404 Not Found` - Transaction not found
- `500 Internal Server Error` - Failed to submit details

---

### 3. Check EFT Status

**Endpoint:** `GET /api/v1/payments/eft/status/<reference>/`

**Authentication:** Not required (public)

**Response (200 OK):**
```json
{
  "status": "pending",
  "reference": "EFT-20260313-123456",
  "transaction_id": 12345,
  "amount": 1500.00,
  "currency": "ZAR",
  "created_at": "2026-03-13T10:00:00Z",
  "updated_at": "2026-03-13T10:00:00Z",
  "expires_at": "2026-03-16T10:00:00Z",
  "time_remaining": "48 hours",
  "verified": false,
  "verified_at": null,
  "enrollment_status": "provisional",
  "is_expired": false,
  "bank_details_submitted": true,
  "bank_details_submitted_at": "2026-03-13T11:00:00Z"
}
```

**Status Values:**
- `pending` - Awaiting payment/verification
- `successful` - Payment verified, enrollment activated
- `failed` - Payment rejected
- `expired` - 72-hour timeout exceeded

**Error Responses:**
- `404 Not Found` - Transaction not found
- `500 Internal Server Error` - Failed to check status

---

### 4. Upload Proof of Payment

**Endpoint:** `POST /api/v1/payments/eft/upload-pop/<reference>/`

**Authentication:** Not required (public)

**Content-Type:** `multipart/form-data`

**Request:**
- `file` (required): PDF, JPG, or PNG file (max 5MB)

**Response (200 OK):**
```json
{
  "status": "success",
  "message": "Proof of payment uploaded successfully",
  "reference": "EFT-20260313-123456",
  "file_url": "/media/pop/EFT-20260313-123456.pdf"
}
```

**Error Responses:**
- `400 Bad Request` - No file uploaded, invalid file type, or file too large
- `404 Not Found` - Transaction not found
- `500 Internal Server Error` - Failed to upload file

---

## Admin Endpoints

### 5. Get Pending EFT Payments

**Endpoint:** `GET /api/v1/payments/eft/admin/pending/`

**Authentication:** Required (`admin`, `payment_admin`, `executive_admin`)

**Query Parameters:**
- `page` (int, default: 1) - Page number
- `page_size` (int, default: 50) - Items per page
- `search` (string) - Search by reference, email, or name
- `date_from` (string) - Filter by date from (YYYY-MM-DD)
- `date_to` (string) - Filter by date to (YYYY-MM-DD)
- `min_amount` (float) - Minimum amount filter
- `max_amount` (float) - Maximum amount filter

**Response (200 OK):**
```json
{
  "count": 125,
  "next": "/api/v1/payments/eft/admin/pending/?page=2&page_size=50",
  "previous": null,
  "results": [
    {
      "id": 12345,
      "reference": "EFT-20260313-123456",
      "amount": 1500.00,
      "currency": "ZAR",
      "customer_name": "John Doe",
      "customer_email": "john@example.com",
      "customer_phone": "+27123456789",
      "program_type": "masterclass",
      "program_id": "123",
      "program_title": "Advanced Business Management",
      "created_at": "2026-03-13T10:00:00Z",
      "expires_at": "2026-03-16T10:00:00Z",
      "time_remaining": "48 hours",
      "is_expired": false,
      "bank_details_submitted": true,
      "proof_of_payment_uploaded": true,
      "proof_of_payment_url": "/media/pop/EFT-20260313-123456.pdf"
    }
  ],
  "filters": {
    "search": "john",
    "date_from": "2026-03-01",
    "date_to": "2026-03-31",
    "min_amount": null,
    "max_amount": null
  }
}
```

**Error Responses:**
- `403 Forbidden` - Insufficient permissions
- `500 Internal Server Error` - Failed to fetch data

---

### 6. Verify EFT Payment

**Endpoint:** `POST /api/v1/payments/eft/admin/verify/`

**Authentication:** Required (`admin`, `payment_admin`, `executive_admin`)

**Request Body:**
```json
{
  "reference": "EFT-20260313-123456",
  "verified_amount": 1500.00,
  "notes": "Verified against bank statement"
}
```

**Response (200 OK):**
```json
{
  "status": "success",
  "message": "Payment verified successfully",
  "reference": "EFT-20260313-123456",
  "enrollment_activated": true,
  "enrollment_id": 12345,
  "verified_at": "2026-03-13T14:30:00Z"
}
```

**Error Responses:**
- `400 Bad Request` - Payment already verified
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Transaction not found
- `500 Internal Server Error` - Failed to verify payment

---

### 7. Reject EFT Payment

**Endpoint:** `POST /api/v1/payments/eft/admin/reject/`

**Authentication:** Required (`admin`, `payment_admin`, `executive_admin`)

**Request Body:**
```json
{
  "reference": "EFT-20260313-123456",
  "rejection_reason": "Amount does not match. Expected R1500.00, received R1400.00"
}
```

**Response (200 OK):**
```json
{
  "status": "success",
  "message": "Payment rejected",
  "reference": "EFT-20260313-123456",
  "rejection_reason": "Amount does not match. Expected R1500.00, received R1400.00"
}
```

**Error Responses:**
- `400 Bad Request` - Missing rejection reason
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Transaction not found
- `500 Internal Server Error` - Failed to reject payment

---

### 8. Get EFT Statistics

**Endpoint:** `GET /api/v1/payments/eft/admin/statistics/`

**Authentication:** Required (`admin`, `payment_admin`, `executive_admin`)

**Query Parameters:**
- `date_from` (string) - Filter by date from (YYYY-MM-DD)
- `date_to` (string) - Filter by date to (YYYY-MM-DD)

**Response (200 OK):**
```json
{
  "total_pending": 45,
  "total_pending_amount": 67500.00,
  "total_verified_today": 12,
  "total_verified_amount_today": 18000.00,
  "total_rejected_today": 3,
  "average_verification_time_hours": 28.5,
  "expiry_rate": 0.05,
  "bank_details_submission_rate": 0.65,
  "pop_upload_rate": 0.35,
  "total_transactions": 250
}
```

**Field Descriptions:**
- `total_pending` - Number of pending EFT payments
- `total_pending_amount` - Total amount pending (in currency)
- `total_verified_today` - Payments verified today
- `total_verified_amount_today` - Amount verified today
- `total_rejected_today` - Payments rejected today
- `average_verification_time_hours` - Average time to verify (hours)
- `expiry_rate` - Percentage of payments that expired (0.0-1.0)
- `bank_details_submission_rate` - Percentage with bank details submitted
- `pop_upload_rate` - Percentage with proof of payment uploaded

**Error Responses:**
- `403 Forbidden` - Insufficient permissions
- `500 Internal Server Error` - Failed to fetch statistics

---

### 9. EFT Verification Dashboard

**Endpoint:** `GET /api/v1/payments/admin/eft/dashboard/`

**Authentication:** Required (`admin`, `payment_admin`, `executive_admin`)

**Description:** Comprehensive dashboard data for EFT verification interface.

**Response (200 OK):**
```json
{
  "statistics": {
    "total_pending": 45,
    "total_pending_amount": 67500.00,
    "total_verified_today": 12,
    "total_rejected_today": 3
  },
  "pending_payments": [
    {
      "id": 12345,
      "reference": "EFT-20260313-123456",
      "amount": 1500.00,
      "currency": "ZAR",
      "customer_name": "John Doe",
      "customer_email": "john@example.com",
      "program_type": "masterclass",
      "created_at": "2026-03-13T10:00:00Z",
      "expires_at": "2026-03-16T10:00:00Z",
      "time_remaining": "48 hours",
      "is_expired": false,
      "bank_details_submitted": true,
      "proof_of_payment_uploaded": true,
      "proof_of_payment_url": "/media/pop/EFT-20260313-123456.pdf"
    }
  ]
}
```

---

### 10. Admin Verify EFT (Alternative)

**Endpoint:** `POST /api/v1/payments/admin/eft/verify/<reference>/`

**Authentication:** Required (`admin`, `payment_admin`, `executive_admin`)

**Request Body:**
```json
{
  "notes": "Verified against bank statement"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Payment verified successfully",
  "reference": "EFT-20260313-123456",
  "enrollment_id": 12345
}
```

---

### 11. Admin Reject EFT (Alternative)

**Endpoint:** `POST /api/v1/payments/admin/eft/reject/<reference>/`

**Authentication:** Required (`admin`, `payment_admin`, `executive_admin`)

**Request Body:**
```json
{
  "reason": "Amount does not match"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Payment rejected",
  "reference": "EFT-20260313-123456"
}
```

---

## Error Responses

### Standard Error Format

```json
{
  "error": "Error message description"
}
```

### HTTP Status Codes

| Code | Description | Common Causes |
|------|-------------|---------------|
| 200 | OK | Request successful |
| 400 | Bad Request | Invalid input, missing fields |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Transaction/reference not found |
| 500 | Internal Server Error | Server error, database issue |

---

## Webhooks

### Payment Verification Webhook (Future)

When an EFT payment is verified by admin, a webhook can be sent to external systems.

**Payload:**
```json
{
  "event": "eft.payment.verified",
  "reference": "EFT-20260313-123456",
  "transaction_id": 12345,
  "amount": 1500.00,
  "currency": "ZAR",
  "verified_at": "2026-03-13T14:30:00Z",
  "verified_by": "admin@example.com",
  "enrollment_id": 12345,
  "enrollment_status": "confirmed"
}
```

---

## Testing

### Test Reference Numbers

Use these reference patterns for testing:
- `EFT-TEST-000001` - Successful payment simulation
- `EFT-TEST-000002` - Failed payment simulation
- `EFT-TEST-000003` - Expired payment simulation

### Sandbox Mode

Set the following environment variables for sandbox testing:

```bash
# Company Bank Details (Test)
COMPANY_BANK_NAME="FNB Business Test"
COMPANY_ACCOUNT_NUMBER="123456789"
COMPANY_ACCOUNT_NAME="HosiTech LMS Test (Pty) Ltd"
COMPANY_BRANCH_CODE="250655"

# Ozow Test Mode
OZOW_SANDBOX=True
OZOW_SITE_CODE="TEST_SITE"
OZOW_PRIVATE_KEY="test_private_key"
```

### cURL Examples

**Initiate EFT Payment:**
```bash
curl -X POST https://api.hosiacademy.africa/api/v1/payments/eft/initiate/ \
  -H "Content-Type: application/json" \
  -d '{
    "program_id": "123",
    "type": "masterclass",
    "amount": 1500.00,
    "currency": "ZAR",
    "country": "ZA",
    "individual_details": {
      "full_name": "Test User",
      "email": "test@example.com"
    }
  }'
```

**Check Payment Status:**
```bash
curl -X GET https://api.hosiacademy.africa/api/v1/payments/eft/status/EFT-20260313-123456/
```

**Admin Verify Payment:**
```bash
curl -X POST https://api.hosiacademy.africa/api/v1/payments/eft/admin/verify/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "reference": "EFT-20260313-123456",
    "notes": "Test verification"
  }'
```

---

## Rate Limiting

- **Customer Endpoints:** 100 requests per minute per IP
- **Admin Endpoints:** 500 requests per minute per user

---

## Support

**Technical Issues:**  
- Email: support@hosiacademy.africa
- Phone: +27 12 345 6789

**API Documentation:**  
- Internal: `/docs/api/eft`
- External: https://developers.hosiacademy.africa

---

**Last Updated:** March 13, 2026  
**Version:** 1.0.0
