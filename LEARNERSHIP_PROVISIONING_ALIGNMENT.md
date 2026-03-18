# Learnership Provisioning Alignment with Sales Admin

## Overview

This document describes how the learnership enrollment provisioning has been aligned with the Sales Admin workflow to ensure proper tracking of provisional enrollments.

## Architecture

### Models Involved

1. **`ProvisionalEnrollment`** (`apps.enrollments`)
   - **Source of truth** for Sales Admin dashboard
   - Tracks provisional status for cash payments and learnership prerequisite verification
   - Used by admin views: `verify_provisional_enrollment`, `activate_cash_enrollment`
   - Status values: `cash_pending`, `provisional`, `confirmed`, `rejected`, `refunded`, `expired`

2. **`LearnershipEnrollment`** (`apps.learnerships`)
   - Holds **SETA compliance data** (demographics, employment, next of kin, etc.)
   - Used by instructors and learnership managers
   - Status values: `provisional`, `payment_pending`, `confirmed`, `rejected`, etc.

3. **`Enrollment`** (`apps.payments`)
   - Generic enrollment model linking all pathways
   - Updated for cash payment verification workflow

## Provisioning Flow

### 1. Payment Success (Webhook)

```
PaymentTransaction (SUCCESSFUL)
    ↓
PaymentService._provision_enrollment()
    ↓
┌─────────────────────────────────────────────────────────────┐
│ 1. ProvisionalEnrollment (Sales Admin source of truth)      │
│    - status: 'provisional'                                  │
│    - enrollment_type: 'learnership'                         │
│    - Linked via payment_transaction                         │
│                                                             │
│ 2. LearnershipEnrollment (SETA compliance)                  │
│    - status: EnrollmentStatus.PROVISIONAL                   │
│    - payment_status: 'pending'                              │
│    - All SETA data from checkout metadata                   │
│    - Linked via payment_transaction                         │
└─────────────────────────────────────────────────────────────┘
```

### 2. Sales Admin Verification Workflows

#### A. Prerequisite Verification (`verify_provisional_enrollment`)

**When:** Admin reviews uploaded prerequisites

**Action:** CONFIRM
```python
ProvisionalEnrollment.status = 'confirmed'
ProvisionalEnrollment.prerequisites_verified = True
    ↓
LearnershipEnrollment.status = CONFIRMED
LearnershipEnrollment.prerequisites_verified = True
LearnershipEnrollment.confirmed_at = timezone.now()
```

**Action:** REJECT
```python
ProvisionalEnrollment.status = 'rejected'
    ↓
LearnershipEnrollment.status = REJECTED
LearnershipEnrollment.payment_status = 'refunded'
```

#### B. Cash Payment Verification (`verify_payment`)

**When:** Student pays cash at office

**Action:** VERIFIED
```python
PaymentReference.status = 'verified'
ProvisionalEnrollment.status = 'confirmed'
    ↓
LearnershipEnrollment.payment_status = 'paid'
LearnershipEnrollment.amount_paid = transaction.amount
# Status remains 'provisional' until prerequisites verified
```

**Action:** REJECTED
```python
PaymentReference.status = 'cancelled'
ProvisionalEnrollment.status = 'rejected'
    ↓
LearnershipEnrollment.status = REJECTED
LearnershipEnrollment.payment_status = 'refunded'
```

#### C. Admin Action: Activate Cash Enrollment

**When:** Bulk activation of cash pending enrollments

```python
ProvisionalEnrollment.status = 'provisional'  # cash_pending → provisional
    ↓
LearnershipEnrollment.payment_status = 'paid'
LearnershipEnrollment.amount_paid = transaction.amount
```

#### D. Admin Action: Confirm Learnership

**When:** Bulk confirmation after prerequisite verification

```python
ProvisionalEnrollment.prerequisites_verified = True
ProvisionalEnrollment.status = 'confirmed'
    ↓
LearnershipEnrollment.status = CONFIRMED
LearnershipEnrollment.prerequisites_verified = True
LearnershipEnrollment.confirmed_at = timezone.now()
```

#### E. Admin Action: Reject and Refund

**When:** Bulk rejection due to prerequisites not met

```python
ProvisionalEnrollment.reject_and_refund(reason)
    ↓
LearnershipEnrollment.status = REJECTED
LearnershipEnrollment.payment_status = 'refunded'
```

## Key Design Decisions

### 1. ProvisionalEnrollment as Source of Truth

**Rationale:** The Sales Admin dashboard queries `ProvisionalEnrollment` to show:
- Pending cash payments
- Learnerships awaiting prerequisite verification
- Expiry tracking

**Implementation:** All admin views and actions work primarily with `ProvisionalEnrollment`.

### 2. Dual Record Creation

**Rationale:** 
- `ProvisionalEnrollment` tracks payment/verification status
- `LearnershipEnrollment` holds SETA compliance data

**Implementation:** Both records created on payment success, linked via `payment_transaction`.

### 3. Synchronized Updates

**Rationale:** Prevent state fragmentation where a student is "confirmed" in one system but "provisional" in another.

**Implementation:** All admin actions update both records atomically.

## Data Flow Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│                    PAYMENT SUCCESS (Webhook)                     │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│              PaymentService._provision_enrollment()              │
└──────────────────────────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────┴─────────────────────┐
        ↓                                           ↓
┌───────────────────┐                   ┌───────────────────────┐
│ Provisional       │                   │ Learnership           │
│ Enrollment        │                   │ Enrollment            │
│───────────────────│                   │───────────────────────│
│ status:           │                   │ status: PROVISIONAL   │
│   'provisional'   │                   │ payment_status:       │
│ enrollment_type:  │                   │   'pending'           │
│   'learnership'   │                   │                       │
│ payment_transaction│                  │ SETA Data:            │
│ (FK)              │                   │ - Demographics        │
│                   │                   │ - Employment          │
│ Verification      │                   │ - Next of Kin         │
│ Tracking:         │                   │ - Medical             │
│ - prerequisites_  │                   │ - Banking             │
│   verified        │                   │ - Declarations        │
│ - verified_by     │                   │                       │
│ - verified_at     │                   │ payment_transaction   │
│ - verification_   │                   │ (FK - same as above)  │
│   notes           │                   │                       │
└───────────────────┘                   └───────────────────────┘
        ↓                                           ↓
        └─────────────────────┬─────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    SALES ADMIN ACTIONS                           │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ verify_provisional_enrollment()                         │    │
│  │ - Confirms/rejects prerequisites                        │    │
│  │ - Updates BOTH records                                  │    │
│  └─────────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ verify_payment()                                        │    │
│  │ - Verifies cash payments                                │    │
│  │ - Updates payment_status in LearnershipEnrollment       │    │
│  └─────────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ Admin Actions (bulk)                                    │    │
│  │ - activate_cash_enrollment                              │    │
│  │ - confirm_learnership_enrollment                        │    │
│  │ - reject_and_refund                                     │    │
│  └─────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────┴─────────────────────┐
        ↓                                           ↓
┌───────────────────┐                   ┌───────────────────────┐
│ Provisional       │                   │ Learnership           │
│ Enrollment        │                   │ Enrollment            │
│───────────────────│                   │───────────────────────│
│ status: 'confirmed'                   │ status: CONFIRMED     │
│ prerequisites_    │                   │ payment_status: 'paid'│
│   verified: True  │                   │ prerequisites_verified│
│                   │                   │   : True              │
│                   │                   │ confirmed_at: now     │
└───────────────────┘                   └───────────────────────┘
```

## Testing

Run the gap analysis test to verify provisioning:

```bash
venv_new/bin/python3 test_gap_analysis.py
```

Expected output:
```
✅ OK: Both ProvisionalEnrollment and LearnershipEnrollment were created.
   LearnershipEnrollment status: provisional
```

## Files Modified

1. `backend/apps/payments/services/payment_service.py`
   - Updated `_provision_enrollment()` to create both records

2. `backend/apps/payments/admin_views.py`
   - `verify_provisional_enrollment()` - syncs both records
   - `verify_payment()` - updates LearnershipEnrollment payment status

3. `backend/apps/enrollments/admin.py`
   - `activate_cash_enrollment()` - syncs payment status
   - `confirm_learnership_enrollment()` - syncs confirmation
   - `reject_and_refund()` - syncs rejection

## Benefits

1. **No Data Loss:** SETA compliance data captured immediately on payment
2. **Sales Admin Alignment:** ProvisionalEnrollment remains source of truth
3. **State Synchronization:** Both records always in sync
4. **Audit Trail:** All changes tracked in both systems
5. **Flexible Workflow:** Admin can verify payment and prerequisites independently
