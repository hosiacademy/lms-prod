# Takawira Mazando & African Students - Test Case Summary

## Overview
This document summarizes the test case setup for Instructor **Takawira Mazando** and his 5 African students enrolled in 4 Learnerships with proper payment flow.

---

## 👨‍🏫 Instructor: Takawira Mazando

| Field | Value |
|-------|-------|
| **Name** | Takawira Mazando |
| **Email** | `takawira.mazando@hosiacademy.co.za` |
| **Password** | `Instructor@2026!` |
| **Role** | Instructor (role_id=2) |
| **User ID** | 10 |

### Assigned Learnerships (4):
1. AI Developer / Machine Learning Engineer Learnership (ID: 1)
2. AI Engineer / Deep Learning Specialist Learnership (ID: 2)
3. Cloud AI Engineer / MLOps Specialist Learnership (ID: 3)
4. Data Scientist / AI Data Engineer Learnership (ID: 4)

---

## 👥 African Students (5)

All students are enrolled in **all 4 learnerships** taught by Takawira Mazando.

### 1. Tariro Moyo - Zimbabwe 🇿🇼
| Field | Value |
|-------|-------|
| **Email** | `tariro.moyo.zimbabwe@learner.hosiacademy.co.za` |
| **Password** | `Student@2026!` |
| **Role** | Learner (role_id=3) |
| **User ID** | 13 |
| **Country** | Zimbabwe |
| **Enrollments** | 4 (all learnerships) |
| **Payment Orders** | 4 (completed) |

### 2. Wanjiru Omondi - Kenya 🇰🇪
| Field | Value |
|-------|-------|
| **Email** | `wanjiru.omondi.kenya@learner.hosiacademy.co.za` |
| **Password** | `Student@2026!` |
| **Role** | Learner (role_id=3) |
| **User ID** | 14 |
| **Country** | Kenya |
| **Enrollments** | 4 (all learnerships) |
| **Payment Orders** | 4 (completed) |

### 3. Thabo Dlamini - South Africa 🇿🇦
| Field | Value |
|-------|-------|
| **Email** | `thabo.dlamini.southafrica@learner.hosiacademy.co.za` |
| **Password** | `Student@2026!` |
| **Role** | Learner (role_id=3) |
| **User ID** | 15 |
| **Country** | South Africa |
| **Enrollments** | 4 (all learnerships) |
| **Payment Orders** | 4 (completed) |

### 4. Chanda Mwanza - Zambia 🇿🇲
| Field | Value |
|-------|-------|
| **Email** | `chanda.mwanza.zambia@learner.hosiacademy.co.za` |
| **Password** | `Student@2026!` |
| **Role** | Learner (role_id=3) |
| **User ID** | 16 |
| **Country** | Zambia |
| **Enrollments** | 4 (all learnerships) |
| **Payment Orders** | 4 (completed) |

### 5. Mulenga Phiri - Zambia 🇿🇲
| Field | Value |
|-------|-------|
| **Email** | `mulenga.phiri.zambia@learner.hosiacademy.co.za` |
| **Password** | `Student@2026!` |
| **Role** | Learner (role_id=3) |
| **User ID** | 17 |
| **Country** | Zambia |
| **Enrollments** | 4 (all learnerships) |
| **Payment Orders** | 4 (completed) |

---

## 💰 Payment & Enrollment Flow

The enrollment followed the proper payment flow as documented:

### Sequence Executed:
1. **User Creation** - Student accounts created with proper country/location data
2. **Enrollment Creation** - `LearnershipEnrollment` records linking students to programmes
3. **Order Creation** - `Order` records with tracking references
4. **Payment Transaction** - `PaymentTransaction` records with status='successful'

### Database Records Created:
- **5 Users** (role_id=3, Learner)
- **20 Enrollments** (5 students × 4 learnerships)
- **20 Orders** (completed status)
- **20 PaymentTransactions** (successful status)

### Payment Metadata Includes:
- `enrollment_id` - Link to enrollment record
- `programme_id` - Learnership programme ID
- `programme_title` - Learnership title
- `instructor_id` - Takawira Mazando's ID (10)
- `instructor_name` - Takawira Mazando
- `country` - Student's country code (ZW, KE, ZA, ZM)
- `payment_method` - 'card' (simulated)
- `status` - 'successful'

---

## 🔐 Access Instructions

### Instructor Portal
1. Navigate to the Instructor Portal
2. Login with:
   - Email: `takawira.mazando@hosiacademy.co.za`
   - Password: `Instructor@2026!`
3. Takawira will see his 4 assigned learnerships

### Student Portal
1. Navigate to the Student/Learner Portal
2. Login with any student credentials above
3. Students will see their 4 enrolled learnerships

---

## 📁 Implementation Files

### Backend Management Command
**Path**: `/home/tk/lms-prod/backend/apps/learnerships/management/commands/create_takawira_students.py`

**Usage**:
```bash
docker exec lms-prod-backend-1 python manage.py create_takawira_students
```

### Frontend Test Credentials
**Path**: `/home/tk/lms-prod/frontend/lib/src/core/services/auth_service.dart`

Test credentials added to `_testCredentials` map for development login.

---

## ✅ Verification

Run this command to verify the setup:
```bash
docker exec lms-prod-backend-1 python manage.py shell -c "
from apps.users.models import User
from apps.learnerships.models import LearnershipEnrollment

instructor = User.objects.get(email='takawira.mazando@hosiacademy.co.za')
print(f'Instructor: {instructor.name}')

students = User.objects.filter(
    email__contains='learner.hosiacademy.co.za',
    role_id=3
)[:5]

for s in students:
    enrollments = LearnershipEnrollment.objects.filter(user=s, active=True)
    print(f'{s.name} ({s.country.name}): {enrollments.count()} enrollments')
"
```

---

## 📊 Summary Statistics

| Metric | Count |
|--------|-------|
| Instructor | 1 |
| Students | 5 |
| Countries | 4 (ZW, KE, ZA, ZM×2) |
| Learnerships | 4 |
| Total Enrollments | 20 |
| Total Payment Orders | 20 |
| Total Payment Transactions | 20 |

---

**Created**: March 3, 2026  
**Test Case Type**: African Multi-Country Enrollment with Payment Flow  
**Status**: ✅ Complete
