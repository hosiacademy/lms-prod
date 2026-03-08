# Learnership Academic Registration Form - Implementation Summary

**Date:** March 8, 2026
**Status:** ✅ Frontend Complete, ⏳ Backend Migration Applied

---

## Overview

The learnership enrollment form has been transformed into a **comprehensive academic registration form** - similar to university/college registration - with full student details and accurate payment-linked information.

---

## Frontend Implementation ✅ COMPLETE

### LearnerFormData Class - Comprehensive Fields

#### 1. Personal Details
- Full Name (First + Last)
- Email, Phone (with country code)
- ID Number, ID Type (ID/Passport/Asylum/Refugee)
- Date of Birth, Gender
- Race (for employment equity - SETA requirement)
- Disability Status (Yes/No)
- Nationality

#### 2. Physical & Postal Address
- Physical Address, Suburb, City, State, Country, Postal Code
- Postal Address (separate from physical)
- "Same as Physical" checkbox

#### 3. Academic Information
- Highest Qualification
- Institution where obtained
- Year of qualification
- Education Level
- Current Occupation
- Employer, Job Title
- Employment Status (Employed/Unemployed/Student/Self-employed)
- Monthly Income (for SETA reporting)
- Existing Skills

#### 4. Emergency Contact
- Name, Phone, Relationship
- Address

#### 5. Next of Kin (Separate)
- Name, Phone, Email, Relationship
- Address

#### 6. Medical & Accessibility
- Medical Conditions
- Allergies
- Current Medications
- Accessibility Needs
- Dietary Requirements

#### 7. Learning Support
- Requires Learning Support (Yes/No)
- Support Details
- Previous Learnership Experience (Yes/No)
- Previous Experience Details

#### 8. Documentation Checklist
- [ ] ID Copy
- [ ] Qualification Certificates
- [ ] Proof of Residence
- [ ] CV
- [ ] Motivational Letter

#### 9. Payment & Funding
- Funding Source (Self/Company/SETA/NSFAS/Other)
- Company Name, Registration, VAT (if company-funded)
- Purchase Order Number
- Requires Debit Order (Yes/No)
- **Bank Details for Debit Order:**
  - Bank Name
  - Account Number
  - Branch Code
  - Account Type (Savings/Cheque)
  - Account Holder Name

#### 10. Legal Declarations
- [ ] Terms & Conditions
- [ ] Data Protection (POPIA)
- [ ] Certification Declaration
- [ ] SETA Declaration (for SETA-funded)

#### 11. Additional Information
- Referral Source (How did you hear about us?)
- Additional Notes

---

## Backend Implementation ⏳ MIGRATION APPLIED

### Database Migration 0012

**Status:** Migration file created and applied successfully

**New Fields Added (50+ fields):**

```python
# Academic & Employment
highest_qualification
qualification_institution
qualification_year
education_level
employer
job_title
employment_status
monthly_income  # SETA reporting
existing_skills

# Demographics (SETA/Employment Equity)
race
disability
nationality

# Next of Kin
next_of_kin_name
next_of_kin_phone
next_of_kin_relationship
next_of_kin_email
next_of_kin_address

# Medical & Accessibility
medical_conditions
allergies
medications
accessibility_needs
dietary_requirements

# Learning Support
requires_learning_support
learning_support_details
has_previous_learnership_experience
previous_learnership_details

# Documentation Checklist
has_id_copy (Boolean)
has_qualification_certificates (Boolean)
has_proof_of_residence (Boolean)
has_cv (Boolean)
has_motivational_letter (Boolean)

# Payment & Funding
funding_source
company_vat_number
purchase_order_number

# Debit Order Details
requires_debit_order
bank_name
bank_account_number
bank_branch_code
bank_account_type
bank_account_holder_name

# Declarations
terms_accepted (Boolean)
data_protection_accepted (Boolean)
certification_declaration_accepted (Boolean)
seta_declaration_accepted (Boolean)

# Additional
referral_source
```

---

## Key Differences from Standard Enrollment

### Standard Masterclass Enrollment
- Name, Email, Phone
- Basic info
- Payment only

### Learnership Academic Registration
- **50+ comprehensive fields**
- **Full academic history**
- **Employment details** (for SETA reporting)
- **Demographics** (for employment equity)
- **Medical information** (for accommodation)
- **Next of Kin** (separate from emergency)
- **Documentation checklist** (compliance)
- **Bank details** (for debit orders)
- **Legal declarations** (SETA compliance)

---

## SETA Compliance Fields

These fields are specifically for SETA (Sector Education and Training Authority) reporting:

1. **Race** - Employment equity reporting
2. **Disability** - Disability equity reporting
3. **Monthly Income** - Economic status tracking
4. **Employment Status** - Unemployment tracking
5. **Highest Qualification** - NQF level tracking
6. **Existing Skills** - RPL (Recognition of Prior Learning)
7. **SETA Declaration** - Legal compliance

---

## Payment-Linked Details

### Accurate Debit Order Information
```
Bank Name → For debit order setup
Account Number → For monthly deductions
Branch Code → For bank verification
Account Type → Savings vs Cheque
Account Holder → Name verification
```

### Funding Source Tracking
```
Self-Funded → Student pays directly
Company-Funded → Company details + PO number
SETA-Funded → SETA declaration required
NSFAS-Funded → Government funding
Other → Alternative funding
```

---

## Form Validation

### Required Fields
- Personal Details (all)
- Address (all)
- Academic Information (qualification, occupation)
- Emergency Contact (all)
- Next of Kin (all)
- Funding Source
- Bank Details (if debit order required)
- Declarations (Terms, Data Protection, Certification)

### Conditional Validation
- Bank details required if debit order = Yes
- Company details required if company-funded
- SETA declaration if SETA-funded

---

## UI/UX Enhancements

### Form Sections (Clearly Organized)
1. **Personal Information** - Identity details
2. **Address Information** - Location details
3. **Academic Information** - Qualifications & employment
4. **Emergency Contact** - Primary emergency contact
5. **Next of Kin** - Legal next of kin
6. **Medical & Accessibility** - Health & accommodation
7. **Learning Support** - Special requirements
8. **Documentation** - Upload checklist
9. **Payment & Funding** - Payment method & bank details
10. **Declarations** - Legal agreements
11. **Additional Information** - Other details

### Visual Organization
- Section headers with icons
- Grouped related fields
- Clear labels and hints
- Conditional fields (shown/hidden based on selections)

---

## Data Usage

### SETA Reporting
- Demographics → Employment equity reports
- Qualifications → NQF level statistics
- Employment status → Unemployment tracking
- Income levels → Economic impact assessment

### Institutional Reporting
- Referral sources → Marketing effectiveness
- Completion rates → Programme success
- Funding sources → Revenue analysis

### Compliance
- POPIA → Data protection
- SETA → Accreditation requirements
- Employment Equity → Legal compliance

---

## Next Steps

### 1. Update Backend Model
Add all fields to `LearnershipEnrollment` model class (migration already applied to database)

### 2. Update Serializers
Create comprehensive serializer that handles all new fields

### 3. Update Enrollment Payload
Ensure frontend submission matches backend structure

### 4. Admin Interface
Add fieldsets in Django admin for easy review:
- Academic Information
- Employment Details
- Medical & Accessibility
- Payment & Bank Details
- Documentation Checklist

### 5. Reporting
Create SETA compliance reports
Create enrollment analytics dashboards

---

## Summary

**Frontend:** ✅ Complete - Comprehensive academic registration form with 50+ fields
**Backend:** ⏳ Migration applied - Model class needs field definitions
**Database:** ✅ Ready - Migration 0012 successfully applied

**This is now a proper academic registration form suitable for learnerships, with all the detail required for SETA compliance, employment equity reporting, and comprehensive student records.**
