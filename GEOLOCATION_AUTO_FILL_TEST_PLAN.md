# Geolocation Auto-Fill Feature - Test Plan

## Overview
This document outlines the test cases for the company geolocation auto-fill feature in the enrollment flow. When a company enrolls, the enrollee's geolocation should be automatically set to match the company's location to avoid unnecessary repetition.

---

## Test Environment Setup

### Prerequisites
1. Flutter frontend running (`flutter run -d chrome` or device)
2. Backend API running
3. Test company account (or create new during test)
4. Test learner account (or create new during test)

---

## Test Cases

### Test Case 1: Corporate Enrollment Flow - Multi-Step Modal

**Objective:** Verify that when a company enrolls corporately, the learner's location is auto-filled.

**Steps:**
1. Navigate to a learnership programme page
2. Click "Enroll Now"
3. Select **"Corporate Enrollment"**
4. Fill in company details:
   - Company Name: "Test Corp Ltd"
   - Company Registration: "2024/123456/07"
   - Tax Number: "VAT123456789"
   - Contact Person: "John Manager"
   - Company Email: "test@company.com"
   - Company Phone: "+27 11 123 4567"
   - Company Address: "123 Business Park, Sandton"
   - **Company Location:** Select "South Africa" → "Gauteng" → "Johannesburg"
   - Postal Code: "2196"
   - Billing Contact: "Jane Finance"
   - Billing Email: "finance@company.com"
   - Billing Phone: "+27 11 123 4568"
   - Number of Learners: "1"
5. Click "Proceed to Payment"
6. Add learner details (name and email only)
7. Continue to learner information form

**Expected Results:**
- ✅ Learner form opens with location fields **pre-populated**:
  - Country: South Africa
  - State/Province: Gauteng
  - City: Johannesburg
- ✅ Phone ISO code should be set to "ZA" (South Africa)
- ✅ Emergency contact phone ISO code should also be "ZA"
- ✅ Learner can still modify the location if needed

---

### Test Case 2: Individual Enrollment After Company Selection

**Objective:** Verify individual learner form receives company location in corporate mode.

**Steps:**
1. Start corporate enrollment flow
2. Complete company form with location (e.g., Kenya → Nairobi → Nairobi)
3. Add learner name/email
4. Proceed to learner information step
5. Scroll to "Physical Address" section

**Expected Results:**
- ✅ Location dropdowns show Kenya → Nairobi → Nairobi by default
- ✅ Phone number field shows Kenyan flag (+254) by default
- ✅ Emergency contact phone also shows Kenyan flag

---

### Test Case 3: Company Location Change

**Objective:** Verify that changing company location updates learner location.

**Steps:**
1. Start corporate enrollment
2. Fill company form with Location A (e.g., South Africa → Western Cape → Cape Town)
3. Go back to company form (if possible) or start new enrollment
4. Fill company form with Location B (e.g., Zimbabwe → Harare → Harare)
5. Proceed to learner form

**Expected Results:**
- ✅ Learner location matches the **most recent** company location selected
- ✅ No caching of old location data
- ✅ Phone ISO codes update accordingly

---

### Test Case 4: Individual Enrollment (Non-Corporate)

**Objective:** Verify that individual enrollment is NOT affected by company location logic.

**Steps:**
1. Navigate to learnership page
2. Click "Enroll Now"
3. Select **"Individual Enrollment"**
4. Fill individual form

**Expected Results:**
- ✅ Location fields are **NOT** pre-populated (empty by default)
- ✅ User must manually select their location
- ✅ Phone ISO code defaults to "ZA" (or IP-based detection if implemented)

---

### Test Case 5: Company Enrollment Form - Location Data Submission

**Objective:** Verify company form submits location data correctly.

**Steps:**
1. Fill company enrollment form
2. Select location: Country → State → City
3. Submit form
4. Check network request payload (browser DevTools → Network tab)

**Expected Results:**
- ✅ Payload includes:
  ```json
  {
    "selected_country": <country_id>,
    "selected_state": <state_id>,
    "selected_city": <city_id>,
    "country_code": "ZA" // or appropriate code
  }
  ```
- ✅ All location IDs are integers
- ✅ Country code is a valid ISO 3166-1 alpha-2 code

---

### Test Case 6: Cross-Border Company

**Objective:** Verify auto-fill works for companies in different African countries.

**Steps:**
1. Start corporate enrollment
2. Fill company details with various African countries:
   - Test Case 6a: Nigeria → Lagos → Ikeja
   - Test Case 6b: Kenya → Mombasa → Mombasa
   - Test Case 6c: Ghana → Greater Accra → Accra
3. Proceed to learner form for each

**Expected Results:**
- ✅ Location auto-fills correctly for each country
- ✅ Phone ISO codes match selected country:
  - Nigeria: +234 (NG)
  - Kenya: +254 (KE)
  - Ghana: +233 (GH)
- ✅ No validation errors due to country-specific phone formats

---

### Test Case 7: Learner Can Override Auto-Filled Location

**Objective:** Verify learners can change auto-filled location if needed.

**Steps:**
1. Complete corporate enrollment with company in Johannesburg
2. Proceed to learner form
3. **Change** location to different city (e.g., Pretoria)
4. Complete and submit form

**Expected Results:**
- ✅ Learner can successfully change location
- ✅ Form validation passes with new location
- ✅ Submitted data contains learner's chosen location (not company's)

---

### Test Case 8: Company Location with No State/Province

**Objective:** Verify behavior when country has no states/provinces.

**Steps:**
1. Select a country that may not have state divisions
2. Fill company form
3. Proceed to learner form

**Expected Results:**
- ✅ No errors if state is null/empty
- ✅ City selection still works
- ✅ Learner form handles missing state gracefully

---

## Regression Tests

### Test Case 9: Existing Individual Enrollment Flow

**Objective:** Ensure existing individual enrollment still works.

**Steps:**
1. Test all existing individual enrollment pathways
2. Verify no breaking changes

**Expected Results:**
- ✅ Individual enrollment works as before
- ✅ No location-related errors
- ✅ Payment flow unaffected

---

### Test Case 10: Company Enrollment Without Location

**Objective:** Verify validation prevents company enrollment without location.

**Steps:**
1. Fill company form but **skip location selection**
2. Try to submit

**Expected Results:**
- ✅ Form validation shows error: "Country is required"
- ✅ Cannot proceed without location
- ✅ Clear error message displayed

---

## Technical Verification

### Browser Console Checks

**Steps:**
1. Open browser DevTools (F12)
2. Go to Console tab
3. Complete enrollment flow
4. Check for errors

**Expected Results:**
- ✅ No JavaScript/Flutter errors related to location
- ✅ No null pointer exceptions
- ✅ No type casting errors

---

### Network Request Inspection

**Steps:**
1. Open DevTools → Network tab
2. Complete enrollment
3. Find enrollment submission request
4. Inspect payload

**Expected Results:**
- ✅ Location data present in request
- ✅ IDs are integers (not strings)
- ✅ Country code is valid format

---

## Known Limitations

1. **Company location must be selected** - Auto-fill only works if company completes location fields
2. **Learner can override** - This is by design for flexibility
3. **No backend validation yet** - Consider adding backend validation that learner location matches company for corporate enrollments (optional)

---

## Success Criteria

- [ ] All test cases pass
- [ ] No console errors
- [ ] Location auto-fills correctly in corporate mode
- [ ] Individual enrollment unaffected
- [ ] Phone ISO codes update correctly
- [ ] Learners can override auto-filled location
- [ ] Works across multiple African countries

---

## Reporting Issues

If you find any issues during testing, please document:
1. Test case number
2. Steps to reproduce
3. Expected vs actual behavior
4. Browser/device information
5. Console errors (if any)
6. Network request/response (if applicable)

---

## Next Steps After Testing

1. Run tests on staging environment
2. Test with real company and learner accounts
3. Verify backend receives location data correctly
4. Check database stores location IDs properly
5. Test payment flow with auto-filled locations
6. Consider adding analytics to track auto-fill usage
