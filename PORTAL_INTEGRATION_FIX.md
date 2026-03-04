# Instructor & Student Portal Integration

## Summary
Fixed the instructor and student portals to properly display assigned learnerships and enrolled courses from the backend database.

---

## Backend Changes

### 1. **LearnershipProgramme Model** (`apps/learnerships/models.py`)
Added `instructor` foreign key field to link instructors to their assigned programmes:

```python
instructor = models.ForeignKey(
    User,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='assigned_learnerships',
    verbose_name="Assigned Instructor",
)
```

**Migration**: `0009_learnershipprogramme_instructor.py`

### 2. **Learnership Views** (`apps/learnerships/views.py`)

#### Added Instructor Filter:
```python
# Instructors see only their assigned programmes
if self.request.user.is_authenticated and self.request.user.role_id == 2:
    instructor_param = self.request.query_params.get('instructor', None)
    if instructor_param == 'me':
        queryset = queryset.filter(instructor=self.request.user)
```

#### Added `my_learnerships` Endpoint:
```python
@action(detail=False, methods=['get'])
def my_learnerships(self, request):
    """Get learnerships assigned to the current instructor"""
    if not request.user.is_authenticated or request.user.role_id != 2:
        return Response({'error': 'Only instructors can access'}, status=403)
    
    learnerships = LearnershipProgramme.objects.filter(
        instructor=request.user,
        active=True
    )
    return Response(serializer.data)
```

#### Updated Enrollment ViewSet:
- Students see only their own enrollments
- Instructors see enrollments for their assigned programmes

### 3. **Learnership Serializers** (`apps/learnerships/serializers.py`)

Added display fields to `LearnershipEnrollmentSerializer`:
```python
programme_title = serializers.CharField(source='programme.title', read_only=True)
programme_slug = serializers.CharField(source='programme.slug', read_only=True)
instructor_name = serializers.CharField(source='programme.instructor.name', read_only=True)
instructor_id = serializers.IntegerField(source='programme.instructor.id', read_only=True, allow_null=True)
```

---

## Frontend Changes

### 1. **API Client** (`lib/src/core/api/api_client.dart`)

Added method to fetch instructor's assigned learnerships:
```dart
static Future<List<Learnership>> getInstructorLearnerships() async {
  final response = await get('/api/v1/learnerships/programmes/my_learnerships/');
  final items = _extractList(response.data);
  return items.map((e) => Learnership.fromJson(e)).toList();
}
```

### 2. **Instructor Dashboard** (`lib/src/presentation/pages/dashboard/instructor_dashboard.dart`)

#### Added State Variables:
```dart
List<Learnership> _teachingLearnerships = [];
bool _isLoadingLearnerships = true;
String? _learnershipsError;
```

#### Added Data Loading:
```dart
@override
void initState() {
  super.initState();
  _loadUserData();
  _loadInstructorLearnerships();
}

Future<void> _loadInstructorLearnerships() async {
  try {
    final learnerships = await ApiClient.getInstructorLearnerships();
    setState(() {
      _teachingLearnerships = learnerships;
      _isLoadingLearnerships = false;
    });
  } catch (e) {
    setState(() {
      _learnershipsError = e.toString();
      _isLoadingLearnerships = false;
    });
  }
}
```

#### Updated My Courses Widget:
- Shows loading state
- Shows error state with retry button
- Shows empty state if no courses assigned
- Displays list of assigned learnerships with:
  - Title
  - Specialization
  - Delivery mode
  - Duration
  - Active status

### 3. **Student Dashboard** (`lib/src/presentation/pages/dashboard/student_dashboard.dart`)

Updated `_fetchEnrolledCourses()` to fetch both:
1. **AICERTS enrollments** (existing)
2. **Learnership enrollments** (new)

```dart
// Fetch Learnership enrollments
final learnershipResponse = await ApiClient.get('/api/v1/learnerships/enrollments/');
if (learnershipResponse.statusCode == 200) {
  final List<dynamic> learnershipData = learnershipResponse.data;
  for (var item in learnershipData) {
    _enrolledCourses.add({
      'id': item['programme']?.toString() ?? item['id'].toString(),
      'title': item['programme_title'] ?? 'Learnership',
      'progress': 0.0,
      'instructor': item['instructor_name'] ?? 'Instructor',
      'isLearnership': true,
      'enrolledAt': item['enrolled_at'],
    });
  }
}
```

---

## API Endpoints

### Instructor Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/learnerships/programmes/my_learnerships/` | Get instructor's assigned learnerships |
| GET | `/api/v1/learnerships/programmes/?instructor=me` | Filter programmes by current instructor |
| GET | `/api/v1/learnerships/enrollments/` | Get enrollments for instructor's programmes |

### Student Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/learnerships/enrollments/` | Get student's enrollments |
| GET | `/api/v1/learnerships/programmes/` | Get all active programmes |

---

## Test Data

### Instructors (2)
| Name | Email | Assigned Programmes |
|------|-------|-------------------|
| **Takawira Mazando** | takawira.mazando@hosiacademy.co.za | Blue Teamer, Bug Hunter, Red Teamer |
| **Lohn Banda** | lohn.banda@hosiacademy.co.za | SOC Analyst, Security Engineer, Security Consultant |

### Students (5) - All enrolled in 4 programmes each
| Name | Email | Country |
|------|-------|---------|
| Tariro Moyo | tariro.moyo.zimbabwe@learner.hosiacademy.co.za | Zimbabwe |
| Wanjiru Omondi | wanjiru.omondi.kenya@learner.hosiacademy.co.za | Kenya |
| Thabo Dlamini | thabo.dlamini.southafrica@learner.hosiacademy.co.za | South Africa |
| Chanda Mwanza | chanda.mwanza.zambia@learner.hosiacademy.co.za | Zambia |
| Mulenga Phiri | mulenga.phiri.zambia@learner.hosiacademy.co.za | Zambia |

**All passwords**: `Student@2026!` / `Instructor@2026!`

---

## Files Modified

### Backend
- `/home/tk/lms-prod/backend/apps/learnerships/models.py`
- `/home/tk/lms-prod/backend/apps/learnerships/views.py`
- `/home/tk/lms-prod/backend/apps/learnerships/serializers.py`
- `/home/tk/lms-prod/backend/apps/learnerships/migrations/0009_learnershipprogramme_instructor.py` (new)

### Frontend
- `/home/tk/lms-prod/frontend/lib/src/core/api/api_client.dart`
- `/home/tk/lms-prod/frontend/lib/src/presentation/pages/dashboard/instructor_dashboard.dart`
- `/home/tk/lms-prod/frontend/lib/src/presentation/pages/dashboard/student_dashboard.dart`

---

## Testing

### Backend Test
```bash
python manage.py shell -c "
from apps.learnerships.models import LearnershipEnrollment
from apps.learnerships.serializers import LearnershipEnrollmentSerializer

# Test student enrollments
student = User.objects.filter(role_id=3).first()
enrollments = LearnershipEnrollment.objects.filter(user=student, active=True)
for e in enrollments:
    serializer = LearnershipEnrollmentSerializer(e)
    print(f'{serializer.data[\"programme_title\"]} - {serializer.data[\"instructor_name\"]}')

# Test instructor learnerships
instructor = User.objects.get(email='takawira.mazando@hosiacademy.co.za')
learnerships = LearnershipProgramme.objects.filter(instructor=instructor, active=True)
for l in learnerships:
    print(f'{l.title}')
"
```

### Frontend Test
1. Login as instructor: `takawira.mazando@hosiacademy.co.za` / `Instructor@2026!`
2. Navigate to "My Courses" tab
3. Should see 3 assigned learnerships

4. Login as student: `tariro.moyo.zimbabwe@learner.hosiacademy.co.za` / `Student@2026!`
5. Navigate to dashboard
6. Should see 4 enrolled learnerships

---

## Status
✅ **Complete** - March 3, 2026
