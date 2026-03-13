╔══════════════════════════════════════════════════════════════════════════════╗
║                                   INVOICE                                     ║
╚══════════════════════════════════════════════════════════════════════════════╝


┌────────────────────────────────────────────────────────────────────────────────┐
│ INVOICE DETAILS                                                                │
├────────────────────────────────────────────────────────────────────────────────┤
│ Invoice Number:        BIT-2026-002                                            │
│ Date Issued:           28 February 2026                                        │
│ Period Covered:        01 February 2026 – 28 February 2026                     │
│ Payment Due:           14 March 2026 (14 days from invoice date)               │
└────────────────────────────────────────────────────────────────────────────────┘


┌────────────────────────────────────────────────────────────────────────────────┐
│ SERVICE PROVIDER                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ Company:               Bantu InfoTech (B.iT)                                   │
│ Location:              Pretoria, Gauteng, South Africa                         │
│ Prepared By:           Takawira Mazando                                        │
│ Contact:               +27 67 231 9200                                         │
│ Email:                 info@bit.co.za                                          │
└────────────────────────────────────────────────────────────────────────────────┘


┌────────────────────────────────────────────────────────────────────────────────┐
│ CLIENT DETAILS                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ Client Name:           Mr Sam N Mokoena                                        │
│ Client Company:        Hosi Technologies                                       │
│ Project:               Hosi Academy Learning Management System (LMS)           │
└────────────────────────────────────────────────────────────────────────────────┘


════════════════════════════════════════════════════════════════════════════════
                              BILLABLE DELIVERABLES
════════════════════════════════════════════════════════════════════════════════

┌────┬──────────────────────────────────────────────────────────────────────────┬───────┐
│ No │ Deliverable Description                                                   │ Hours │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 1  │ Enrollment Database Architecture Restructuring                            │  20   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Added student_id, instructor_id, pathway FKs to enrollments table       │       │
│    │ • Created 6 performance indexes for query optimization                    │       │
│    │ • Renamed primary key from id to enrollment_id                            │       │
│    │ • Added instructor_id FK to Masterclass, AiCertsCourse,                   │       │
│    │   LearnershipProgramme tables                                             │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 2  │ Learnership Enrollment Business Process Re-engineering                    │  28   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Complete rewrite with dedicated learnership pathway                     │       │
│    │ • Status tracking (PROVISIONAL, PENDING_EVIDENCE, UNDER_REVIEW,           │       │
│    │   CONFIRMED, REJECTED)                                                    │       │
│    │ • Evidence upload workflow                                                │       │
│    │ • Admin review interface                                                  │       │
│    │ • Corporate vs individual enrollment types                                │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 3  │ Prerequisites Evidence Management System                                  │  16   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • New PrerequisiteEvidence model for document tracking                    │       │
│    │ • File upload endpoints with PDF/JPG/PNG/DOC support                      │       │
│    │ • Admin approval/rejection workflow                                       │       │
│    │ • Resubmission count tracking                                             │       │
│    │ • Django admin interface for bulk evidence review                         │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 4  │ Corporate Enrollment & Learner Invitation Platform                        │  14   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Company registration workflow                                           │       │
│    │ • Bulk learner addition (name + email only)                               │       │
│    │ • Automated email invitations to learners                                 │       │
│    │ • Learners complete own enrollment with personal details                  │       │
│    │ • Company pays deposit; individual learners select payment options        │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 5  │ Payment Gateway Endpoint Restoration & Sandbox Configuration              │  12   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Added verify/<transaction_id>/ endpoint                                 │       │
│    │ • Added callback/<transaction_id>/ endpoint                               │       │
│    │ • Restored enrollment URL patterns                                        │       │
│    │ • Configured 100+ payment providers in sandbox mode                       │       │
│    │ • Documented test credentials for all providers                           │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 6  │ Enrollment Status Lifecycle & Audit Trail                                 │  10   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Implemented status workflow: PROVISIONAL → PENDING_EVIDENCE →           │       │
│    │   UNDER_REVIEW → CONFIRMED/REJECTED                                       │       │
│    │ • Created EnrollmentStatusHistory model for immutable audit trail         │       │
│    │ • Tracks from_status, to_status, changed_by, reason, changed_at           │       │
│    │ • Compliance reporting support                                            │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 7  │ Django Admin Enrollment Review Interface                                  │  10   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Enhanced LearnershipEnrollment admin with status filters                │       │
│    │ • PrerequisiteEvidence inline editing                                     │       │
│    │ • Verification workflow with bulk actions                                 │       │
│    │ • Enrollment export functionality                                         │       │
│    │ • Audit trail viewing                                                     │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 8  │ JWT Authentication Token Refresh System                                   │  10   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Auto-detect 401/403 errors with token_not_valid or token_expired        │       │
│    │ • Automatic access token refresh using refresh token                      │       │
│    │ • Retry original request with new token                                   │       │
│    │ • Fallback to logout on refresh failure                                   │       │
│    │ • SharedPreferences token persistence                                     │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 9  │ Multi-Option Payment Structure (Deposit + Installments)                   │   8   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Upfront full payment vs deposit + monthly installments                  │       │
│    │ • Deposit calculation (30% of total)                                      │       │
│    │ • Monthly installment computation                                         │       │
│    │ • payment_option and payment_status tracking                              │       │
│    │ • Django admin payment tracking interface                                 │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 10 │ Currency & GeoIP Localization Performance Optimization                    │   8   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Memoization cache for formatUSDAmount() method                          │       │
│    │ • LRU-style cache eviction at 50 entries                                  │       │
│    │ • GeoIP country detection stability with _locationDetected flag           │       │
│    │ • Prevented mid-session country switching                                 │       │
│    │ • Manual override support via query parameter or header                   │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 11 │ Shopping Cart API Resilience & Error Handling                             │   8   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Try/catch blocks in CourseCartItemSerializer                            │       │
│    │ • Null-safety in recalculate_totals() with Decimal fallbacks              │       │
│    │ • Detailed error logging for 500 errors with stack traces                 │       │
│    │ • Cart data integrity protection                                          │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 12 │ Course Catalog Data Quality & Deduplication                               │   8   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Text normalization in _decodeHtml() function                            │       │
│    │ • Fixed OCR/copy-paste errors in course descriptions                      │       │
│    │ • Set-based deduplication in course listing APIs                          │       │
│    │ • Applied fixes to Course and CourseCatalogItem models                    │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 13 │ Student Dashboard Masterclass Integration                                 │   8   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • ProvisionalEnrollment query for masterclass enrollments                 │       │
│    │ • Included masterclass_courses in API response                            │       │
│    │ • Linked students to all course facilitators as instructors               │       │
│    │ • Displays course location, start date, delivery mode, status             │       │
├────┼──────────────────────────────────────────────────────────────────────────┼───────┤
│ 14 │ Integration Testing & Deployment Verification                             │   8   │
│    │ ───────────────────────────────────────────────────────────────────────── │       │
│    │ • Comprehensive testing of all enrollment pathways                        │       │
│    │ • Payment flow testing with sandbox providers                             │       │
│    │ • API health checks and deployment verification scripts                   │       │
│    │ • Test user account creation and validation                               │       │
└────┴──────────────────────────────────────────────────────────────────────────┴───────┘


════════════════════════════════════════════════════════════════════════════════
                                  WORK SUMMARY
════════════════════════════════════════════════════════════════════════════════

┌────────────────────────────────┬──────────────┬────────────┬─────────────────┐
│ Category                       │ Deliverables │ Hours      │ Percentage      │
├────────────────────────────────┼──────────────┼────────────┼─────────────────┤
│ Learnership Business Logic     │ 4            │ 68 hrs     │ 48.6%           │
│ Enrollment Database            │ 1            │ 20 hrs     │ 14.3%           │
│ Payment System                 │ 2            │ 20 hrs     │ 14.3%           │
│ Authentication & Security      │ 1            │ 10 hrs     │ 7.1%            │
│ Admin Interface                │ 1            │ 10 hrs     │ 7.1%            │
│ Frontend Performance           │ 3            │ 24 hrs     │ 17.1%           │
│ Testing & Verification         │ 1            │ 8 hrs      │ 5.7%            │
├────────────────────────────────┼──────────────┼────────────┼─────────────────┤
│ TOTAL                          │ 14           │ 140 hrs    │ 100.0%          │
└────────────────────────────────┴──────────────┴────────────┴─────────────────┘


════════════════════════════════════════════════════════════════════════════════
                              PAYMENT CALCULATION
════════════════════════════════════════════════════════════════════════════════

┌────────────────────────────────────────────────────────────────────────────────┐
│                                                                                │
│   Total Billable Hours:           140 hours                                    │
│   Hourly Rate:                    R 285.71/hour                                │
│                                                                                │
│   ─────────────────────────────────────────────────────────                    │
│   SUBTOTAL:                       R 40,000.00                                  │
│   VAT (0% - Export Services):     R 0.00                                       │
│   ─────────────────────────────────────────────────────────                    │
│   TOTAL DUE:                      R 40,000.00                                  │
│                                                                                │
│   (In words: Forty Thousand Rand)                                              │
│                                                                                │
└────────────────────────────────────────────────────────────────────────────────┘


════════════════════════════════════════════════════════════════════════════════
                                PAYMENT DETAILS
════════════════════════════════════════════════════════════════════════════════

┌────────────────────────────────────────────────────────────────────────────────┐
│                                                                                │
│   Payment Method:           Bank Transfer / Mukuru                             │
│   Bank:                     Access Bank                                        │
│   Branch Code:              410506                                             │
│   Account Number:           51485014968                                        │
│   Account Name:             Bantu InfoTech (B.iT)                              │
│   Reference:                  BIT-2026-002                                     │
│                                                                                │
│   Queries:                  +27 860 018 555                                    │
│   Email:                    accounts@bit.co.za                                 │
│                                                                                │
└────────────────────────────────────────────────────────────────────────────────┘


════════════════════════════════════════════════════════════════════════════════
                              TERMS AND CONDITIONS
════════════════════════════════════════════════════════════════════════════════

1. PAYMENT TERMS
   • Payment is due within 14 days from invoice date (14 March 2026)
   • Late payments may incur interest at 2% per month
   • All payments must be made in South African Rand (ZAR)

2. SCOPE OF WORK
   • This invoice covers work performed during February 2026 only
   • All deliverables are NEW work not included in 27-Jan-26 handover invoice
   • Theme system, infrastructure, CI/CD excluded (already billed in January)

3. EXCLUDED ITEMS (Already Billed 27-Jan-26)
   • Theme System (backend + frontend, presets, API, testing) - 40 hours
   • Infrastructure (Docker, Kubernetes, backups, Redis, S3) - 26 hours
   • CI/CD Pipeline (GitHub Actions, testing, security scans) - 8 hours
   • Sentry & Monitoring (error tracking, health endpoints) - 11 hours
   • Security Hardening (rate limiting, headers, GDPR) - 12 hours
   • Documentation & Handover Package - 14 hours

4. DEFERRED TO MARCH 2026 INVOICE
   • Enterprise Live Virtual Classroom Platform (BBB Integration) - 55 hours
   • Real-Time Communication Infrastructure (Socket.IO + Chat) - 35 hours
   • Enrollment Pathway Auto-Linkage System - 8 hours
   • Instructor Dashboard Optimization - 10 hours
   • API Security Hardening - Token Redaction - 6 hours
   • Multi-Participant Pricing Display - 6 hours
   • Additional testing and documentation - 10 hours
   Total Deferred: 130 hours

5. SUPPORT AND WARRANTY
   • 30-day support period included from invoice date
   • Bug fixes related to delivered work included at no additional cost
   • New feature requests quoted separately

6. INTELLECTUAL PROPERTY
   • All work product becomes property of Hosi Technologies upon full payment
   • Source code, documentation, and configurations included

7. DISPUTE RESOLUTION
   • Any disputes must be raised within 7 days of invoice receipt
   • Un disputed invoices are deemed accepted


════════════════════════════════════════════════════════════════════════════════
                                  SIGNATURES
════════════════════════════════════════════════════════════════════════════════

┌────────────────────────────────────────────────────────────────────────────────┐
│ SERVICE PROVIDER                                               CLIENT          │
│                                                                                │
│ ___________________________              ___________________________           │
│ Takawira Mazando                         Sam N Mokoena                         │
│ Bantu InfoTech (B.iT)                    Hosi Technologies                     │
│ Date: _________________                  Date: _________________               │
└────────────────────────────────────────────────────────────────────────────────┘


════════════════════════════════════════════════════════════════════════════════
                              END OF INVOICE
════════════════════════════════════════════════════════════════════════════════

Prepared By: Takawira Mazando
Date: 28 February 2026
Company: Bantu InfoTech (B.iT)
Contact: +27 67 231 9200
Email: info@bit.co.za
