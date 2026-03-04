# Chat System Implementation - Takawira Mazando & Students

## Overview
This document describes the WebSocket/Socket.io chat implementation enabling communication between **Instructor Takawira Mazando** and his **5 African students** across multiple chat room types.

---

## 🎯 Implementation Summary

### Chat Room Types (Per Student)
Each student is automatically enrolled in **3 types of chat rooms**:

1. **Community Chat** (1 room) - All students and instructors
2. **Course-Specific Chats** (4 rooms) - One per learnership
3. **Direct 1-on-1 Chat** (1 room) - Private chat with Takawira Mazando

**Total per student**: 6 chat rooms  
**Total for all 5 students**: 30 chat room participations

---

## 👥 Chat Participants

### Instructor: Takawira Mazando
- **Email**: `takawira.mazando@hosiacademy.co.za`
- **Chat Rooms**: 5 direct chats (one with each student)
- **Role**: Instructor in all course chats

### Students (5)

| Name | Country | Chat Rooms | Direct Chat with Takawira |
|------|---------|------------|---------------------------|
| Tariro Moyo | Zimbabwe 🇿🇼 | 6 | ✅ |
| Wanjiru Omondi | Kenya 🇰🇪 | 6 | ✅ |
| Thabo Dlamini | South Africa 🇿🇦 | 6 | ✅ |
| Chanda Mwanza | Zambia 🇿🇲 | 6 | ✅ |
| Mulenga Phiri | Zambia 🇿🇲 | 6 | ✅ |

---

## 🏗️ Architecture

### Automatic Enrollment Flow

```
Student Enrollment → Signal Trigger → ChatEnforcerService → Chat Rooms Created
     (created)          (post_save)    (auto-enrollment)    (Community, Course, Direct)
```

### Implementation Components

#### 1. Signal Handler (`apps/learnerships/signals.py`)
```python
@receiver(post_save, sender=LearnershipEnrollment)
def setup_chat_rooms_for_enrollment(sender, instance, created, **kwargs):
    """Automatically create chat rooms when a learner enrolls."""
    if created:
        from apps.communication.services import ChatEnforcerService
        ChatEnforcerService.enforce_enrollment_chats(instance)
```

#### 2. ChatEnforcerService (`apps/communication/services.py`)
Handles automatic enrollment in:
- **Community Chat** (`_ensure_community_room`)
- **Course Chat** (`_ensure_course_room`)
- **Direct Instructor Chat** (`_ensure_instructor_direct_chat`)

#### 3. Instructor Lookup for Learnerships
The service finds the instructor by:
1. Checking payment order metadata (`metadata.instructor_id`)
2. Querying orders with instructor references
3. Supporting multiple course types (LearnershipProgramme, AiCertsCourse)

---

## 📋 Chat Room Structure

### Community Chat
- **ID**: `community_global`
- **Name**: "Hosi Academy Community"
- **Type**: `community`
- **Participants**: All students and instructors
- **Purpose**: General announcements, community discussions

### Course Chats (4 per student)
- **ID Pattern**: `course_learnerships_learnershipprogramme_{id}`
- **Name**: "CHART: {Learnership Title}"
- **Type**: `course`
- **Participants**: Instructor + enrolled students
- **Purpose**: Course-specific discussions, Q&A

### Direct Chat (1 per student)
- **ID Pattern**: `direct_{user_id}_{instructor_id}` (sorted)
- **Name**: "{Student Name} & {Instructor Name}"
- **Type**: `one_on_one`
- **Participants**: Student + Instructor only
- **Purpose**: Private conversations, personalized support
- **Welcome Message**: Auto-sent from instructor on creation

---

## 💬 Welcome Messages

When a direct chat is created, an automated welcome message is sent:

```
"Hello {Student}, welcome to the {Learnership Title}! 
I am your instructor for this course. Feel free to reach 
out here if you have any questions."
```

**Example**:
```
From: Takawira Mazando
To: Tariro Moyo
"Hello Tariro, welcome to the AI Developer / Machine Learning 
Engineer Learnership! I am your instructor for this course. 
Feel free to reach out here if you have any questions."
```

---

## 🗄️ Database Models

### ChatRoom
```python
- id: CharField (primary key)
- name: CharField
- chat_type: CharField (one_on_one, group, course, community)
- course_app, course_model, course_id: Course reference
- participants: M2M through ChatParticipant
- last_message: ForeignKey to Message
```

### ChatParticipant
```python
- chat_room: ForeignKey to ChatRoom
- user: ForeignKey to User
- role: CharField (learner, instructor, admin, moderator)
- joined_at: DateTimeField
- last_read_at: DateTimeField
```

### Message
```python
- sender: ForeignKey to User
- receiver: ForeignKey to User
- chat_room: ForeignKey to ChatRoom
- message: TextField
- message_type: CharField (text, image, file, etc.)
- socket_message_id: CharField (for real-time sync)
- created_at: DateTimeField
```

---

## 🔌 WebSocket/Socket.io Integration

### Events Supported
- `message:send` - Send a message
- `message:receive` - Receive a message
- `chat:join` - Join a chat room
- `chat:leave` - Leave a chat room
- `typing:start` - User started typing
- `typing:stop` - User stopped typing
- `presence:online` - User came online
- `presence:offline` - User went offline

### Message Flow
```
Frontend → Socket.io Server → Message Model → Broadcast → Recipients
              (Real-time)      (Database)      (WebSocket)   (Frontend)
```

---

## 🛠️ Management Commands

### Setup Chat Rooms for Existing Enrollments
```bash
# Setup for specific instructor's students
python manage.py setup_learnership_chats --instructor-email takawira.mazando@hosiacademy.co.za

# Setup all enrollments
python manage.py setup_learnership_chats

# Dry run (preview only)
python manage.py setup_learnership_chats --dry-run
```

---

## ✅ Verification

### Check Chat Rooms
```bash
docker exec lms-prod-backend-1 python manage.py shell -c "
from apps.communication.models import ChatRoom, ChatParticipant
from apps.users.models import User

takawira = User.objects.get(email='takawira.mazando@hosiacademy.co.za')
rooms = ChatParticipant.objects.filter(user=takawira)
print(f'Takawira is in {rooms.count()} chat rooms')

for r in rooms:
    print(f'  - {r.chat_room.name} ({r.chat_room.chat_type})')
"
```

### Check Messages
```bash
docker exec lms-prod-backend-1 python manage.py shell -c "
from apps.communication.models import Message
from apps.users.models import User

takawira = User.objects.get(email='takawira.mazando@hosiacademy.co.za')
messages = Message.objects.filter(sender=takawira, message_type='text')
print(f'Takawira sent {messages.count()} messages')
"
```

---

## 🎨 Frontend Integration

### Instructor Portal
- **Dashboard**: Shows all course chats + direct student chats
- **Chat Tab**: Access to all conversations
- **Notifications**: Real-time message alerts

### Student Portal
- **Dashboard**: Shows enrolled course chats + instructor direct chat
- **Chat Tab**: Access to all conversations
- **Notifications**: Real-time message alerts

### Chat Component Features
- Real-time messaging (Socket.io)
- Typing indicators
- Read receipts
- File attachments
- Message history
- Online presence

---

## 📊 Statistics

| Metric | Count |
|--------|-------|
| **Instructors** | 1 (Takawira Mazando) |
| **Students** | 5 |
| **Community Chats** | 1 |
| **Course Chats** | 4 (per student) |
| **Direct Chats** | 5 (one per student) |
| **Total Chat Rooms** | 10 unique rooms |
| **Total Participations** | 30 (6 per student × 5) |
| **Welcome Messages** | 5 (one per direct chat) |

---

## 🔐 Security & Privacy

- **Direct Chats**: Only visible to participants
- **Course Chats**: Only visible to enrolled students + instructor
- **Community Chat**: Visible to all registered users
- **Message Encryption**: In transit (WebSocket Secure - WSS)
- **Access Control**: Role-based (learner, instructor, admin)

---

## 🚀 Future Enhancements

1. **Group Chats**: Study groups, project teams
2. **Video/Voice Calls**: WebRTC integration
3. **Message Reactions**: Emoji reactions
4. **Threaded Replies**: Nested conversations
5. **Search**: Full-text message search
6. **Moderation**: Chat moderation tools
7. **Analytics**: Chat engagement metrics

---

## 📁 Files Modified/Created

### Backend
- `apps/learnerships/signals.py` - Added chat room auto-enrollment signal
- `apps/learnerships/models.py` - Added `get_enrolled_item()` method
- `apps/communication/services.py` - Enhanced instructor lookup for learnerships
- `apps/communication/management/commands/setup_learnership_chats.py` - Setup command

### Frontend
- Chat components already exist in portals (no changes needed)

---

## 🧪 Testing

### Test Chat Functionality
1. **Login as Takawira**: `takawira.mazando@hosiacademy.co.za` / `Instructor@2026!`
2. **Navigate to Chat**: Click Chat tab in Instructor Portal
3. **Select Student**: Choose any direct chat
4. **Send Message**: Type and send a message
5. **Verify**: Check message appears in real-time

### Test Student Side
1. **Login as Student**: e.g., `tariro.moyo.zimbabwe@learner.hosiacademy.co.za` / `Student@2026!`
2. **Navigate to Chat**: Click Chat tab in Student Portal
3. **Check Messages**: See welcome message from Takawira
4. **Reply**: Send a reply message
5. **Verify**: Message delivered to Takawira

---

**Created**: March 3, 2026  
**Status**: ✅ Complete & Executable  
**WebSocket Server**: Port 8001 (Socket.io)
