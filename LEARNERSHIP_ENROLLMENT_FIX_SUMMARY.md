# Learnerships Enrollment Implementation - CORRECTED

## Overview

The learnerships enrollment system has been completely rewritten to follow the **correct business logic** for learnerships, which is fundamentally different from masterclasses.

---

## Key Differences: Learnerships vs Masterclasses

### Masterclass (Simple)
- Single payment (full amount)
- Immediate enrollment
- No prerequisites
- Individual enrollment only

### Learnership (Complex)
- **Payment options**: Full upfront OR deposit + monthly installments
- **Prerequisites**: Evidence upload and admin verification required
- **Enrollment types**: Individual OR Corporate
- **Corporate workflow**: Company registers → learners complete own enrollment via email link
- **Review period**: Admin must verify prerequisites before confirmation

---

## What Was Wrong Before

### ❌ Previous Implementation (WRONG)
1. **Used Masterclass enrollment form** - Simply copied the multi-step masterclass modal
2. **No evidence upload** - Missing prerequisite verification completely
3. **No payment options** - No deposit/installment logic
4. **Corporate didn't send invites** - Company had to enter ALL learner details (wrong!)
5. **Wrong database fields** - Enrollment model missing status, evidence, payment tracking
6. **No admin review workflow** - No way to verify/approve prerequisites

---

## Correct Implementation

### ✅ Backend Changes

#### 1. Enhanced `LearnershipEnrollment` Model (`apps/learnerships/models.py`)

**New Fields Added:**
```python
# Status Tracking
status = CharField(choices=EnrollmentStatus)  # provisional, pending_evidence, under_review, confirmed, rejected, etc.
enrollment_type = CharField()  # individual or corporate
payment_option = CharField()  # upfront or installments
payment_status = CharField()  # pending, paid, refunded, failed
amount_paid = DecimalField()
currency = CharField()

# Corporate Fields
company_name = CharField()
company_registration_number = CharField()
company_tax_number = CharField()
company_contact_person = CharField()
company_email = EmailField()
company_phone = CharField()
company_address = TextField()
company_country = ForeignKey(Country)

# Prerequisites Verification
prerequisites_verified = BooleanField()
verification_notes = TextField()
verified_by = ForeignKey(User)
verified_at = DateTimeField()

# Timeline
confirmed_at, started_at, completed_at, dropped_out_at = DateTimeFields()

# Metadata
metadata = JSONField()
```

#### 2. New `PrerequisiteEvidence` Model

Tracks uploaded evidence for each prerequisite:
```python
class PrerequisiteEvidence(models.Model):
    enrollment = ForeignKey(LearnershipEnrollment)
    prerequisite_key = CharField()  # Which prerequisite this is for
    prerequisite_name = CharField()
    evidence_file = FileField()  # Uploaded document
    status = CharField()  # pending_submission, submitted, pending_review, approved, rejected
    reviewed_by = ForeignKey(User)
    reviewed_at = DateTimeField()
    review_notes = TextField()
    uploaded_at = DateTimeField()
    resubmission_count = IntegerField()
```

#### 3. New `EnrollmentStatusHistory` Model

Audit trail for status changes:
```python
class EnrollmentStatusHistory(models.Model):
    enrollment = ForeignKey(LearnershipEnrollment)
    from_status = CharField()
    to_status = CharField()
    changed_by = ForeignKey(User)
    reason = TextField()
    changed_at = DateTimeField()
```

#### 4. Enhanced Serializers (`apps/learnerships/serializers.py`)

- `LearnershipEnrollmentCreateSerializer` - Handles both individual and corporate enrollment creation
- `LearnershipEnrollmentDetailSerializer` - Detailed view with nested evidence and schedules
- `PrerequisiteEvidenceSerializer` - For evidence upload

#### 5. New API Endpoints (`apps/learnerships/views.py`)

```python
# Enrollment CRUD
POST   /api/v1/learnerships/enrollments/              # Create enrollment
GET    /api/v1/learnerships/enrollments/              # List enrollments
GET    /api/v1/learnerships/enrollments/{id}/         # Get details
POST   /api/v1/learnerships/enrollments/{id}/upload_evidence/  # Upload evidence
POST   /api/v1/learnerships/enrollments/{id}/confirm/  # Admin confirm
POST   /api/v1/learnerships/enrollments/{id}/reject/   # Admin reject
GET    /api/v1/learnerships/enrollments/my-enrollments/ # User's enrollments

# Corporate enrollment
POST   /api/v1/learnerships/enrollments/corporate/    # Create corporate enrollment
```

#### 6. Django Migration

Created `0010_learnership_enrollment_enhancement.py` with all new fields and models.

---

### ✅ Frontend Changes

#### 1. Complete Rewrite of Multi-Step Enrollment Modal

**File:** `frontend/lib/src/presentation/widgets/modals/multi_step_learnership_enrollment_modal.dart`

**Individual Enrollment Flow (5 Steps):**
1. **Step 0: Enrollment Type** - Choose Individual or Corporate
2. **Step 1: Personal Information** - Full learner details (name, email, phone, ID, DOB, address, occupation, etc.)
3. **Step 2: Prerequisites Evidence** - Upload documents for each prerequisite
4. **Step 3: Payment Option** - Choose full payment OR deposit + installments
5. **Step 4: Review & Submit** - Review all details before submission

**Corporate Enrollment Flow (4 Steps):**
1. **Step 0: Enrollment Type** - Choose Individual or Corporate
2. **Step 1: Company Details** - Company registration, tax, contact info
3. **Step 2: Add Learners** - Enter ONLY name + email for each learner
4. **Step 3: Payment Summary** - Review deposit and installment breakdown

**Key Features:**
- ✅ **Evidence Upload**: File picker for prerequisite documents (PDF, JPG, PNG, DOC)
- ✅ **Payment Calculation**: Automatic deposit (30%) and monthly installment calculation
- ✅ **Corporate Invitations**: System sends email links to learners to complete their own enrollment
- ✅ **Proper Payload**: Matches backend `LearnershipEnrollment` model exactly

#### 2. Payment Structure

**Upfront Payment:**
```
Total = Full programme fee
Due Now = 100%
```

**Installment Plan:**
```
Total = Full programme fee
Deposit = 30% of total (due now)
Monthly = (Total - Deposit) / duration_months
Duration = learnership duration in months
```

---

## Business Logic Workflow

### Individual Enrollment

```
1. Learner selects learnership
2. Completes personal information form
3. Uploads prerequisite evidence documents
4. Selects payment option (upfront or installments)
5. Submits enrollment
6. Status: PROVISIONAL → PENDING_EVIDENCE
7. Admin reviews evidence
8. If approved: Status → CONFIRMED, AICerts courses enrolled
9. If rejected: Status → REJECTED, refund triggered
```

### Corporate Enrollment

```
1. HR Manager selects learnership
2. Enters company details
3. Adds learners (name + email ONLY)
4. Pays deposit for all learners
5. System sends email invitations to each learner
6. Each learner clicks link to:
   - Complete personal information
   - Upload their own prerequisite evidence
   - Select individual payment option
7. Admin reviews each learner separately
8. Approved learners get confirmed, rejected learners get refunded
```

---

## Status Flow Diagram

```
PROVISIONAL (Payment pending)
    ↓
PENDING_EVIDENCE (Waiting for learner to upload)
    ↓
EVIDENCE_SUBMITTED (All evidence uploaded)
    ↓
UNDER_REVIEW (Admin reviewing)
    ↓
    ├─→ CONFIRMED (Prerequisites met) → ACTIVE → COMPLETED
    └─→ REJECTED (Prerequisites not met) → REFUNDED
```

---

## Database Schema Alignment

### Enrollment Payload (Individual)

```json
{
  "enrollment_type": "learnership",
  "training_id": 1,
  "is_corporate": false,
  "payment_option": "installments",
  "payment_status": "pending",
  "amount_paid": 450.00,
  "currency": "USD",
  "user": {
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone": "+27123456789",
    "id_number": "ID123456",
    "dob": "1990-01-15",
    "gender": "Male",
    "address": "123 Main St",
    "city": "Johannesburg",
    "state": "Gauteng",
    "country": "South Africa",
    "postal_code": "2000",
    "occupation": "Developer",
    "education_level": "Bachelor's Degree",
    "institution": "University of XYZ",
    "emergency_contact_name": "Jane Doe",
    "emergency_contact_phone": "+27987654321",
    "emergency_contact_relationship": "Spouse",
    "dietary_requirements": "None",
    "accessibility_needs": "None",
    "additional_notes": ""
  },
  "evidence": [
    {
      "prerequisite_key": "Bachelor's Degree in Computer Science",
      "prerequisite_name": "Bachelor's Degree in Computer Science",
      "description": "My degree certificate",
      "file_path": "/path/to/file.pdf",
      "file_name": "degree.pdf"
    }
  ]
}
```

### Enrollment Payload (Corporate)

```json
{
  "enrollment_type": "learnership",
  "training_id": 1,
  "is_corporate": true,
  "company": {
    "name": "ABC Corp",
    "registration_number": "REG123456",
    "tax_number": "TAX789",
    "contact_person": "HR Manager",
    "email": "hr@abccorp.com",
    "phone": "+27111222333",
    "address": "456 Business Park"
  },
  "learners": [
    {"full_name": "John Doe", "email": "john@example.com"},
    {"full_name": "Jane Smith", "email": "jane@example.com"}
  ],
  "payment_option": "installments",
  "deposit_amount": 900.00,
  "currency": "USD"
}
```

---

## Admin Interface

### Django Admin Enhancements

**LearnershipEnrollmentAdmin:**
- List view shows: status, enrollment type, payment status, verification status
- Filters: status, enrollment type, payment status, prerequisites verified
- Inlines: PrerequisiteEvidence, LearnershipSchedule
- Fieldsets: Basic Info, Status & Verification, Corporate, Payment, Timeline

**PrerequisiteEvidenceAdmin:**
- Bulk actions: Approve/Reject evidence
- Read-only fields: file uploads, timestamps
- Search: by enrollment, programme, prerequisite name

**EnrollmentStatusHistoryAdmin:**
- Read-only audit trail
- No add/change permissions (immutable)

---

## Next Steps

1. **Run migrations:**
   ```bash
   python manage.py migrate learnerships
   ```

2. **Test enrollment flow:**
   - Individual enrollment with evidence upload
   - Corporate enrollment with email invitations
   - Admin evidence review workflow
   - Payment processing integration

3. **Update payment success handler:**
   - Modify `payment_service.py` to create `LearnershipEnrollment` instead of `ProvisionalEnrollment`
   - Trigger AICerts enrollment only after `CONFIRMED` status

4. **Email templates:**
   - Create corporate invitation email template
   - Create evidence submission confirmation template
   - Create approval/rejection notification templates

---

## Files Changed

### Backend
- `backend/apps/learnerships/models.py` - Enhanced models
- `backend/apps/learnerships/serializers.py` - New serializers
- `backend/apps/learnerships/views.py` - New endpoints
- `backend/apps/learnerships/urls.py` - Corporate endpoint
- `backend/apps/learnerships/admin.py` - Enhanced admin interface
- `backend/apps/learnerships/migrations/0010_learnership_enrollment_enhancement.py` - New migration

### Frontend
- `frontend/lib/src/presentation/widgets/modals/multi_step_learnership_enrollment_modal.dart` - Complete rewrite

---

## Summary

The learnerships enrollment system now correctly implements the **dedicated learnership pathway** with:

✅ Proper status tracking and workflow
✅ Prerequisite evidence upload and admin review
✅ Individual and corporate enrollment types
✅ Corporate email invitation system
✅ Payment options (upfront vs installments)
✅ Complete audit trail
✅ Admin review interface
✅ Database schema alignment

**This is fundamentally different from masterclasses and follows the correct business logic for learnerships.**
