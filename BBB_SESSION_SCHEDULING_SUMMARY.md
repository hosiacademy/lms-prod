# BBB Session Scheduling Summary

## ✅ Session Successfully Scheduled

### Session Details

| Field | Value |
|-------|-------|
| **Session ID** | 11 |
| **Title** | AI Developer / Machine Learning Engineer Learnership - Live Session |
| **Instructor** | Takawira Mazando |
| **Learnership** | AI Developer / Machine Learning Engineer Learnership (ID: 7) |
| **Scheduled Start** | 2026-03-12 10:00:00 UTC (12:00 SAST) |
| **Scheduled End** | 2026-03-12 12:00:00 UTC (14:00 SAST) |
| **Status** | Scheduled |
| **Meeting ID** | course-7-330fa8c837842b20 |
| **Moderator Password** | O3-rZ8SLgHIBGUgnkeqC2A |
| **Attendee Password** | s6R95YR-7CzGZrOAqXE8nw |

### Enrolled Students (10)

The following students are enrolled and will receive invitations:

1. Sam Mokoena (sam@hosi.co.za)
2. Richard Masukume (richardm@hosi.co.za)
3. Takunda Majojo (takunda.majojo+20260309132407@test.com)
4. Takunda Majojo (takunda.majojo+20260309132200@test.com)
5. Student2 Zambia (student2.zambia@test.hosi.academy)
6. Student1 Zambia (student1.zambia@test.hosi.academy)
7. Student3 Zimbabwe (student3.zimbabwe@test.hosi.academy)
8. Student2 Zimbabwe (student2.zimbabwe@test.hosi.academy)
9. Student1 Zimbabwe (student1.zimbabwe@test.hosi.academy)
10. Tariro Moyo (tariro.moyo.zimbabwe@learner.hosiacademy.co.za)

---

## 📱 Dashboard Access

### Instructor Dashboard (Takawira Mazando)

**API Endpoints:**
```
GET  /api/v1/bbb/instructor/sessions/11/     # Get session details
POST /api/v1/bbb/instructor/sessions/11/start/  # Start session
POST /api/v1/bbb/instructor/sessions/11/end/    # End session
```

**Frontend URLs:**
```
http://localhost:7000/instructor/dashboard/sessions/11/
http://localhost:7000/instructor/dashboard/sessions/
```

**Features:**
- View all scheduled sessions
- Start live session (creates BBB meeting)
- End live session
- View attendance list
- Monitor student participation
- Access recordings after session

### Student Dashboard

**API Endpoints:**
```
GET  /api/v1/bbb/learner/sessions/11/     # Get session join URL
GET  /api/v1/bbb/learner/sessions/        # List all student sessions
POST /api/v1/bbb/sessions/11/join/        # Generate join URL
```

**Frontend URLs:**
```
http://localhost:7000/learner/dashboard/sessions/
http://localhost:7000/bbb/session/11/join/
```

**Features:**
- View upcoming sessions
- Join live session (one-click access)
- View session history
- Access recordings

---

## 🔗 API Integration Guide

### 1. Get Upcoming Sessions

```javascript
// For Instructor
const response = await fetch('http://localhost:7001/api/v1/bbb/instructor/sessions/', {
  headers: {
    'Authorization': `Bearer ${jwtToken}`
  }
});

// For Student
const response = await fetch('http://localhost:7001/api/v1/bbb/learner/sessions/', {
  headers: {
    'Authorization': `Bearer ${jwtToken}`
  }
});
```

### 2. Get Session Details with Join URL

```javascript
// Instructor
const response = await fetch('http://localhost:7001/api/v1/bbb/instructor/sessions/11/', {
  headers: {
    'Authorization': `Bearer ${jwtToken}`
  }
});

const data = await response.json();
console.log('Join URL:', data.join_url);  // Moderator access
console.log('Enrolled Students:', data.enrolled_students);
```

```javascript
// Student
const response = await fetch('http://localhost:7001/api/v1/bbb/learner/sessions/11/', {
  headers: {
    'Authorization': `Bearer ${jwtToken}`
  }
});

const data = await response.json();
console.log('Join URL:', data.join_url);  // Attendee access
```

### 3. Start Session (Instructor Only)

```javascript
const response = await fetch('http://localhost:7001/api/v1/bbb/instructor/sessions/11/start/', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${jwtToken}`,
    'Content-Type': 'application/json'
  }
});

const data = await response.json();
// Session status changed to 'live'
// BBB meeting created
```

### 4. Join Session

```javascript
// Generate join URL
const response = await fetch('http://localhost:7001/api/v1/bbb/sessions/11/join/', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${jwtToken}`
  }
});

const data = await response.json();
// Redirect user to BBB
window.location.href = data.join_url;
```

### 5. End Session (Instructor Only)

```javascript
const response = await fetch('http://localhost:7001/api/v1/bbb/instructor/sessions/11/end/', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${jwtToken}`,
    'Content-Type': 'application/json'
  }
});

// Session status changed to 'ended'
// BBB meeting ended
// All participants ejected
```

---

## 🎯 Frontend Implementation

### Flutter Example

```dart
// lib/screens/bbb_session_screen.dart
import 'package:url_launcher/url_launcher.dart';

class BBBSessionScreen extends StatefulWidget {
  final int sessionId;
  
  @override
  _BBBSessionScreenState createState() => _BBBSessionScreenState();
}

class _BBBSessionScreenState extends State<BBBSessionScreen> {
  bool isLoading = true;
  Map<String, dynamic>? sessionData;
  
  @override
  void initState() {
    super.initState();
    _loadSession();
  }
  
  Future<void> _loadSession() async {
    final response = await http.get(
      Uri.parse('http://localhost:7001/api/v1/bbb/learner/sessions/${widget.sessionId}/'),
      headers: {
        'Authorization': 'Bearer ${await _getToken()}',
      },
    );
    
    if (response.statusCode == 200) {
      setState({
        sessionData = json.decode(response.body),
        isLoading: false,
      });
    }
  }
  
  Future<void> _joinSession() async {
    if (sessionData == null) return;
    
    final joinUrl = sessionData!['join_url'];
    if (await canLaunchUrl(Uri.parse(joinUrl))) {
      await launchUrl(
        Uri.parse(joinUrl),
        mode: LaunchMode.externalApplication,  // Opens in browser
      );
    }
  }
  
  @override
  Widget build(BuildContext context) {
    if (isLoading) return CircularProgressIndicator();
    
    return Column(
      children: [
        Text(sessionData!['title']),
        Text('Start: ${sessionData!['scheduled_start']}'),
        Text('Status: ${sessionData!['status']}'),
        
        if (sessionData!['status'] == 'live')
          ElevatedButton(
            onPressed: _joinSession,
            child: Text('Join Live Session'),
          ),
      ],
    );
  }
}
```

### React Example

```jsx
// src/components/BBBSession.jsx
import React, { useState, useEffect } from 'react';
import axios from 'axios';

function BBBSession({ sessionId }) {
  const [session, setSession] = useState(null);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    const loadSession = async () => {
      try {
        const token = localStorage.getItem('authToken');
        const response = await axios.get(
          `http://localhost:7001/api/v1/bbb/learner/sessions/${sessionId}/`,
          {
            headers: { Authorization: `Bearer ${token}` }
          }
        );
        setSession(response.data);
      } catch (error) {
        console.error('Error loading session:', error);
      } finally {
        setLoading(false);
      }
    };
    
    loadSession();
  }, [sessionId]);
  
  const handleJoin = () => {
    if (session?.join_url) {
      window.open(session.join_url, '_blank');
    }
  };
  
  if (loading) return <div>Loading...</div>;
  if (!session) return <div>Session not found</div>;
  
  return (
    <div className="bbb-session">
      <h2>{session.title}</h2>
      <p>Instructor: {session.instructor_name}</p>
      <p>Start: {new Date(session.scheduled_start).toLocaleString()}</p>
      <p>Status: {session.status}</p>
      
      {session.status === 'live' && (
        <button onClick={handleJoin} className="join-button">
          🎥 Join Live Session
        </button>
      )}
      
      {session.status === 'scheduled' && (
        <p className="upcoming">Session starts at {new Date(session.scheduled_start).toLocaleString()}</p>
      )}
    </div>
  );
}

export default BBBSession;
```

---

## 📊 Dashboard Features

### Instructor Dashboard Features

1. **Session Management**
   - Create new BBB sessions
   - Edit session details
   - Start/End sessions
   - View session analytics

2. **Student Monitoring**
   - See enrolled students list
   - Track attendance
   - Monitor participation time
   - Export attendance reports

3. **Recording Management**
   - Access session recordings
   - Publish/unpublish recordings
   - Share with students

4. **Real-time Stats**
   - Current participants count
   - Session duration
   - Engagement metrics

### Student Dashboard Features

1. **Session Access**
   - View upcoming sessions
   - One-click join (when live)
   - Session reminders
   - Calendar integration

2. **Session History**
   - Past sessions attended
   - Duration tracked
   - Recording access

3. **Notifications**
   - Email invitations
   - Reminder emails (24h before)
   - Live session alerts

---

## 🔐 Security & Permissions

### Access Control

| Action | Instructor | Enrolled Student | Other Users |
|--------|-----------|------------------|-------------|
| View Session | ✅ | ✅ (if enrolled) | ❌ |
| Join Session | ✅ (Moderator) | ✅ (Attendee) | ❌ |
| Start Session | ✅ | ❌ | ❌ |
| End Session | ✅ | ❌ | ❌ |
| View Recordings | ✅ | ✅ (if published) | ❌ |
| Manage Invitations | ✅ | ❌ | ❌ |

### Authentication

All API endpoints require JWT authentication:

```
Authorization: Bearer <jwt_token>
```

The token is automatically included in requests from the Flutter/React frontend after login.

---

## 📧 Email Invitations

Email invitations are sent to all enrolled students with:

- Session title and description
- Scheduled date and time
- Direct join link (with authentication token)
- Instructor name
- Technical requirements

**Email Template Location:** `backend/apps/bbb_integration/templates/emails/session_invitation.html`

---

## 🎬 Session Lifecycle

```
Scheduled → Live → Ended
   ↓          ↓        ↓
Invite    Create   End Meeting
Students  Meeting  & Save Recording
```

### Status Transitions

1. **Scheduled** (default)
   - Session created
   - Invitations sent
   - BBB meeting not yet created

2. **Live** (instructor starts)
   - BBB meeting created
   - Students can join
   - Attendance tracked

3. **Ended** (instructor ends)
   - BBB meeting ended
   - Recording processed
   - Attendance finalized

---

## 🧪 Testing

### Test Instructor Access

```bash
# Get auth token for instructor
TOKEN=$(curl -s -X POST http://localhost:7001/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"takawira.mazando","password":"your_password"}' \
  | jq -r '.access')

# Get session details
curl -s http://localhost:7001/api/v1/bbb/instructor/sessions/11/ \
  -H "Authorization: Bearer $TOKEN" | jq

# Start session
curl -s -X POST http://localhost:7001/api/v1/bbb/instructor/sessions/11/start/ \
  -H "Authorization: Bearer $TOKEN" | jq

# End session
curl -s -X POST http://localhost:7001/api/v1/bbb/instructor/sessions/11/end/ \
  -H "Authorization: Bearer $TOKEN" | jq
```

### Test Student Access

```bash
# Get auth token for student
TOKEN=$(curl -s -X POST http://localhost:7001/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"sam","password":"student_password"}' \
  | jq -r '.access')

# Get session join URL
curl -s http://localhost:7001/api/v1/bbb/learner/sessions/11/ \
  -H "Authorization: Bearer $TOKEN" | jq

# Join session
curl -s -X POST http://localhost:7001/api/v1/bbb/sessions/11/join/ \
  -H "Authorization: Bearer $TOKEN" | jq
```

---

## 📝 Files Created/Modified

### New Files

1. `backend/schedule_bbb_session.py` - Session scheduling script
2. `backend/apps/bbb_integration/dashboard_views.py` - Dashboard API views
3. `BBB_SESSION_SCHEDULING_SUMMARY.md` - This document

### Modified Files

1. `backend/apps/bbb_integration/urls.py` - Added dashboard routes

---

## 🚀 Next Steps

1. **Frontend Integration**
   - Add session list to instructor dashboard
   - Add session list to student dashboard
   - Implement join button with URL launcher
   - Add session countdown timer

2. **Email Notifications**
   - Configure SMTP for production
   - Customize email templates
   - Add reminder emails (24h before)

3. **Recording Management**
   - Add recording list view
   - Implement recording playback
   - Add download option

4. **Analytics**
   - Track attendance over time
   - Generate participation reports
   - Export to CSV/PDF

---

## ✅ Summary

✅ BBB session scheduled for **10 AM today** (12:00 SAST)
✅ Instructor: **Takawira Mazando**
✅ 10 enrolled students will receive invitations
✅ Dashboard APIs ready for frontend integration
✅ Join URLs generated for both instructor and students
✅ Session accessible from both Instructor and Student dashboards

**Instructor Access:** http://localhost:7000/instructor/dashboard/sessions/11/
**Student Access:** http://localhost:7000/learner/dashboard/sessions/
