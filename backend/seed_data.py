import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'lms_project.settings'
import django
django.setup()

from django.contrib.auth import get_user_model, authenticate
from apps.learner_portal.models import StudentProfile
from apps.communication.models import ChatRoom, ChatParticipant, Message as Msg
from apps.bbb_integration.models import BBBServer
from apps.facilitators.models import FacilitatorProfile, CourseAssignment
from apps.learnerships.models import LearnershipEnrollment

User = get_user_model()

print("=== Student Profiles ===")
student_emails = [
    'richard.masukume@hosiacademy.co.za',
    'tariro.moyo.zimbabwe@learner.hosiacademy.co.za',
    'wanjiru.omondi.kenya@learner.hosiacademy.co.za',
    'thabo.dlamini.southafrica@learner.hosiacademy.co.za',
    'chanda.mwanza.zambia@learner.hosiacademy.co.za',
    'mulenga.phiri.zambia@learner.hosiacademy.co.za',
]
for email in student_emails:
    u = User.objects.filter(email=email).first()
    if u:
        sp, c = StudentProfile.objects.get_or_create(user=u)
        sp.profile_complete = True
        sp.save()
        print("  %s: %s" % (email, 'created' if c else 'exists'))

print("\n=== Chat Rooms ===")
sam = User.objects.get(email='sam@hosiafrica.com')
takawira = User.objects.get(email='takawira.mazando@hosiacademy.co.za')
students = [User.objects.filter(email=e).first() for e in student_emails]
students = [s for s in students if s]

msgs = [
    (True, 'Welcome to AI Learnership! I am your assigned instructor. Please introduce yourself.', True),
    (False, 'Hi! Excited to be here. I have a software dev background and am eager to learn AI.', True),
    (True, 'Great background! We will cover Python ML and deep learning. Please start with Week 1.', True),
    (False, 'Thank you! Already started reading. Can we schedule a one on one session this week?', True),
    (True, 'Absolutely! BBB session Thursday 2PM. Watch for the session link in course channel.', True),
    (False, 'Perfect! Will prepare questions from this weeks material. See you Thursday!', False),
]

for instructor in [sam, takawira]:
    for student in students:
        ids = sorted([str(instructor.id), str(student.id)])
        room_id = 'direct_' + '_'.join(ids)
        room, c = ChatRoom.objects.get_or_create(
            id=room_id,
            defaults={'name': instructor.first_name + ' and ' + student.first_name, 'chat_type': 'one_on_one'}
        )
        ChatParticipant.objects.get_or_create(chat_room=room, user=instructor, defaults={'role': 'instructor'})
        ChatParticipant.objects.get_or_create(chat_room=room, user=student, defaults={'role': 'learner'})
        Msg.objects.filter(chat_room=room).delete()
        last = None
        for from_instr, text, seen in msgs:
            sender = instructor if from_instr else student
            receiver = student if from_instr else instructor
            last = Msg.objects.create(sender=sender, receiver=receiver, message=text, chat_room=room, seen=seen, message_type='text', type=True)
        if last:
            room.last_message = last
            room.save(update_fields=['last_message', 'updated_at'])
        print("  %s <-> %s" % (instructor.first_name, student.first_name))

print("\n=== BBB Server ===")
bbb, c = BBBServer.objects.get_or_create(
    name='Hosi Academy BBB',
    defaults={'server_url': 'https://bbb.hosiacademy.africa/bigbluebutton/', 'secret_key': 'hosi_demo_secret_2026', 'is_active': True, 'max_participants': 100}
)
print("  BBB Server: %s" % ('created' if c else 'exists'))

print("\n=== Summary ===")
print("  Users: %d" % User.objects.count())
print("  Facilitator Profiles: %d" % FacilitatorProfile.objects.count())
print("  Student Profiles: %d" % StudentProfile.objects.count())
print("  Course Assignments: %d" % CourseAssignment.objects.count())
print("  Learnership Enrollments: %d" % LearnershipEnrollment.objects.count())
print("  Chat Rooms: %d" % ChatRoom.objects.count())
print("  Messages: %d" % Msg.objects.count())

print("\n=== Auth Tests ===")
for email, pwd, label in [('sam@hosiafrica.com','2222','Sam'),('takawira.mazando@hosiacademy.co.za','Instructor@2026!','Takawira'),('tariro.moyo.zimbabwe@learner.hosiacademy.co.za','Student@2026!','Tariro')]:
    u = authenticate(email=email, password=pwd)
    print("  %s: %s" % (label, 'OK' if u else 'FAIL'))
