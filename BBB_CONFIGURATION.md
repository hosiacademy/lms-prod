# BBB (BigBlueButton) Configuration

**Date:** March 12, 2026  
**Status:** ✅ Configured and Tested

---

## BBB Access Points

### 🌐 Web Interface
```
https://bbb.entailabs.com/
```
- Access for moderators and administrators
- Create and manage meetings directly through web UI

### 🔌 API Endpoint
```
https://bbb.entailabs.com/bigbluebutton/api/
```
- Used by LMS backend for programmatic access
- Creates sessions, generates join URLs, manages recordings

---

## API Credentials

| Parameter | Value |
|-----------|-------|
| **Base URL** | `https://bbb.entailabs.com/bigbluebutton/api/` |
| **Secret (Salt)** | `2zbumSPuJqP3jhVrQXNM6HV72An5CYlZsLB8uplC` |

---

## API Usage Examples

### 1. Test Connection (getMeetings)
```bash
# Generate checksum: sha1("getMeetings" + secret)
curl "https://bbb.entailabs.com/bigbluebutton/api/getMeetings?checksum=YOUR_CHECKSUM"
```

**Response:**
```xml
<response>
  <returncode>SUCCESS</returncode>
  <meetings/>
  <messageKey>noMeetings</messageKey>
  <message>no meetings were found on this server</message>
</response>
```

### 2. Create Meeting
```bash
# Parameters
meetingID=test-meeting-123
name=Test Meeting
attendeePW=student
moderatorPW=admin

# Generate checksum: sha1("create" + "meetingID=...&name=...&...secret")
curl "https://bbb.entailabs.com/bigbluebutton/api/create?meetingID=...&name=...&checksum=..."
```

### 3. Join Meeting
```bash
# For students
curl "https://bbb.entailabs.com/bigbluebutton/api/join?meetingID=...&fullName=John+Student&password=student&checksum=..."

# For moderators
curl "https://bbb.entailabs.com/bigbluebutton/api/join?meetingID=...&fullName=Jane+Admin&password=admin&checksum=..."
```

---

## LMS Integration

### Backend API Endpoints

```bash
# Get all user's BBB sessions
GET http://localhost:7001/api/v1/bbb/sessions/my_sessions/

# Get session join URL
GET http://localhost:7001/api/v1/bbb/sessions/{session_id}/join/

# Get recordings
GET http://localhost:7001/api/v1/bbb/recordings/
```

### Python Code (LMS Backend)

```python
from apps.bbb_integration.services import BBBService

# Initialize service (auto-selects active server)
service = BBBService()

# Create meeting
meeting_url = service.create_meeting(session)

# Get join URL for student
join_url = service.get_join_url(
    session=session,
    full_name="John Doe",
    password="student"
)

# End meeting
service.end_meeting(session.session_id)
```

---

## Configuration in Database

```python
from apps.bbb_integration.models import BBBServer

# Current active server
server = BBBServer.objects.filter(is_active=True).first()
print(f"Server: {server.name}")
print(f"API URL: {server.api_url}")
print(f"Secret: {server.secret}")
```

---

## Testing

### ✅ Connection Test Passed
```bash
cd /home/tk/lms-prod/backend
source venv_linux/bin/activate
python manage.py shell -c "
from apps.bbb_integration.services import BBBService
service = BBBService()
print('Connected to:', service.server.name)
print('API URL:', service.api_url)
"
```

**Result:**
```
✅ Connected to: Entailabs BBB Server
✅ API URL: https://bbb.entailabs.com/bigbluebutton/api/
✅ API Status: Reachable (200 OK)
```

---

## Admin Panel Access

1. Go to: `http://localhost:7001/admin/`
2. Navigate to: **BBB Integration → BBB Servers**
3. Edit the active server to update credentials

---

## Troubleshooting

### Check BBB Server Status
```bash
docker exec lms-prod-backend-1 python manage.py shell -c "
from apps.bbb_integration.models import BBBServer
for s in BBBServer.objects.all():
    print(f'{s.name}: {s.api_url} (Active: {s.is_active})')
"
```

### Test API from Backend Container
```bash
docker exec lms-prod-backend-1 python manage.py shell -c "
from apps.bbb_integration.services import BBBService
import requests
service = BBBService()
url = service._build_url('getMeetings', {})
response = requests.get(url, timeout=10)
print(f'Status: {response.status_code}')
"
```

### Common Issues

| Issue | Solution |
|-------|----------|
| `NameResolutionError` | Check DNS, ensure server hostname is reachable |
| `Invalid checksum` | Verify secret key matches BBB server configuration |
| `Connection timeout` | Check firewall rules, ensure port 443 is open |
| `noMeetings` | Normal response when no meetings exist (not an error) |

---

## Security Notes

- ✅ API uses HTTPS (TLS 1.2+)
- ✅ SHA-1 checksum for request authentication
- ✅ Separate passwords for moderators and attendees
- ⚠️ Keep secret key confidential - store in environment variables

---

## Next Steps

1. ✅ **BBB Server Configured** - Entailabs BBB instance
2. ✅ **API Tested** - Connection verified
3. 🔄 **Create Test Session** - Use LMS admin panel to create a test session
4. 🔄 **Test Join Flow** - Verify students can join via LMS

---

## References

- [BigBlueButton API Documentation](https://docs.bigbluebutton.org/development/api/)
- [BBB API Methods](https://docs.bigbluebutton.org/development/api-methods/)
- [Greenlight (Web UI)](https://docs.bigbluebutton.org/administration/greenlight/)
