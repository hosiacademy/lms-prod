# LMS Database Setup Summary

**Date**: March 4, 2026  
**Status**: ✅ Complete

---

## 📊 Database State Summary

### 👨‍🏫 Instructors/Facilitators (role_id=2)

Instructors are stored in the `users` table with `role_id=2`. Each instructor has an optional `FacilitatorProfile` linked via OneToOne relationship.

| ID | Name | Email | Facilitator ID | Facilitator Type |
|----|------|-------|----------------|------------------|
| 1 | Takawira Mazando | takawira.mazando@hosiacademy.co.za | FAC-D749D3D7 | facilitator |
| 7 | Lohn Banda | lohn.banda@hosiacademy.co.za | FAC-6611298F | facilitator |

**Key Points:**
- Instructors are **Users** with `role_id=2`
- `FacilitatorProfile` is an **extension** table (OneToOne with User)
- Instructors are assigned to learnerships via `LearnershipProgramme.instructor` FK
- Instructors are **NOT** in enrollment tables (they teach, not enroll)

---

### 👥 Students (role_id=3)

| ID | Name | Email | Country |
|----|------|-------|---------|
| 2 | Tariro Moyo | tariro.moyo.zimbabwe@learner.hosiacademy.co.za | Zimbabwe |
| 3 | Wanjiru Omondi | wanjiru.omondi.kenya@learner.hosiacademy.co.za | Kenya |
| 4 | Thabo Dlamini | thabo.dlamini.southafrica@learner.hosiacademy.co.za | South Africa |
| 5 | Chanda Mwanza | chanda.mwanza.zambia@learner.hosiacademy.co.za | Zambia |
| 6 | Mulenga Phiri | mulenga.phiri.zambia@learner.hosiacademy.co.za | Zambia |

---

### 📚 Learnerships (Takawira Mazando's Courses)

| ID | Title | Instructor |
|----|-------|------------|
| 7 | AI Developer / Machine Learning Engineer Learnership | Takawira Mazando |
| 8 | AI Engineer / Deep Learning Specialist Learnership | Takawira Mazando |
| 9 | Cloud AI Engineer / MLOps Specialist Learnership | Takawira Mazando |
| 10 | Data Scientist / AI Data Engineer Learnership | Takawira Mazando |

---

### 💰 Payment → Enrollment Flow (Business Rule Enforced)

**Correct Business Flow:**
1. Student initiates purchase → **Order created** (status: pending/completed)
2. Student pays → **PaymentTransaction created** (status: successful)
3. ONLY after successful payment → **Enrollment created** (active: true)

**Enforcement:**
- All 20 enrollments now have corresponding payment records
- Payment status: 100% successful (20/20)
- Each enrollment is linked to a successful payment transaction

---

## 📈 Statistics

| Metric | Count |
|--------|-------|
| Instructors | 2 |
| Students | 5 |
| Countries Represented | 4 (ZW, KE, ZA, ZM) |
| Learnerships (Takawira) | 4 |
| Total Enrollments | 20 (5 students × 4 courses) |
| Total Orders | 20 |
| Total Payment Transactions | 20 |
| Payment Success Rate | 100% |

---

## 🔧 Database Schema Alignment

### Users Table
- Stores ALL user types (Admin, Instructor, Student)
- Differentiated by `role_id`:
  - `role_id=1` → Admin
  - `role_id=2` → Instructor/Facilitator
  - `role_id=3` → Student/Learner

### FacilitatorProfile Table
- OneToOne extension of User
- Contains instructor-specific data (facilitator_id, specialization, etc.)
- Created for both instructors (Takawira & Lohn)

### LearnershipProgramme Table
- Has `instructor` FK → users(id)
- Links instructor to the courses they teach

### LearnershipEnrollment Table
- Links students to programmes
- Created ONLY after successful payment

### Orders & PaymentTransactions Tables
- Orders: Payment intent/commitment
- PaymentTransactions: Actual payment records
- Both linked to user and each other

---

## ✅ Verification Commands

```bash
# Run from /home/tk/lms-prod/backend
cd /home/tk/lms-prod/backend

# Verify setup
/home/tk/lms-prod/backend/venv_linux/bin/python manage.py shell -c "
from apps.users.models import User
from apps.learnerships.models import LearnershipProgramme, LearnershipEnrollment
from django.db import connection

# Count records
print(f'Instructors: {User.objects.filter(role_id=2).count()}')
print(f'Students: {User.objects.filter(role_id=3).count()}')
print(f'Learnerships: {LearnershipProgramme.objects.filter(instructor_id=1).count()}')
print(f'Enrollments: {LearnershipEnrollment.objects.count()}')

# Verify payment-enrollment flow
with connection.cursor() as cursor:
    cursor.execute('''
        SELECT COUNT(*) FROM learnerships_learnershipenrollment le
        JOIN orders o ON o.user_id = le.user_id
        JOIN payment_transactions pt ON pt.order_id = o.id
        WHERE pt.status = %s
    ''', ['successful'])
    result = cursor.fetchone()
    print(f'Enrollments with successful payment: {result[0]}')
"
```

---

## 📝 Management Command Created

**Path**: `/home/tk/lms-prod/backend/apps/payments/management/commands/create_student_payments.py`

**Usage**:
```bash
python manage.py create_student_payments
```

This command demonstrates the correct business flow:
1. Creates Order
2. Creates PaymentTransaction (status=successful)
3. Creates Enrollment (only after payment)

---

**Generated**: March 4, 2026  
**Database**: hosiacademylms  
**Environment**: Development
