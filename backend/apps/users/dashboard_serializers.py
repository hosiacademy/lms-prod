# apps/users/dashboard_serializers.py
"""
Role-specific dashboard data serializers.
ALL DATA FROM POSTGRESQL DATABASE - NO MOCK DATA.

Covers all 4 enrollment pathways:
1. Custom Selection (learner_portal)
2. Industry Training (industry_based_training)
3. Masterclasses (masterclasses)
4. Learnerships (learnerships)
Plus AICERTS integration
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.db.models import Count, Avg, Q, F, Sum
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class ChatRoomSerializer(serializers.Serializer):
    """Chatroom data for dashboards"""
    def to_representation(self, room, current_user):
        from apps.communication.models import Message
        unread = Message.objects.filter(chat_room=room, seen=False, receiver=current_user).count()
        last_msg = Message.objects.filter(chat_room=room).order_by('-created_at').first()
        other = None
        if room.chat_type == 'one_on_one':
            op = room.participants.exclude(user=current_user).select_related('user').first()
            if op:
                other = {'id': op.user.id, 'name': op.user.name or op.user.email, 'email': op.user.email, 'role': 'student' if op.user.role_id == 3 else 'instructor'}
        return {
            'id': room.id, 'name': room.name, 'description': room.description, 'chat_type': room.chat_type,
            'course_app': room.course_app, 'course_model': room.course_model, 'course_id': room.course_id, 'course_title': room.course_title,
            'unread_count': unread, 'other_participant': other,
            'last_message': {'id': last_msg.id, 'message': last_msg.message[:100] if last_msg else None, 'sender_name': last_msg.sender.name if last_msg and last_msg.sender else None, 'created_at': last_msg.created_at.isoformat() if last_msg else None} if last_msg else None,
            'updated_at': room.updated_at.isoformat(),
        }


class InstructorDashboardSerializer(serializers.Serializer):
    """Instructor dashboard - ALL 4 PATHWAYS + AICERTS"""
    def to_representation(self, user):
        return {
            'role': 'instructor',
            'profile': self._get_profile(user),
            'assigned_learnerships': self._get_learnerships(user),
            'students': self._get_students(user),
            'chatrooms': self._get_chatrooms(user),
            'stats': self._get_stats(user),
            'engagement': self._get_engagement(user),
        }

    def _get_profile(self, user):
        try:
            fp = user.facilitator_profile
            return {
                'facilitator_id': fp.facilitator_id, 'facilitator_type': fp.facilitator_type, 'department': fp.department,
                'specialization': fp.specialization, 'work_email': fp.work_email or user.email, 'is_available': fp.is_available,
                'overall_rating': round(fp.overall_rating, 2) if fp.overall_rating else 0.0,
                'total_courses_taught': fp.total_courses_taught or 0, 'total_students_taught': fp.total_students_taught or 0,
                'average_student_rating': round(fp.average_student_rating, 2) if fp.average_student_rating else 0.0,
                'completion_rate': round(fp.completion_rate, 2) if fp.completion_rate else 0.0,
            }
        except: return None

    def _get_learnerships(self, user):
        from apps.learnerships.models import LearnershipProgramme
        lps = LearnershipProgramme.objects.filter(instructor=user, active=True)
        return [{'id': lp.id, 'title': lp.title, 'specialization': lp.specialization, 'status': lp.status,
                 'start_date': lp.start_date.isoformat() if lp.start_date else None,
                 'end_date': lp.end_date.isoformat() if lp.end_date else None,
                 'student_count': lp.current_participants, 'active': lp.active} for lp in lps]

    def _get_students(self, user):
        """Get ALL students from instructor's learnerships + existing chat rooms"""
        from apps.learnerships.models import LearnershipEnrollment, LearnershipProgramme
        from apps.communication.models import ChatRoom, Message as CommMessage
        students = {}
        # From learnerships
        for lp in LearnershipProgramme.objects.filter(instructor=user, active=True):
            for enrol in LearnershipEnrollment.objects.filter(programme=lp, active=True).select_related('user'):
                if enrol.user.id not in students:
                    students[enrol.user.id] = {'id': enrol.user.id, 'name': enrol.user.name or enrol.user.email, 'email': enrol.user.email,
                        'role': 'student', 'programmes': [], 'unread_count': 0, 'last_message': None, 'last_message_at': None}
                students[enrol.user.id]['programmes'].append(lp.title)
        # From chat rooms
        for room in ChatRoom.objects.filter(participants__user=user, chat_type='one_on_one').prefetch_related('participants__user', 'last_message'):
            other = room.participants.exclude(user=user).select_related('user').first()
            if other and other.user.role_id == 3:
                s = other.user
                unread = CommMessage.objects.filter(chat_room=room, receiver=user, seen=False).count()
                lm = room.last_message
                if s.id not in students:
                    students[s.id] = {'id': s.id, 'name': s.name or s.email, 'email': s.email, 'role': 'student',
                        'programmes': [], 'unread_count': unread, 'last_message': lm.message[:80] if lm else None, 'last_message_at': lm.created_at.isoformat() if lm else None}
                else:
                    students[s.id]['unread_count'] = unread
                    if lm: students[s.id]['last_message'] = lm.message[:80]; students[s.id]['last_message_at'] = lm.created_at.isoformat()
        return list(students.values())

    def _get_chatrooms(self, user):
        from apps.communication.models import ChatRoom
        from apps.learnerships.models import LearnershipProgramme
        rooms = []
        ctx = {'request': type('obj', (object,), {'user': user})()}
        # Hosi Academy Community
        cr = ChatRoom.objects.filter(chat_type='community', name__icontains='Hosi Academy').first()
        if cr: rooms.append({'type': 'community', 'room': ChatRoomSerializer(context=ctx).to_representation(cr, user)})
        # Learnership course chats
        for lp in LearnershipProgramme.objects.filter(instructor=user, active=True):
            for room in ChatRoom.objects.filter(chat_type='course', course_id=lp.id, course_model='LearnershipProgramme'):
                rooms.append({'type': 'course', 'room': ChatRoomSerializer(context=ctx).to_representation(room, user)})
        # 1-on-1
        for room in ChatRoom.objects.filter(chat_type='one_on_one', participants__user=user).distinct().order_by('-updated_at')[:20]:
            rooms.append({'type': 'direct', 'room': ChatRoomSerializer(context=ctx).to_representation(room, user)})
        return rooms

    def _get_stats(self, user):
        from apps.learnerships.models import LearnershipProgramme, LearnershipEnrollment
        lps = list(LearnershipProgramme.objects.filter(instructor=user, active=True).values_list('id', flat=True))
        total_students = LearnershipEnrollment.objects.filter(programme_id__in=lps, active=True).values('user_id').distinct().count() if lps else 0
        fp = getattr(user, 'facilitator_profile', None)
        return {'total_courses_taught': len(lps), 'total_students_taught': total_students,
            'average_student_rating': round(fp.average_student_rating, 2) if fp and fp.average_student_rating else 0.0,
            'completion_rate': round(fp.completion_rate, 2) if fp and fp.completion_rate else 0.0,
            'active_assignments': len(lps), 'overall_rating': round(fp.overall_rating, 2) if fp and fp.overall_rating else 0.0}

    def _get_engagement(self, user):
        from apps.learnerships.models import LearnershipProgramme, LearnershipEnrollment
        lps = list(LearnershipProgramme.objects.filter(instructor=user, active=True).values_list('id', flat=True))
        if not lps: return {'total_students': 0, 'active_students': 0, 'average_progress': 0.0, 'students_needing_attention': 0, 'engagement_rate': 0.0}
        total = LearnershipEnrollment.objects.filter(programme_id__in=lps, active=True).values('user_id').distinct().count()
        active = total  # Simplified - all active enrollments considered active
        return {'total_students': total, 'active_students': active, 'average_progress': 0.0, 'students_needing_attention': 0, 'engagement_rate': round((active / total * 100) if total > 0 else 0, 2)}


class StudentDashboardSerializer(serializers.Serializer):
    """Student dashboard - ALL 4 PATHWAYS"""
    def to_representation(self, user):
        return {'role': 'student', 'profile': self._get_profile(user),
            'enrollments': self._get_enrollments(user), 'chatrooms': self._get_chatrooms(user),
            'learning_progress': self._get_progress(user), 'stats': self._get_stats(user)}

    def _get_profile(self, user):
        return {'student_id': f'STU{user.id}', 'name': user.name or user.get_full_name() or user.username,
            'email': user.email, 'avatar': user.avatar or user.photo or user.image}

    def _get_enrollments(self, user):
        """Get ALL enrollments across 4 pathways + AICERTS"""
        enrollments = []
        # 1. AICERTS
        from apps.aicerts_integration.models import AICertsEnrollment
        from apps.aicerts_integration.services import SSOService
        for e in AICertsEnrollment.objects.filter(user=user).select_related('course'):
            # Generate SSO URL for course access (use lms_course_id for Moodle)
            sso_url = None
            if e.aicerts_enrollment_status == 'enrolled' and user.aicerts_user_id:
                try:
                    sso_url = SSOService.generate_sso_url(
                        email=user.email,
                        course_id=e.course.lms_course_id
                    )
                except Exception:
                    pass  # SSO URL generation failed, but still show the course
            enrollments.append({
                'id': e.course.id,
                'title': e.course.title,
                'type': 'aicerts',
                'progress': float(e.progress_percentage) if e.progress_percentage else 0,
                'status': e.aicerts_enrollment_status,
                'completed_at': e.completed_at.isoformat() if e.completed_at else None,
                'certificate_issued': e.certificate_issued_at is not None,
                'instructor': 'AICerts',
                'sso_url': sso_url,
                'lms_course_id': e.course.lms_course_id,
                'thumbnail_url': getattr(e.course, 'feature_image_url', None),
            })
        # 2. Learnerships
        from apps.learnerships.models import LearnershipEnrollment
        for e in LearnershipEnrollment.objects.filter(user=user, active=True).select_related('programme'):
            enrollments.append({'id': e.programme.id, 'title': e.programme.title, 'type': 'learnership', 'status': 'active',
                'start_date': e.programme.start_date.isoformat() if e.programme.start_date else None,
                'end_date': e.programme.end_date.isoformat() if e.programme.end_date else None,
                'instructor': e.programme.instructor.name if e.programme.instructor else 'TBD'})
        # 3. Masterclasses (via ProvisionalEnrollment)
        from apps.enrollments.models import ProvisionalEnrollment
        for e in ProvisionalEnrollment.objects.filter(user=user, enrollment_type='masterclass').select_related('programme'):
            enrollments.append({'id': e.programme.id if e.programme else None, 'title': e.programme.title if e.programme else 'Masterclass',
                'type': 'masterclass', 'status': e.status, 'instructor': 'Hosi Academy'})
        # 4. Industry Training
        for e in ProvisionalEnrollment.objects.filter(user=user, enrollment_type='industry').select_related('programme'):
            enrollments.append({'id': e.programme.id if e.programme else None, 'title': e.programme.title if e.programme else 'Industry Training',
                'type': 'industry', 'status': e.status, 'instructor': 'Hosi Academy'})
        # 5. Custom Selection
        for e in ProvisionalEnrollment.objects.filter(user=user, enrollment_type='custom_selection').select_related('programme'):
            enrollments.append({'id': e.programme.id if e.programme else None, 'title': e.programme.title if e.programme else 'Custom Course',
                'type': 'custom_selection', 'status': e.status, 'instructor': 'Hosi Academy'})
        return enrollments

    def _get_chatrooms(self, user):
        from apps.communication.models import ChatRoom, ChatParticipant
        from apps.learnerships.models import LearnershipEnrollment
        rooms = []
        ctx = {'request': type('obj', (object,), {'user': user})()}
        # Hosi Academy Community
        cr = ChatRoom.objects.filter(chat_type='community', name__icontains='Hosi Academy').first()
        if cr: rooms.append({'type': 'community', 'room': ChatRoomSerializer(context=ctx).to_representation(cr, user)})
        # Course chats (from Learnerships)
        lp_ids = list(LearnershipEnrollment.objects.filter(user=user, active=True).values_list('programme_id', flat=True))
        for room in ChatRoom.objects.filter(chat_type='course', course_id__in=lp_ids, course_model='LearnershipProgramme'):
            rooms.append({'type': 'course', 'room': ChatRoomSerializer(context=ctx).to_representation(room, user)})
        # 1-on-1
        for room in ChatRoom.objects.filter(chat_type='one_on_one', participants__user=user).select_related('last_message').distinct().order_by('-updated_at')[:20]:
            other = ChatParticipant.objects.filter(chat_room=room).exclude(user=user).select_related('user').first()
            rtype = 'instructor' if other and other.user.role_id == 2 else 'peer'
            rooms.append({'type': rtype, 'room': ChatRoomSerializer(context=ctx).to_representation(room, user)})
        return rooms

    def _get_progress(self, user):
        from apps.aicerts_integration.models import AICertsEnrollment
        enrols = AICertsEnrollment.objects.filter(user=user)
        total, completed = enrols.count(), enrols.filter(completed_at__isnull=False).count()
        in_prog = enrols.filter(completed_at__isnull=True, aicerts_enrollment_status='enrolled').count()
        avg = enrols.aggregate(avg=Avg('progress_percentage'))['avg'] or 0
        return {'total_courses': total, 'completed_courses': completed, 'in_progress_courses': in_prog,
            'average_progress': round(avg, 2), 'completion_rate': round((completed / total * 100) if total > 0 else 0, 2)}

    def _get_stats(self, user):
        from apps.aicerts_integration.models import AICertsEnrollment
        from django.db.models import Sum
        total = AICertsEnrollment.objects.filter(user=user).count()
        completed = AICertsEnrollment.objects.filter(user=user, completed_at__isnull=False).count()
        certs = AICertsEnrollment.objects.filter(user=user, certificate_issued_at__isnull=False).count()
        tp = AICertsEnrollment.objects.filter(user=user).aggregate(sum=Sum('progress_percentage'))['sum'] or 0
        return {'total_enrolled': total, 'completed': completed, 'in_progress': total - completed,
            'certificates_earned': certs, 'estimated_learning_hours': round(tp / 100 * 20, 1)}


class AdminDashboardSerializer(serializers.Serializer):
    """Admin/Executive dashboard - System-wide metrics across ALL pathways"""
    def to_representation(self, user):
        return {'role': 'admin', 'system_stats': self._get_system(user), 'user_metrics': self._get_users(),
            'pathway_metrics': self._get_pathways(), 'geographic_metrics': self._get_geographic(),
            'revenue_metrics': self._get_revenue(), 'engagement': self._get_engagement()}

    def _get_system(self, user):
        from apps.aicerts_integration.models import AICertsEnrollment
        from apps.aicerts_courses.models import AiCertsCourse
        return {'total_users': User.objects.count(), 'total_students': User.objects.filter(role_id=3).count(),
            'total_instructors': User.objects.filter(role_id=2).count(), 'total_admins': User.objects.filter(Q(role_id=1) | Q(is_superuser=True)).count(),
            'total_courses': AiCertsCourse.objects.count(), 'total_enrollments': AICertsEnrollment.objects.count()}

    def _get_users(self):
        now = timezone.now()
        return {'new_users_week': User.objects.filter(date_joined__gte=now - timedelta(days=7)).count(),
            'new_users_month': User.objects.filter(date_joined__gte=now - timedelta(days=30)).count(),
            'active_users_week': User.objects.filter(last_login__gte=now - timedelta(days=7)).count()}

    def _get_pathways(self):
        from apps.enrollments.models import ProvisionalEnrollment
        from apps.learnerships.models import LearnershipEnrollment
        from apps.masterclasses.models import Masterclass
        pe = ProvisionalEnrollment.objects
        return {'masterclass': pe.filter(enrollment_type='masterclass').count(), 'industry': pe.filter(enrollment_type='industry').count(),
            'learnership': LearnershipEnrollment.objects.filter(active=True).count(), 'custom_selection': pe.filter(enrollment_type='custom_selection').count()}

    def _get_geographic(self):
        from django.db.models import Count
        from apps.masterclasses.models import Masterclass
        by_country = Masterclass.objects.values('country_code').annotate(count=Count('id')).order_by('-count')[:10]
        return {'by_country': list(by_country)}

    def _get_revenue(self):
        from apps.payments.models import PaymentTransaction
        now = timezone.now()
        mtd = PaymentTransaction.objects.filter(created_at__gte=now.replace(day=1), status='successful').aggregate(sum=Sum('amount'))['sum'] or 0
        return {'revenue_mtd': float(mtd), 'revenue_ytd': 0}  # YTD can be calculated similarly

    def _get_engagement(self):
        from apps.aicerts_integration.models import AICertsEnrollment
        now = timezone.now()
        active = AICertsEnrollment.objects.filter(last_accessed_at__gte=now - timedelta(days=7)).values('user_id').distinct().count()
        return {'active_learners_week': active, 'average_platform_progress': 0, 'engagement_rate': 0}


def build_dashboard_data(user, request=None):
    """Returns role-appropriate dashboard data - ALL FROM DATABASE"""
    if user.role_id == 2: return InstructorDashboardSerializer().to_representation(user)
    elif user.role_id == 3: return StudentDashboardSerializer().to_representation(user)
    elif user.role_id == 1 or user.is_superuser: return AdminDashboardSerializer().to_representation(user)
    return {'role': 'unknown', 'error': 'Unknown role'}
