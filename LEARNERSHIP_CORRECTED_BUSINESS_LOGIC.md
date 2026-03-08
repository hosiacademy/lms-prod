# Learnerships Enrollment - CORRECT Business Logic Implementation

## Overview

The learnerships enrollment system has been corrected to follow the **actual business logic** for learnerships, which is fundamentally different from masterclasses and other training pathways.

---

## Critical Business Logic Corrections

### ✅ What Was Wrong Before

1. **Payment logic was oversimplified** - Only had "upfront" vs "installments"
2. **No cash payment option** - Missing the "pay at office" pathway used in other training pathways
3. **Prerequisites and payment were conflated** - Didn't allow students to upload prerequisites while payment was pending
4. **No debit order tracking** - Missing debit order reference, start date, and active status
5. **No admin fee** - Installment plan should include an admin fee

### ✅ Correct Business Logic

#### Payment Options (3 Types)

1. **Full Payment (Upfront)**
   - Pay entire amount before course start
   - Status: `pending` → `paid`
   - Can upload prerequisites while payment processing

2. **Deposit + Debit Order (Installments)**
   - Pay admin fee (5%) + deposit (30%) now
   - Monthly debit order for remainder
   - Status: `partial_paid` → `debit_order_active`
   - Can upload prerequisites while debit order being set up

3. **Cash at Office**
   - Promise to pay at office within 14 days
   - Status: `cash_promise` → `paid` (when cash received)
   - **Can upload prerequisites during the 14-day period**
   - Enrollment remains PROVISIONAL until cash is received

#### Two INDEPENDENT Conditions for Full Enrollment

```
Full Enrollment (CONFIRMED) requires BOTH:

1. ✅ Payment Honoured
   - Paid in full, OR
   - Debit order active, OR
   - Cash received (not just promised)

2. ✅ Prerequisites Validated
   - All evidence submitted, AND
   - All evidence approved by admin

These are INDEPENDENT:
- Student CAN upload prerequisites before payment is honoured
- Student CANNOT get full enrollment without BOTH conditions
```

#### Status Flow Diagram

```
Initial Enrollment
    ↓
PROVISIONAL (Payment pending)
    │
    ├─→ [Cash Payment Selected]
    │       ↓
    │   PAYMENT_PENDING (Cash promise - 14 days to pay)
    │       │
    │       ├─→ [Student uploads prerequisites] → PENDING_EVIDENCE → UNDER_REVIEW → EVIDENCE_SUBMITTED
    │       │       (Can upload during 14 days, but remains provisional until cash paid)
    │       │
    │       └─→ [Cash received] → PAYMENT_COMPLETE
    │               │
    │               └─→ [Prerequisites approved] → CONFIRMED
    │
    ├─→ [Debit Order Selected]
    │       ↓
    │   DEBIT_ORDER_PENDING (Setting up debit order)
    │       │
    │       ├─→ [Student uploads prerequisites] → PENDING_EVIDENCE → UNDER_REVIEW → EVIDENCE_SUBMITTED
    │       │       (Can upload while debit order being processed)
    │       │
    │       └─→ [Debit order active] → PAYMENT_COMPLETE
    │               │
    │               └─→ [Prerequisites approved] → CONFIRMED
    │
    └─→ [Full Payment Selected]
            ↓
        PAYMENT_COMPLETE (Once payment confirmed)
            │
            ├─→ [Student uploads prerequisites] → PENDING_EVIDENCE → UNDER_REVIEW → EVIDENCE_SUBMITTED
            │       (Can upload while payment processing)
            │
            └─→ [Prerequisites approved] → CONFIRMED
```

---

## Backend Implementation

### Enhanced `LearnershipEnrollment` Model

#### Payment Fields
```python
# Payment Tracking
payment_status = CharField(choices=[
    ('pending', 'Pending'),
    ('cash_promise', 'Cash Promise (To Pay at Office)'),
    ('partial_paid', 'Partially Paid (Deposit + Debit Order)'),
    ('paid', 'Paid in Full'),
    ('refunded', 'Refunded'),
    ('failed', 'Failed'),
    ('debit_order_active', 'Debit Order Active'),
])

payment_plan_type = CharField(choices=[
    ('full', 'Full Payment'),
    ('deposit_debit', 'Deposit + Debit Order'),
    ('cash_office', 'Cash at Office'),
])

amount_paid = DecimalField()
total_amount = DecimalField()
deposit_paid = DecimalField()
installments_remaining = PositiveIntegerField()

# Debit Order Information
debit_order_reference = CharField()
debit_order_start_date = DateField()
debit_order_amount = DecimalField()
debit_order_active = BooleanField(default=False)

# Cash Payment Tracking
cash_payment_reference = CharField()
cash_payment_due_date = DateField()
cash_payment_office = CharField()  # Office location
```

#### Status Tracking
```python
status = CharField(choices=EnrollmentStatus)
# PROVISIONAL, PAYMENT_PENDING, PAYMENT_PARTIAL, PAYMENT_COMPLETE,
# PENDING_EVIDENCE, EVIDENCE_SUBMITTED, UNDER_REVIEW,
# CONFIRMED, REJECTED, REFUNDED, EXPIRED,
# DEBIT_ORDER_PENDING, ACTIVE, COMPLETED, DROPPED_OUT
```

#### Auto-Update Status Logic
```python
def auto_update_status(self):
    """
    Automatically update enrollment status based on payment AND evidence.
    
    Business Logic:
    - Payment must be honoured (paid OR debit order active)
    - Prerequisites must be validated
    - Both conditions are INDEPENDENT
    - Full enrollment (CONFIRMED) requires BOTH conditions met
    """
    payment_honoured = self._is_payment_honoured()
    prerequisites_met = self.has_all_evidence_approved
    
    if payment_honoured and prerequisites_met:
        self.status = EnrollmentStatus.CONFIRMED
    elif payment_honoured and not prerequisites_met:
        # Payment OK but prerequisites pending
        if not self.has_all_evidence_submitted:
            self.status = EnrollmentStatus.PENDING_EVIDENCE
        elif not self.has_all_evidence_approved:
            self.status = EnrollmentStatus.UNDER_REVIEW
        else:
            self.status = EnrollmentStatus.EVIDENCE_SUBMITTED
    elif not payment_honoured and prerequisites_met:
        # Prerequisites OK but payment pending
        if self.payment_status == 'cash_promise':
            self.status = EnrollmentStatus.PAYMENT_PENDING
        elif not self.debit_order_active:
            self.status = EnrollmentStatus.DEBIT_ORDER_PENDING
        else:
            self.status = EnrollmentStatus.PROVISIONAL
    else:
        # Neither condition met
        if self.payment_status == 'cash_promise':
            self.status = EnrollmentStatus.PAYMENT_PENDING
        else:
            self.status = EnrollmentStatus.PROVISIONAL
```

---

## Frontend Implementation

### Payment Option Selection UI

**Three payment options displayed:**

1. **Pay in Full**
   - Shows total amount
   - "Full payment before course start"

2. **Deposit + Monthly Debit Order**
   - Shows: Admin Fee + Deposit + Monthly amount
   - Shows total over duration
   - "Debit order will be set up"

3. **Pay Cash at Office**
   - Shows total amount
   - "Payment due within 14 days at our office"
   - Warning: "Enrollment remains provisional until cash payment is received"

### Prerequisites Display

**Dynamic prerequisites list:**
- Shows ALL prerequisites for the specific learnership
- Each prerequisite listed with number (1., 2., 3., ...)
- Upload card for each prerequisite
- Clear messaging: "Full enrollment requires both payment AND prerequisites validated"

### Enrollment Payload

```json
{
  "enrollment_type": "learnership",
  "training_id": 1,
  "is_corporate": false,
  "payment_plan_type": "cash_office",  // or "full" or "deposit_debit"
  "payment_option": "cash",  // or "upfront" or "installments"
  "payment_status": "cash_promise",  // or "pending" or "partial_paid"
  "amount_paid": 0,  // Amount paid now
  "total_amount": 1500.00,
  "deposit_paid": null,
  "currency": "USD",
  
  // Debit order details (if installments)
  "debit_order_amount": 105.00,
  "installments_remaining": 12,
  
  // Learner personal information
  "user": { ... },
  
  // Prerequisites evidence
  "evidence": [ ... ]
}
```

---

## Admin Workflow

### Review Dashboard

Admins can see enrollments with status breakdown:

| Status | Count | Action Required |
|--------|-------|-----------------|
| PAYMENT_PENDING | 5 | Follow up on cash payments |
| DEBIT_ORDER_PENDING | 3 | Set up debit orders |
| EVIDENCE_SUBMITTED | 8 | Review prerequisites |
| UNDER_REVIEW | 12 | Pending admin review |
| CONFIRMED | 45 | No action needed |

### Evidence Review Interface

For each enrollment:
- List all prerequisites
- Show uploaded evidence for each
- Approve/Reject buttons
- Add review notes
- Bulk actions for multiple evidence items

### Payment Management

- Mark cash payments as received
- Activate debit orders
- Track installment payments
- Trigger refunds for rejected enrollments

---

## Key Differences from Other Pathways

### vs Masterclasses

| Feature | Masterclass | Learnership |
|---------|-------------|-------------|
| Payment | Full only | Full, Debit Order, Cash |
| Prerequisites | None | Required (with evidence) |
| Enrollment Confirmation | Immediate | After payment + prerequisites |
| Corporate | Direct enrollment | Email invitations to learners |

### vs Industry Training

| Feature | Industry Training | Learnership |
|---------|-------------------|-------------|
| Payment | Full/Debit/Cash | Full/Debit/Cash |
| Prerequisites | Sometimes | Always (unique per programme) |
| Duration | Short-term | 6-12 months |
| Evidence Upload | Rare | Required |

---

## Summary

The corrected implementation now properly handles:

✅ **Three payment options** (Full, Debit Order, Cash at Office)
✅ **Independent payment and prerequisites tracking**
✅ **Cash payment with 14-day grace period**
✅ **Debit order setup and tracking**
✅ **Admin fee for installment plans**
✅ **Dynamic prerequisites display** (unique per learnership)
✅ **Provisional status during payment/prerequisites processing**
✅ **Full enrollment only when BOTH conditions met**
✅ **Corporate email invitations**
✅ **Complete audit trail**

**This follows the correct business logic for learnerships and aligns with how other training pathways handle cash payments while adding the unique learnership requirements (prerequisites, evidence, review).**
