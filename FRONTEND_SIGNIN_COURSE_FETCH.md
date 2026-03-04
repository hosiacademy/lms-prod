# Frontend Sign-In & Course Fetching Implementation

**Date**: March 4, 2026  
**Status**: ✅ Implemented

---

## 🎯 Implementation Summary

This document describes the implementation of automatic course fetching when students and instructors sign in to their respective portals.

### Business Flow

```
User Login
    ↓
AuthService.login() → Authenticate & Save Session
    ↓
AuthService.fetchPostLoginData() → Fetch Courses (NEW)
    ↓
Navigate to Welcome Screen
    ↓
Dashboard initState() → Refresh Course Data
    ↓
Display in:
  - "My Courses" tab/page
  - "Active Courses" count (stats card)
  - Course access links
```

---

## 📚 Student Portal Flow

### 1. Login (`auth_service.dart`)

```dart
static Future<bool> login({
  required String email,
  required String password,
}) async {
  // ... authentication logic ...
  
  // After successful login:
  // 1. Save tokens and user data
  // 2. Fetch profile from backend
  // 3. Save role_id (3 = learner)
}
```

### 2. Post-Login Data Fetch (NEW)

```dart
static Future<Map<String, dynamic>> fetchPostLoginData() async {
  final roleId = await getUserRoleId();
  
  if (roleId == 3) {
    // Student: Fetch enrolled courses
    final results = await Future.wait([
      ApiClient.getAICertsEnrollments(),
      ApiClient.getMyEnrollments(),
    ]);
    
    // Merge AICERTS and native enrollments
    // Filter only 'enrolled' status courses
    // Return course list with count
  }
}
```

### 3. Login Side Sheet (`login_side_sheet.dart`)

```dart
final success = await AuthService.login(...);

if (success) {
  // Fetch courses immediately after login
  AuthService.fetchPostLoginData();
  
  // Navigate to student welcome screen
  context.go('/welcome/student');
}
```

### 4. Student Dashboard (`student_dashboard.dart`)

```dart
@override
void initState() {
  super.initState();
  _loadLearnerData();
  _fetchEnrolledCourses(); // ← Fetches on dashboard load
  _fetchUpcomingSessions();
}

Future<void> _fetchEnrolledCourses() async {
  // Fetch AICERTS enrollments
  final aicertsResponse = await ApiClient.get('/api/v1/aicerts/enrollments/');
  
  // Fetch Learnership enrollments
  final learnershipResponse = await ApiClient.get('/api/v1/learnerships/enrollments/');
  
  // Merge and display in "My Courses"
}
```

### 5. Student Portal Page (`student_portal_page.dart`)

```dart
@override
void initState() {
  super.initState();
  _fetchEnrollments(); // ← Fetches on portal load
}

Future<void> _fetchEnrollments() async {
  final results = await Future.wait([
    ApiClient.getAICertsEnrollments(),
    ApiClient.getMyEnrollments(),
  ]);
  
  // Merge into unified _PortalCourse list
  // Display in:
  //   - Dashboard stats (Enrolled, Completed, In Progress)
  //   - My Courses tab
  //   - Recent Activity cards
}
```

---

## 👨‍🏫 Instructor Portal Flow

### 1. Post-Login Data Fetch (NEW)

```dart
static Future<Map<String, dynamic>> fetchPostLoginData() async {
  final roleId = await getUserRoleId();
  
  if (roleId == 2) {
    // Instructor: Fetch assigned learnerships
    final learnerships = await ApiClient.getInstructorLearnerships();
    
    // Return course list with count
  }
}
```

### 2. Instructor Dashboard (`instructor_dashboard.dart`)

```dart
@override
void initState() {
  super.initState();
  _loadUserData();
  _loadInstructorLearnerships(); // ← Fetches on dashboard load
}

Future<void> _loadInstructorLearnerships() async {
  final learnerships = await ApiClient.getInstructorLearnerships();
  
  setState(() {
    _teachingLearnerships = learnerships;
  });
  
  // Display in:
  //   - Dashboard stats (Courses count)
  //   - Courses tab
  //   - Quick Actions
}
```

---

## 📊 Data Display Locations

### Student Dashboard

| Location | Data Source | Display |
|----------|-------------|---------|
| **Dashboard Stats** | `_enrolledCourses.length` | "Enrolled Courses" count |
| **My Courses Tab** | `_fetchEnrolledCourses()` | Full course list with progress |
| **Recent Activity** | `_enrolledCourses.take(3)` | Last 3 enrolled courses |
| **Course Cards** | AICERTS + Native enrollments | Launch links, progress bars |

### Instructor Dashboard

| Location | Data Source | Display |
|----------|-------------|---------|
| **Dashboard Stats** | `_teachingLearnerships.length` | "Courses" count |
| **Courses Tab** | `_loadInstructorLearnerships()` | Full learnership list |
| **Quick Actions** | `_teachingLearnerships` | "My Courses" button |
| **Chat Panel** | `_teachingLearnerships` | Course-specific chats |

---

## 🔧 API Endpoints Used

### Student Enrollments

```dart
// AICERTS enrollments
GET /api/v1/aicerts/enrollments/
Response: [
  {
    "id": 1,
    "course_title": "AI Developer",
    "aicerts_enrollment_status": "enrolled",
    "progress_percentage": 45.5,
    "enrolled_at": "2026-03-01T10:00:00Z"
  }
]

// Native enrollments (payments)
GET /api/v1/payments/enrollments/
Response: [
  {
    "id": 1,
    "enrolled_item_name": "Machine Learning Learnership",
    "status": "enrolled",
    "enrollment_type": "learnership",
    "enrolled_at": "2026-03-01T10:00:00Z"
  }
]
```

### Instructor Courses

```dart
// Instructor's assigned learnerships
GET /api/v1/learnerships/programmes/my_learnerships/
Response: [
  {
    "id": 7,
    "title": "AI Developer / Machine Learning Engineer Learnership",
    "specialization": "AI & ML",
    "active": true,
    "instructor": 1
  }
]
```

---

## ✅ Test Credentials

### Student Accounts

| Email | Password | Role | Expected Courses |
|-------|----------|------|------------------|
| `tariro.moyo.zimbabwe@learner.hosiacademy.co.za` | `Student@2026!` | learner | 4 AI courses |
| `wanjiru.omondi.kenya@learner.hosiacademy.co.za` | `Student@2026!` | learner | 4 AI courses |
| `thabo.dlamini.southafrica@learner.hosiacademy.co.za` | `Student@2026!` | learner | 4 AI courses |
| `chanda.mwanza.zambia@learner.hosiacademy.co.za` | `Student@2026!` | learner | 4 AI courses |
| `mulenga.phiri.zambia@learner.hosiacademy.co.za` | `Student@2026!` | learner | 4 AI courses |

### Instructor Accounts

| Email | Password | Role | Expected Courses |
|-------|----------|------|------------------|
| `takawira.mazando@hosiacademy.co.za` | `Instructor@2026!` | instructor | 4 AI learnerships |
| `lohn.banda@hosiacademy.co.za` | (see admin) | instructor | Security learnerships |

---

## 🐛 Troubleshooting

### Issue: Courses not showing after login

**Check:**
1. Verify login was successful: `print('✅ LOGIN SUCCESS')`
2. Check if `fetchPostLoginData()` was called: `print('🔄 Fetching post-login course data...')`
3. Verify API responses in network tab
4. Check console for errors: `print('❌ ERROR fetching post-login data: $e')`

### Issue: Wrong course count

**Check:**
1. Verify enrollment status filtering (`status == 'enrolled'`)
2. Check for duplicate AICERTS vs native enrollments
3. Ensure `custom_selection` type is excluded

### Issue: Instructor courses not loading

**Check:**
1. Verify instructor is assigned to learnerships in database
2. Check API endpoint: `/api/v1/learnerships/programmes/my_learnerships/`
3. Verify `instructor_id` field in `learnerships_learnershipprogramme` table

---

## 📝 Code Changes Summary

### Modified Files

1. **`auth_service.dart`**
   - Added `fetchPostLoginData()` method
   - Fetches courses immediately after login
   - Role-based logic (student vs instructor)

2. **`login_side_sheet.dart`**
   - Added call to `AuthService.fetchPostLoginData()`
   - Triggers course fetch before navigation

### Existing Files (No Changes Needed)

These files already have proper `initState()` fetching:

- `student_dashboard.dart` - `_fetchEnrolledCourses()`
- `student_portal_page.dart` - `_fetchEnrollments()`
- `instructor_dashboard.dart` - `_loadInstructorLearnerships()`

---

## 🚀 Next Steps

1. **Test with real credentials** - Use test accounts above
2. **Verify course counts** - Check "Active Courses" matches database
3. **Test course access** - Click "Launch Course" buttons
4. **Monitor API calls** - Check network tab for successful responses

---

**Implementation Complete**: March 4, 2026  
**Backend Database**: ✅ Aligned (Payment → Enrollment flow)  
**Frontend Integration**: ✅ Complete (Sign-in → Course Fetch)
