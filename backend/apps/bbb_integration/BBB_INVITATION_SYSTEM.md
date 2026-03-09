# BBB Session Invitation & Recording System

## Overview

This document describes the optimized BigBlueButton (BBB) integration that enables:
1. **Email Invitations** - Invite students to BBB sessions via email
2. **Auto-Invite** - Automatically invite all enrolled students when a session is created
3. **1-on-1 Chat Invites** - Send chat invitations alongside session invites
4. **Student Dashboard** - Recordings automatically appear in student dashboards
5. **Recording Notifications** - Email students when session recordings become available

---

## Features

### 1. Email Invitations

Instructors can invite students to BBB sessions by email. Each invitation includes:
- Session title, description, and schedule
- Instructor name
- Unique join URL with invitation token
- 1-on-1 chat access link

**Email Templates:**
- Session Invitation (HTML + Text)
- Session Reminder (1 hour before start)
- Chat Invitation
- Recording Available Notification

### 2. Auto-Invite Enrolled Students

When an instructor creates a session for a course, all enrolled students are automatically invited:
- System queries `Enrollment` model for students with `status='enrolled'`
- Sends both session invitation and chat invitation
- Tracks invitation status (pending → sent → opened → joined)

### 3. 1-on-1 Chat Integration

Each invitation includes access to a 1-on-1 chat with the instructor:
- Separate email with chat access link
- Tracks whether chat invite was sent and accepted
- Chat remains available during and after the session

### 4. Student Dashboard Integration

Students can access their sessions via new API endpoints:

**My Invitations:**
```
GET /api/bbb/student/my_invitations/
```
Returns all session invitations for the current student.

**My Recordings:**
```
GET /api/bbb/student/my_recordings/
```
Returns all published recordings from sessions the student was invited to or attended.

**My Sessions:**
```
GET /api/bbb/student/my_sessions/
```
Returns upcoming and past sessions for the student.

**Accept Invitation:**
```
POST /api/bbb/student/accept_invitation/
Body: { "token": "invitation_token" }
```
Accepts an invitation and returns the BBB join URL.

### 5. Recording Notifications

When a session ends and recording is synced:
- System automatically notifies all invited students
- Email includes direct link to recording in student dashboard
- Recording appears in "My Recordings" endpoint

---

## Database Models

### SessionInvitation Model

```python
class SessionInvitation(models.Model):
    session = ForeignKey(LiveSession)
    email = EmailField()
    student_name = CharField()
    status = CharField(choices=[pending, sent, opened, joined, expired])
    invitation_token = CharField(unique=True)
    sent_at = DateTimeField()
    opened_at = DateTimeField()
    joined_at = DateTimeField()
    chat_invitation_sent = BooleanField()
    chat_invitation_accepted = BooleanField()
    metadata = JSONField()
```

**Indexes:**
- `(session, status)` - Fast lookup by session and status
- `(email, status)` - Fast lookup by student email
- `(invitation_token)` - Fast token validation

---

## API Endpoints

### Instructor Endpoints

#### Invite Students to Session
```
POST /api/bbb/sessions/{id}/invite_students/
```

**Request:**
```json
{
  "students": [
    {"email": "student1@example.com", "name": "Student One"},
    {"email": "student2@example.com", "name": "Student Two"}
  ],
  "send_chat_invite": true
}
```

**Response:**
```json
{
  "message": "Invitations sent successfully",
  "invitations_sent": 2,
  "session_id": "session-abc123"
}
```

#### Auto-Invite Enrolled Students
```
POST /api/bbb/sessions/{id}/auto_invite/
```

Automatically invites all students enrolled in the course.

**Response:**
```json
{
  "message": "Auto-invitations sent successfully",
  "invitations_sent": 15,
  "session_id": "session-abc123"
}
```

#### View Invitations
```
GET /api/bbb/sessions/{id}/invitations/
```

Returns list of all invitations for the session with status.

### Student Endpoints

See "Student Dashboard Integration" section above.

---

## Admin Interface

### Session Invitation Admin

**Location:** Django Admin → BBB Integration → Session Invitations

**Features:**
- View all invitations with status badges
- Filter by status, chat invitation status, date
- Search by email, student name, session title
- Bulk actions:
  - Resend selected invitations
  - Send chat invitations
  - Mark as sent

### Live Session Admin

**New Action:** "Auto-invite enrolled students"

Select multiple sessions and run the action to invite all enrolled students at once.

---

## Email Service

### BBBSessionEmailService Class

Located in: `apps/bbb_integration/email_service.py`

**Methods:**
- `send_session_invitation(invitation, session)` - Send session invite
- `send_session_reminder(invitation, session)` - Send reminder (1 hour before)
- `send_chat_invitation(invitation, session)` - Send chat invite
- `send_recording_available(invitation, session, recording_url)` - Notify about recording
- `invite_student_to_session(session, email, name, send_chat_invite)` - Complete flow
- `invite_all_enrolled_students(session, students, send_chat_invite)` - Bulk invite

---

## Workflow

### Creating a Session (Instructor)

1. Instructor creates BBB session via API or Admin
2. System auto-invites all enrolled students (or instructor invites manually)
3. For each student:
   - SessionInvitation record created
   - Invitation email sent
   - Chat invitation email sent
   - Status: `pending` → `sent`

### Student Receives Invitation

1. Student receives email with session details
2. Clicks "Join Session" button
3. System validates invitation token
4. Student redirected to BBB with join URL
5. Invitation status: `sent` → `opened` → `joined`

### Session Recording

1. Instructor ends session
2. BBB recording synced to database
3. System sends "Recording Available" email to all invited students
4. Recording appears in student's "My Recordings" dashboard

---

## Configuration

### Email Settings

Ensure Django email settings are configured:

```python
# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-password'
DEFAULT_FROM_EMAIL = 'Hosi Academy <noreply@hosi.academy>'
```

### Frontend URL

For recording links:

```python
# settings.py
FRONTEND_URL = 'https://hosi.academy'  # or http://localhost:3000 for dev
```

---

## Testing

### Manual Testing

1. **Create Session:**
   ```bash
   # Via Django Admin or API
   POST /api/bbb/sessions/
   ```

2. **Auto-Invite:**
   ```bash
   POST /api/bbb/sessions/{id}/auto_invite/
   ```

3. **Check Invitations:**
   ```bash
   GET /api/bbb/sessions/{id}/invitations/
   ```

4. **Student View:**
   ```bash
   # Login as student
   GET /api/bbb/student/my_invitations/
   GET /api/bbb/student/my_recordings/
   ```

### Email Testing

Use Django's console email backend for development:

```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

Emails will be printed to console instead of sent.

---

## Migration

Apply the migration to create the `SessionInvitation` model:

```bash
cd backend
python manage.py migrate bbb_integration
```

---

## Troubleshooting

### Invitations Not Sending

1. Check email configuration in `settings.py`
2. Verify SMTP credentials
3. Check Django logs for email errors
4. Test with console email backend

### Recordings Not Appearing

1. Verify session `has_recording=True`
2. Check `SessionRecording` records exist
3. Ensure recordings are `published=True`
4. Verify student was invited to the session

### Invitation Token Invalid

1. Check token exists in `SessionInvitation` table
2. Verify token not expired (24 hours after session end)
3. Check invitation status is not `expired`

---

## Future Enhancements

- [ ] SMS invitations for students without email
- [ ] Calendar invite (.ics) attachment
- [ ] Reminder customization (multiple reminders)
- [ ] Waiting room for invited students
- [ ] Attendance tracking via invitation token
- [ ] Bulk invitation via CSV upload
- [ ] Invitation templates customization

---

## Files Modified/Created

### Models
- `apps/bbb_integration/models.py` - Added `SessionInvitation` model

### Services
- `apps/bbb_integration/email_service.py` - New email service
- `apps/bbb_integration/services.py` - Added invitation methods

### Views
- `apps/bbb_integration/views.py` - Added student endpoints and invite actions

### Serializers
- `apps/bbb_integration/serializers.py` - Added invitation serializers

### URLs
- `apps/bbb_integration/urls.py` - Added student router

### Admin
- `apps/bbb_integration/admin.py` - Added invitation admin

### Templates
- `apps/bbb_integration/templates/bbb_integration/emails/` - Email templates

### Migrations
- `apps/bbb_integration/migrations/0003_sessioninvitation.py` - New model migration

---

## Support

For issues or questions, contact the development team or create an issue in the project tracker.
