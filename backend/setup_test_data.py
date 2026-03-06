"""
Comprehensive test data setup for Hosi Academy LMS.
Sets up: Sam (instructor), Takawira (instructor), Richard (student),
5 learner students, plus chat rooms and sample messages.
"""
import os, sys, django
os.environ['DJANGO_SETTINGS_MODULE'] = 'lms_project.settings'
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from apps.facilitators.models import FacilitatorProfile, CourseAssignment
from apps.learner_portal.models import StudentProfile
from apps.learnerships.models import LearnershipProgramme, LearnershipEnrollment
from apps.communication.models import ChatRoom, ChatParticipant, Message
from apps.bbb_integration.models import BBBServer

User = get_user_model()

print("=" * 60)
print("STEP 1: Delete dummy users (Amara, Chidi, Fatima, Kofi, Zanele)")
print("=" * 60)
dummy_emails = [
    'amara.diallo@hosiacademy.africa',
    'chidi.okonkwo@hosiacademy.africa',
    'fatima.nkosi@hosiacademy.africa',
    'kofi.asante@hosiacademy.africa',
    'zanele.dlamini@hosiacademy.africa',
    'richard.masukume@gmail.com',  # duplicate Richard - keep the hosiacademy.co.za one
]
deleted = User.objects.filter(email__in=dummy_emails).delete()
print(f"  Deleted: {deleted}")

print("\n" + "=" * 60)
print("STEP 2: Create/fix Sam (Instructor: sam@hosiafrica.com)")
print("=" * 60)
sam, created = User.objects.get_or_create(
    email='sam@hosiafrica.com',
    defaults={
        'first_name': 'Sam',
        'last_name': 'Moks',
        'is_staff': False,
        'is_superuser': False,
    }
)
sam.set_password('2222')
sam.first_name = 'Sam'
sam.last_name = 'Moks'
sam.save()
print(f"  Sam: {'created' if created else 'updated'} (id={sam.id})")

print("\n" + "=" * 60)
print("STEP 3: Create admin@hosiafrica.com (System Admin)")
print("=" * 60)
sysadmin, created = User.objects.get_or_create(
    email='admin@hosiafrica.com',
    defaults={
        'first_name': 'System',
        'last_name': 'Admin',
        'is_staff': True,
        'is_superuser': True,
    }
)
sysadmin.set_password('admin1234')
sysadmin.is_staff = True
sysadmin.is_superuser = True
sysadmin.save()
print(f"  System Admin: {'created' if created else 'updated'} (id={sysadmin.id})")

print("\n" + "=" * 60)
print("STEP 4: Fix passwords for existing test users")
print("=" * 60)

password_map = {
    'takawira.mazando@hosiacademy.co.za': 'Instructor@2026!',
    'richard.masukume@hosiacademy.co.za': 'Richard@2026!',
    'tariro.moyo.zimbabwe@learner.hosiacademy.co.za': 'Student@2026!',
    'wanjiru.omondi.kenya@learner.hosiacademy.co.za': 'Student@2026!',
    'thabo.dlamini.southafrica@learner.hosiacademy.co.za': 'Student@2026!',
    'chanda.mwanza.zambia@learner.hosiacademy.co.za': 'Student@2026!',
    'mulenga.phiri.zambia@learner.hosiacademy.co.za': 'Student@2026!',
}
for email, password in password_map.items():
    user = User.objects.filter(email=email).first()
    if user:
        user.set_password(password)
        user.save()
        print(f"  Password set for: {email}")
    else:
        print(f"  NOT FOUND: {email}")

print("\n" + "=" * 60)
print("STEP 5: Create FacilitatorProfiles for Sam and Takawira")
print("=" * 60)

takawira = User.objects.get(email='takawira.mazando@hosiacademy.co.za')

for user, dept, spec in [
    (sam, 'AI & Data Science', 'Machine Learning, Deep Learning, Python'),
    (takawira, 'AI & Engineering', 'MLOps, Cloud AI, DevOps for AI'),
]:
    fp, created = FacilitatorProfile.objects.get_or_create(
        user=user,
        defaults={
            'facilitator_type': 'trainer',
            'department': dept,
            'specialization': spec,
            'is_available': True,
            'is_active': True,
        }
    )
    if not created:
        fp.department = dept
        fp.specialization = spec
        fp.is_available = True
        fp.is_active = True
        fp.save()
    print(f"  FacilitatorProfile: {user.email} ({'created' if created else 'updated'})")

print("\n" + "=" * 60)
print("STEP 6: Create StudentProfiles for Richard and 5 learner students")
print("=" * 60)

student_emails = [
    'richard.masukume@hosiacademy.co.za',
    'tariro.moyo.zimbabwe@learner.hosiacademy.co.za',
    'wanjiru.omondi.kenya@learner.hosiacademy.co.za',
    'thabo.dlamini.southafrica@learner.hosiacademy.co.za',
    'chanda.mwanza.zambia@learner.hosiacademy.co.za',
    'mulenga.phiri.zambia@learner.hosiacademy.co.za',
]
student_users = []
for email in student_emails:
    user = User.objects.filter(email=email).first()
    if user:
        student_users.append(user)
        sp, created = StudentProfile.objects.get_or_create(
            user=user,
            defaults={'profile_complete': True}
        )
        print(f"  StudentProfile: {email} ({'created' if created else 'exists'})")

print("\n" + "=" * 60)
print("STEP 7: Assign Sam and Takawira as facilitators for 4 learnerships")
print("=" * 60)

target_learnerships = LearnershipProgramme.objects.filter(
    id__in=[1, 2, 3, 4]
).order_by('id')
if target_learnerships.count() < 4:
    target_learnerships = LearnershipProgramme.objects.all()[:4]

print(f"  Target learnerships: {[l.title[:40] for l in target_learnerships]}")

for facilitator_user in [sam, takawira]:
    fp = FacilitatorProfile.objects.get(user=facilitator_user)
    for learnership in target_learnerships:
        assignment, created = CourseAssignment.objects.get_or_create(
            facilitator=fp,
            content_object_id=learnership.id,
            defaults={
                'role': 'trainer',
                'status': 'ongoing',
                'notes': f'Assigned to facilitate {learnership.title[:30]}',
            }
        )
        if created:
            print(f"  Assigned {facilitator_user.email} -> {learnership.title[:40]}")

print("\n" + "=" * 60)
print("STEP 8: Remove Takawira from student enrollments (he is instructor)")
print("=" * 60)
deleted = LearnershipEnrollment.objects.filter(user=takawira).delete()
print(f"  Deleted Takawira student enrollments: {deleted}")

# Ensure 5 students are enrolled in first 4 learnerships
learner_students = User.objects.filter(
    email__endswith='@learner.hosiacademy.co.za'
)
print(f"\n  Learner students: {[u.email for u in learner_students]}")
for student in learner_students:
    for learnership in target_learnerships:
        enr, created = LearnershipEnrollment.objects.get_or_create(
            user=student,
            programme=learnership,
            defaults={'active': True}
        )
        if created:
            print(f"  Enrolled {student.first_name} -> {learnership.title[:40]}")

print("\n" + "=" * 60)
print("STEP 9: Create Chat Rooms (Sam/Takawira <-> each student)")
print("=" * 60)

instructors = [sam, takawira]
all_students = list(learner_students) + [User.objects.filter(email='richard.masukume@hosiacademy.co.za').first()]
all_students = [s for s in all_students if s is not None]

for instructor in instructors:
    for student in all_students:
        user_ids = sorted([str(instructor.id), str(student.id)])
        room_id = f'direct_{"_".join(user_ids)}'
        room, created = ChatRoom.objects.get_or_create(
            id=room_id,
            defaults={
                'name': f'{instructor.first_name} ↔ {student.first_name}',
                'chat_type': 'one_on_one',
            }
        )
        ChatParticipant.objects.get_or_create(
            chat_room=room, user=instructor, defaults={'role': 'instructor'}
        )
        ChatParticipant.objects.get_or_create(
            chat_room=room, user=student, defaults={'role': 'learner'}
        )
        if created:
            print(f"  ChatRoom: {instructor.first_name} <-> {student.first_name}")

print("\n" + "=" * 60)
print("STEP 10: Seed sample messages in chat rooms")
print("=" * 60)

from apps.communication.models import Message as CommMessage

sample_conversations = [
    # (instructor_msg, student_msg)
    ("Welcome to the AI Developer Learnership! Feel free to ask any questions.", 
     "Thank you! I'm excited to start learning. What should I focus on first?"),
    ("Start with Python fundamentals and NumPy. I'll upload resources in the course channel.",
     "Got it! I've been practicing Python. Can we schedule a session this week?"),
    ("Let's do Thursday at 2PM. I'll send the BBB link beforehand.",
     "Perfect, I'll be there. Should I prepare anything specific?"),
]

for instructor in instructors:
    for student in all_students[:3]:  # Only first 3 students for brevity
        user_ids = sorted([str(instructor.id), str(student.id)])
        room_id = f'direct_{"_".join(user_ids)}'
        room = ChatRoom.objects.filter(id=room_id).first()
        if not room:
            continue
        
        # Clear existing messages for clean state
        CommMessage.objects.filter(chat_room=room).delete()
        
        for i, (instr_msg, student_msg) in enumerate(sample_conversations):
            # Instructor message
            msg1 = CommMessage.objects.create(
                sender=instructor,
                receiver=student,
                message=instr_msg,
                chat_room=room,
                seen=True,
                message_type='text',
            )
            # Student reply
            msg2 = CommMessage.objects.create(
                sender=student,
                receiver=instructor,
                message=student_msg,
                chat_room=room,
                seen=(i < 2),  # Last message unread
                message_type='text',
            )
        
        # Update last_message on room
        last_msg = CommMessage.objects.filter(chat_room=room).order_by('-created_at').first()
        if last_msg:
            room.last_message = last_msg
            room.save(update_fields=['last_message', 'updated_at'])
        print(f"  Messages seeded: {instructor.first_name} <-> {student.first_name}")

print("\n" + "=" * 60)
print("STEP 11: Set up BBB Server configuration")
print("=" * 60)

bbb, created = BBBServer.objects.get_or_create(
    name='Hosi Academy BBB',
    defaults={
        'server_url': 'https://bbb.hosiacademy.africa/bigbluebutton/',
        'secret_key': 'demo_secret_change_in_production',
        'is_active': True,
        'max_participants': 50,
    }
)
print(f"  BBB Server: {'created' if created else 'exists'} - {bbb.server_url}")

print("\n" + "=" * 60)
print("FINAL VERIFICATION")
print("=" * 60)

print(f"  Users: {User.objects.count()}")
print(f"  FacilitatorProfiles: {FacilitatorProfile.objects.count()}")
print(f"  StudentProfiles: {StudentProfile.objects.count()}")
print(f"  LearnershipEnrollments: {LearnershipEnrollment.objects.count()}")
print(f"  ChatRooms: {ChatRoom.objects.count()}")
print(f"  Messages: {CommMessage.objects.count()}")

print("\n  All test users and their passwords:")
test_creds = [
    ('sam@hosiafrica.com', '2222', 'Instructor'),
    ('takawira.mazando@hosiacademy.co.za', 'Instructor@2026!', 'Instructor'),
    ('richard.masukume@hosiacademy.co.za', 'Richard@2026!', 'Student (AICerts)'),
    ('tariro.moyo.zimbabwe@learner.hosiacademy.co.za', 'Student@2026!', 'Student'),
    ('wanjiru.omondi.kenya@learner.hosiacademy.co.za', 'Student@2026!', 'Student'),
    ('thabo.dlamini.southafrica@learner.hosiacademy.co.za', 'Student@2026!', 'Student'),
    ('chanda.mwanza.zambia@learner.hosiacademy.co.za', 'Student@2026!', 'Student'),
    ('mulenga.phiri.zambia@learner.hosiacademy.co.za', 'Student@2026!', 'Student'),
]
for email, pwd, role in test_creds:
    from django.contrib.auth import authenticate
    user = User.objects.filter(email=email).first()
    if user:
        auth = authenticate(email=email, password=pwd)
        status = "✓ OK" if auth else "✗ AUTH FAIL"
        print(f"  [{status}] {role}: {email} / {pwd}")
    else:
        print(f"  [✗ MISSING] {role}: {email}")

print("\nDone!")
