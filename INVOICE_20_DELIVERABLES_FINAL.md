	INVOICE	
			
			
			
			
		Company	Bantu InfoTech (B.iT)
		Location	Pretoria, Gauteng, South Africa
		Prepared By	Takawira Mazando
		Contact	672319200
			
Client	Mr Sam N Mokoena		Date Issued
Client Company	Hosi Technologies		12-Mar-26
Subject	Additional LMS Development Work – Technical Deliverables (March 2026)		
Project Status	Completed – All Fixes Deployed		
			
No	Deliverable Description	Key Activities	Estimated Effort (Hours)
1	Enterprise Live Virtual Classroom Platform (BBB Integration)	Complete BigBlueButton integration: session creation/scheduling, moderator controls, attendance tracking, recording management, email/SMS invitations, overlap detection, dashboard integration, chat room linking	55
2	Real-Time Communication Infrastructure (Socket.IO)	Unified ASGI backend architecture, WebSocket proxy configuration, 1-on-1 chat auto-creation, course group chats, presence tracking, typing indicators, read receipts	35
3	Enrollment Database Architecture Restructuring	Added student_id, instructor_id, pathway FKs to enrollments table; 6 performance indexes; instructor_id FK to Masterclass, AiCertsCourse, LearnershipProgramme	20
4	Enrollment Pathway Auto-Linkage System	Auto-populate student_id, instructor_id, pathway FKs on enrollment creation; backend logic queries course tables for correct instructor linkage	8
5	Learnership Enrollment Business Process Re-engineering	Complete rewrite with dedicated learnership pathway; status tracking; evidence upload; admin review; corporate vs individual enrollment types	28
6	Prerequisites Evidence Management System	PrerequisiteEvidence model; file upload endpoints; admin approval/rejection workflow; resubmission tracking; Django admin interface	16
7	Corporate Enrollment & Learner Invitation Platform	Company registration; bulk learner addition; automated email invitations; learners complete own enrollment; company pays deposit	14
8	Enrollment Status Lifecycle & Audit Trail	PROVISIONAL → PENDING_EVIDENCE → UNDER_REVIEW → CONFIRMED/REJECTED workflow; EnrollmentStatusHistory model for immutable audit trail	10
9	Multi-Option Payment Structure Implementation	Upfront vs installments; deposit calculation (30%); monthly installment computation; payment_option and payment_status tracking	8
10	Payment Gateway Integration & Endpoint Restoration	Added verify/, callback/, enrollment/ URLs; restored PaymentCallbackView, VerifyPaymentView; 100+ providers in sandbox mode	12
11	Shopping Cart API Resilience & Error Handling	Try/catch in CourseCartItemSerializer; null-safety in recalculate_totals(); detailed error logging for 500 errors	8
12	JWT Authentication Token Refresh System	Auto-detect 401/403 errors; automatic token refresh; retry original request; fallback to logout; SharedPreferences persistence	10
13	Currency & Localization Performance Optimization	Memoization cache for formatUSDAmount(); LRU eviction at 50 entries; GeoIP country detection stability with _locationDetected flag	8
14	Course Catalog Data Quality & Integrity	Text normalization in _decodeHtml(); fixed OCR errors; Set-based deduplication in course listing APIs	8
15	Instructor Dashboard Data Optimization	ProvisionalEnrollment query for students; PostgreSQL distinct() fix; chat room integration; BBB sessions; course analytics	10
16	Student Dashboard Masterclass Integration	ProvisionalEnrollment query for masterclasses; masterclass_courses in response; instructor linking; BBB sessions view	8
17	API Security & Authentication Error Handling	Bearer token redaction in logs; graceful 403/401 handling on public endpoints; DioException network error handling	6
18	Multi-Participant Pricing Display Logic	Total for X participants calculation; amount multiplication; dynamic updates; pathway-specific pricing display	6
19	Django Admin Enrollment Review Interface	Status filters; PrerequisiteEvidence inline; verification workflow; bulk actions; enrollment export; audit trail viewing	10
20	Technical Documentation & Quality Assurance	30+ markdown summary files; testing with 33 test users; API health checks; deployment verification; knowledge transfer	16
	TOTAL ADDITIONAL WORK (Hours)		296
			
Payment Details			
Field	Details		
Payment Method	Bank Transfer / Mukuru		
Bank	Access Bank		
Branch Code	410506		
Account Number	51485014968		
Queries	860 018 555		

---

WORK CATEGORY BREAKDOWN

Category	Deliverables	Hours	Percentage
BBB Live Virtual Classroom	1	55	18.6%
Real-Time Communication	1	35	11.8%
Enrollment Database	2	28	9.5%
Learnership System	4	68	23.0%
Payment System	3	26	8.8%
Frontend Performance	4	26	8.8%
Security	2	16	5.4%
Admin Interface	2	26	8.8%
Documentation	1	16	5.4%
TOTAL	20	296	100%

---

TERMS

- Payment due within 14 days
- All 20 deliverables completed and deployed
- Documentation provided
- 30-day support period included

---

Prepared By: Takawira Mazando
Date: 12 March 2026
Company: Bantu InfoTech (B.iT)
Contact: 672319200
