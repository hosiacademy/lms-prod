# Payment Admin Dashboard - Optimization Documentation

## Overview

The Payment Admin Dashboard has been comprehensively optimized to facilitate **in-office cash payments**, **country-based operations**, and integrated **Marketing & Sales analytics**. This dashboard is designed for Payment Administrators who manage cash payment verification, provisional enrollments, and revenue tracking across multiple countries.

---

## Key Features

### 1. 🌍 Country-Based Filtering (Role Assignment)

**Feature:** Payment Administrators can filter all data by their assigned countries of operation.

**How It Works:**
- Countries are fetched from the user's Role Assignment in the backend
- If admin is restricted to specific countries, only those countries are shown
- If admin has no restrictions, all active countries are available
- Default: If only one country is allowed, it's auto-selected

**Backend Implementation:**
```python
# apps/payments/api_views.py
def get_admin_allowed_countries(user):
    """Get countries from RoleAssignment"""
    role_assignment = RoleAssignment.objects.filter(user=user).first()
    if role_assignment and role_assignment.countries.exists():
        return [{'code': c.code, 'name': c.name} for c in role_assignment.countries.all()]
    return all_active_countries()
```

**UI Implementation:**
- Country dropdown in the filter bar
- Badge showing current country filter
- All data automatically filtered by selected country

---

### 2. 💵 Cash Payment Management

**Purpose:** Manage in-office cash payments where learners pay via bank transfer or cash deposit.

**Workflow:**
1. **Learner selects "Cash/Bank Transfer"** during enrollment
2. **ProvisionalEnrollment created** with status `cash_pending`
3. **Reference code generated** (e.g., `PROV20260311ABC123`)
4. **Payment Admin receives notification** of pending payment
5. **Admin verifies payment** in office → clicks "Verify Payment"
6. **Enrollment confirmed** → learner gets access

**Dashboard Features:**
- **Cash Payments Tab:** Shows all pending cash payments
- **Reference Code:** Unique code for tracking payments
- **Learner Details:** Name, email, phone, course
- **Amount Display:** Formatted with currency
- **Verify/Reject Actions:** One-click verification or rejection
- **Expiry Tracking:** Payments expire in 14 days (or 3 days before training)

**Data Model:**
```python
# apps/enrollments/models.py
class ProvisionalEnrollment:
    status = 'cash_pending'  # Cash payment awaiting verification
    reference_code = 'PROV20260311ABC123'  # Unique tracking code
    expires_at = created_at + timedelta(days=14)
```

---

### 3. ✅ Provisional Enrollment Verification

**Two Types of Provisional Enrollments:**

#### A. Cash Pending (Payment Verification)
- **Status:** `cash_pending`
- **Expiry:** 14 days or 3 days before training (whichever is earlier)
- **Action:** Verify payment received → confirm enrollment

#### B. Learnership (Prerequisite Verification)
- **Status:** `provisional`
- **Expiry:** 7 days
- **Action:** Verify prerequisites met → confirm or reject with refund

**Verification Queue Tab:**
- Shows all pending verifications
- Color-coded by type (Cash vs. Learnership)
- Expiry warnings (highlighted if < 3 days)
- Verification notes display
- Bulk actions: Confirm / Reject with reason

**Rejection Workflow:**
1. Admin clicks "Reject"
2. Dialog prompts for rejection reason
3. If payment was made → automatic refund triggered
4. Enrollment status → `rejected` or `refunded`
5. Learner notified via email

---

### 4. 📊 Marketing Analytics Integration

**Purpose:** Track leads from wishlist through conversion to enrollment.

**Key Metrics:**
- **Total Leads:** Number of wishlist items
- **High Priority Leads:** Added > 7 days ago, not converted
- **Cart Conversion Rate:** % of wishlist → cart
- **Enrollment Conversion Rate:** % of wishlist → enrollment

**High Priority Leads Table:**
- Learner name and contact
- Course interest
- Interest level (High/Medium/Low)
- Days waiting (highlighted if > 7 days)
- Follow-up status

**Recent Conversions:**
- Shows successful conversions (last 7 days)
- Conversion type (Cart vs. Enrollment)
- Days in funnel (wishlist → conversion)

**Data Source:**
```python
# apps/learner_portal/models.py
class WishlistItem:
    user = ForeignKey(User)
    course = ForeignKey(Course)
    interest_level = CharField(choices=[('high', 'High'), ('medium', 'Medium'), ('low', 'Low')])
    converted_to_cart = BooleanField(default=False)
    converted_to_enrollment = BooleanField(default=False)
```

---

### 5. 📈 Sales Performance Analytics

**Purpose:** Comprehensive revenue tracking and sales performance analysis.

**Key Metrics:**
- **Total Revenue:** Sum of successful transactions
- **Total Transactions:** Count of successful payments
- **Average Order Value:** Revenue / Transactions
- **Refund Rate:** % of refunded transactions

**Revenue Breakdowns:**

#### A. By Country
- Revenue per country
- Percentage of total
- Transaction count
- If country filtered → shows breakdown by state/province

#### B. By Course Type
- Masterclass revenue
- Learnership revenue
- Industry Training revenue
- AICERTS revenue
- Pie chart visualization

#### C. By Payment Method
- Card payments
- Cash payments
- Mobile money
- Bank transfer
- Count and revenue per method

**Revenue Trend Chart:**
- Daily revenue over selected period
- Line chart with 30-day view
- Interactive tooltips

---

### 6. 📅 Date Range Filtering

**Feature:** Filter all data by custom date range.

**Implementation:**
- Date range picker in filter bar
- Preset periods (Today, This Week, This Month, This Quarter, This Year)
- All metrics and charts update based on selection
- Default: Last 30 days

**Query Parameters:**
```dart
queryParams = {
  'start_date': '2026-02-01',
  'end_date': '2026-03-01',
  'country': 'ZW',  // Optional
}
```

---

## Dashboard Tabs Overview

### Tab 1: Overview
**Purpose:** High-level summary of all payment operations.

**Components:**
- 6 KPI Cards:
  - Total Revenue
  - Cash Pending
  - Awaiting Verification
  - Verified Today
  - Conversion Rate
  - Total Leads
- Revenue Trend Chart (30 days)
- Payment Method Pie Chart
- Recent Activity Feed

---

### Tab 2: Cash Payments
**Purpose:** Manage pending cash payments.

**Components:**
- List of all `cash_pending` enrollments
- Each card shows:
  - Learner details (name, email, phone)
  - Course information
  - Amount and reference code
  - Country location
- Actions: Verify / Reject buttons
- Empty state if no pending payments

---

### Tab 3: Verification
**Purpose:** Queue for provisional enrollments awaiting verification.

**Components:**
- Mixed queue (cash pending + learnership verification)
- Type badges (Cash vs. Learnership)
- Expiry warnings (highlighted if < 3 days)
- Verification notes display
- Actions: Confirm / Reject with reason dialog

---

### Tab 4: Enrollments
**Purpose:** History of verified and rejected enrollments.

**Components:**
- Summary cards (Verified count, Rejected count)
- List of verified enrollments
- Shows verification date and verifier
- Filterable by status

---

### Tab 5: Marketing
**Purpose:** Lead tracking and conversion analytics.

**Components:**
- 4 Marketing KPI Cards
- High Priority Leads table
- Recent Conversions table
- Training type breakdown

---

### Tab 6: Sales
**Purpose:** Revenue and sales performance analytics.

**Components:**
- 4 Sales KPI Cards
- Revenue by Country (bar chart with percentages)
- Revenue by Course Type (pie chart + legend)
- Payment method breakdown

---

## Backend API Endpoints

### 1. Operations Data
```http
GET /api/v1/payments/admin/operations/data/
```

**Query Parameters:**
- `country` (optional): Country code filter
- `start_date` (optional): YYYY-MM-DD format
- `end_date` (optional): YYYY-MM-DD format
- `search` (optional): Search query

**Response:**
```json
{
  "cash_payments": [...],
  "provisional_enrollments": [...],
  "verified_enrollments": [...],
  "rejected_enrollments": [...],
  "summary": {
    "total_revenue": 125000.00,
    "pending_cash_count": 15,
    "pending_cash_amount": 4500.00,
    "pending_verification_count": 8,
    "verified_count": 42,
    "rejected_count": 3
  },
  "allowed_countries": [...],
  "selected_country": "ZW"
}
```

---

### 2. Marketing Analytics
```http
GET /api/v1/payments/admin/marketing/analytics/
```

**Query Parameters:**
- `country` (optional): Country code filter
- `limit` (optional): Number of records (default: 50)

**Response:**
```json
{
  "stats": {
    "total_leads": 150,
    "high_priority_leads": 23,
    "cart_conversions": 45,
    "enrollment_conversions": 32,
    "cart_conversion_rate": 30.0,
    "enrollment_conversion_rate": 21.33
  },
  "high_priority_leads": [...],
  "recent_conversions": [...],
  "by_training_type": [...]
}
```

---

### 3. Sales Analytics
```http
GET /api/v1/payments/admin/sales/analytics/
```

**Query Parameters:**
- `country` (optional): Country code filter
- `start_date` (optional): YYYY-MM-DD format
- `end_date` (optional): YYYY-MM-DD format

**Response:**
```json
{
  "stats": {
    "total_revenue": 125000.00,
    "total_transactions": 85,
    "avg_order_value": 1470.59,
    "refund_rate": 3.5
  },
  "revenue_by_country": [...],
  "revenue_by_course_type": [...],
  "payment_method_breakdown": [...],
  "revenue_chart": [...]
}
```

---

## Role Assignment Configuration

### Backend Setup

**RoleAssignment Model:**
```python
# apps/users/models.py
class RoleAssignment(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    countries = models.ManyToManyField('localization.Country', blank=True)
    is_active = models.BooleanField(default=True)
```

### Admin Configuration

**To set up a Payment Admin with country restrictions:**

1. **Create User:**
   - Email: `payment.admin.zw@hosi.academy`
   - Role: Payment Admin (role_id = 1)

2. **Create Role Assignment:**
   ```python
   role = Role.objects.get(name='Payment Admin')
   assignment = RoleAssignment.objects.create(user=user, role=role)
   assignment.countries.add(Country.objects.get(code='ZW'))
   ```

3. **Result:**
   - Admin can only view Zimbabwe data
   - Country dropdown shows only Zimbabwe
   - All metrics filtered to Zimbabwe

---

## Security & Permissions

### Permission Checks

**Country-Based Access Control:**
```python
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def payment_admin_operations_data(request):
    country_code = request.query_params.get('country')
    allowed_countries = get_admin_allowed_countries(request.user)
    
    # Validate country permission
    if country_code and allowed_countries:
        if country_code not in [c['code'] for c in allowed_countries]:
            return Response(
                {'error': 'Permission denied for this country'},
                status=status.HTTP_403_FORBIDDEN
            )
```

### Audit Trail

**All verification actions are logged:**
- Who verified/rejected
- When it was verified
- Reason for rejection (if applicable)
- IP address and user agent

---

## Data Flow Diagram

```
┌─────────────────┐
│   Learner       │
│   Enrollment    │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Payment Method Selection       │
│  ┌──────────┐  ┌──────────────┐ │
│  │  Card    │  │  Cash/Bank   │ │
│  └──────────┘  └──────────────┘ │
└────────┬─────────┬──────────────┘
         │         │
         │         ▼
         │  ┌──────────────────┐
         │  │ Provisional      │
         │  │ Enrollment       │
         │  │ Status:          │
         │  │ cash_pending     │
         │  └────────┬─────────┘
         │           │
         │           ▼
         │  ┌──────────────────┐
         │  │ Payment Admin    │
         │  │ Dashboard        │
         │  │ - Country Filter │
         │  │ - Cash Tab       │
         │  │ - Verify/Reject  │
         │  └────────┬─────────┘
         │           │
         ▼           ▼
┌─────────────────────────────────┐
│  Enrollment Confirmed           │
│  - SSO URL Generated            │
│  - Email Notification           │
│  - AICERTS Sync                 │
└─────────────────────────────────┘
```

---

## Testing Guide

### Test Scenarios

**1. Cash Payment Flow:**
```
1. Create enrollment → Select "Cash/Bank Transfer"
2. Note reference code (e.g., PROV20260311ABC123)
3. Login as Payment Admin
4. Navigate to Payment Admin Dashboard
5. Verify cash payment appears in "Cash Payments" tab
6. Click "Verify Payment"
7. Confirm enrollment status changed to "confirmed"
8. Check learner received SSO URL
```

**2. Country Filtering:**
```
1. Login as Payment Admin with country restriction (e.g., Zimbabwe)
2. Open dashboard
3. Verify country dropdown shows only Zimbabwe (or auto-selected)
4. All data should be filtered to Zimbabwe only
5. Try accessing another country's data via API → Should return 403
```

**3. Marketing Leads:**
```
1. Create wishlist items with different dates
2. Set some as high priority (> 7 days old)
3. Convert some to enrollment
4. Login as Payment Admin
5. Navigate to Marketing tab
6. Verify high priority leads appear
7. Verify conversion rates calculated correctly
```

**4. Sales Analytics:**
```
1. Ensure transactions exist for multiple countries
2. Select date range (e.g., last 30 days)
3. Navigate to Sales tab
4. Verify revenue by country breakdown
5. Verify revenue by course type pie chart
6. Test country filter → data should update
```

---

## Troubleshooting

### Common Issues

**Issue 1: No data showing in dashboard**
- **Solution:** Check date range filter (may be too narrow)
- **Solution:** Verify country filter is not excluding data
- **Solution:** Check backend API response in network tab

**Issue 2: Country dropdown empty**
- **Solution:** Check RoleAssignment has countries configured
- **Solution:** Verify `/api/v1/admin/role-assignment/` endpoint returns data
- **Solution:** Check localization countries exist in database

**Issue 3: Verification action fails**
- **Solution:** Check user has Payment Admin role
- **Solution:** Verify provisional enrollment exists and not already processed
- **Solution:** Check backend logs for error details

**Issue 4: Marketing analytics not loading**
- **Solution:** Verify WishlistItem model exists and has data
- **Solution:** Check `/api/v1/payments/admin/marketing/analytics/` endpoint
- **Solution:** Ensure country filter is not excluding all data

---

## Future Enhancements

### Planned Features

1. **Bulk Payment Verification**
   - Select multiple cash payments
   - Verify all in one action
   - Export verification report

2. **Automated Payment Matching**
   - Bank statement integration
   - Auto-match payments to reference codes
   - Reduce manual verification workload

3. **Advanced Analytics**
   - Cohort analysis by country
   - Payment method trends
   - Seasonal revenue patterns

4. **Notifications**
   - Email alerts for high-value cash payments
   - SMS notifications for expiring enrollments
   - Daily summary reports

5. **Mobile Money Integration**
   - Direct mobile money verification
   - Real-time payment status updates
   - Automatic reconciliation

---

## Conclusion

The optimized Payment Admin Dashboard provides comprehensive tools for managing cash payments, provisional enrollments, marketing leads, and sales analytics. With country-based filtering, Payment Administrators can efficiently manage operations across multiple regions while maintaining strict access controls.

**Key Benefits:**
- ✅ Streamlined cash payment verification workflow
- ✅ Country-based access control for multi-region operations
- ✅ Integrated marketing and sales analytics
- ✅ Real-time revenue tracking and reporting
- ✅ Comprehensive audit trail for compliance

---

**Version:** 2.0
**Last Updated:** March 11, 2026
**Author:** LMS Development Team
