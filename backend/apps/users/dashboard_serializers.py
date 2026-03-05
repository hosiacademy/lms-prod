# apps/users/dashboard_serializers.py
"""
Role-specific dashboard data serializers.
Returned at login and via the /api/v1/auth/dashboard/ endpoint.
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class InstructorDashboardSerializer(serializers.Serializer):
    """
    Aggregated dashboard data for instructors (role_id=2).
    Includes facilitator profile, course assignments, AICerts designations, and key stats.
    """

    def to_representation(self, user):
        data = {
            'role': 'instructor',
            'profile': self._get_facilitator_profile(user),
            'aicerts': self._get_aicerts_data(user),
            'course_assignments': self._get_course_assignments(user),
            'stats': self._get_instructor_stats(user),
        }
        return data

    def _get_facilitator_profile(self, user):
        try:
            fp = user.facilitator_profile
            return {
                'facilitator_id': fp.facilitator_id,
                'facilitator_type': fp.facilitator_type,
                'employee_number': fp.employee_number,
                'department': fp.department,
                'specialization': fp.specialization,
                'qualifications': fp.qualifications,
                'years_experience': fp.years_experience,
                'work_phone': fp.work_phone,
                'work_email': fp.work_email,
                'office_location': fp.office_location,
                'is_available': fp.is_available,
                'is_active': fp.is_active,
                'max_courses': fp.max_courses,
                'overall_rating': fp.overall_rating,
                'performance_band': fp.performance_band,
                'total_courses_taught': fp.total_courses_taught,
                'total_students_taught': fp.total_students_taught,
                'average_student_rating': fp.average_student_rating,
                'completion_rate': fp.completion_rate,
                'current_course_count': fp.current_course_count,
                'utilization_rate': fp.utilization_rate,
                'date_hired': fp.date_hired,
                'contract_expiry': fp.contract_expiry,
            }
        except Exception:
            return None

    def _get_aicerts_data(self, user):
        try:
            designations = user.aicerts_designations.filter(
                is_active=True
            ).select_related('course').values(
                'id',
                'course__id',
                'course__title',
                'course__shortname',
                'course__lms_course_id',
                'aicerts_instructor_id',
                'designated_at',
            )
            return {
                'is_aicerts_instructor': user.is_aicerts_instructor,
                'aicerts_user_id': user.aicerts_user_id,
                'designated_courses': list(designations),
                'designated_course_count': len(list(designations)),
            }
        except Exception:
            return {
                'is_aicerts_instructor': user.is_aicerts_instructor,
                'aicerts_user_id': user.aicerts_user_id,
                'designated_courses': [],
                'designated_course_count': 0,
            }

    def _get_course_assignments(self, user):
        try:
            fp = user.facilitator_profile
            assignments = fp.course_assignments.filter(
                status__in=['assigned', 'ongoing']
            ).select_related('course').values(
                'id',
                'assignment_id',
                'course__id',
                'course__title',
                'status',
                'assigned_date',
                'start_date',
                'expected_end_date',
            )
            return list(assignments)
        except Exception:
            return []

    def _get_instructor_stats(self, user):
        try:
            fp = user.facilitator_profile
            return {
                'total_courses_taught': fp.total_courses_taught,
                'total_students_taught': fp.total_students_taught,
                'average_student_rating': fp.average_student_rating,
                'completion_rate': fp.completion_rate,
                'active_assignments': fp.current_course_count,
            }
        except Exception:
            # Fall back to computing from designations alone
            designation_count = user.aicerts_designations.filter(is_active=True).count()
            return {
                'total_courses_taught': 0,
                'total_students_taught': 0,
                'average_student_rating': 0.0,
                'completion_rate': 0.0,
                'active_assignments': designation_count,
            }


class StudentDashboardSerializer(serializers.Serializer):
    """
    Aggregated dashboard data for students (role_id=3).
    Includes AICerts enrollments, provisional enrollments, and key stats.
    """

    def to_representation(self, user):
        data = {
            'role': 'student',
            'aicerts_enrollments': self._get_aicerts_enrollments(user),
            'provisional_enrollments': self._get_provisional_enrollments(user),
            'stats': self._get_student_stats(user),
        }
        return data

    def _get_aicerts_enrollments(self, user):
        try:
            enrollments = user.aicerts_enrollments.select_related('course').values(
                'id',
                'course__id',
                'course__title',
                'course__shortname',
                'course__lms_course_id',
                'aicerts_enrollment_status',
                'progress_percentage',
                'enrolled_at',
                'completed_at',
                'certificate_issued_at',
                'last_accessed_at',
            )
            return list(enrollments)
        except Exception:
            return []

    def _get_provisional_enrollments(self, user):
        try:
            enrollments = user.provisional_enrollments.filter(
                status__in=['provisional', 'cash_pending', 'confirmed']
            ).select_related('programme').values(
                'id',
                'reference_code',
                'enrollment_type',
                'status',
                'programme__id',
                'programme__title',
                'created_at',
                'expires_at',
                'prerequisites_verified',
            )
            return list(enrollments)
        except Exception:
            return []

    def _get_student_stats(self, user):
        try:
            total_enrolled = user.aicerts_enrollments.count()
            completed = user.aicerts_enrollments.filter(
                completed_at__isnull=False
            ).count()
            in_progress = user.aicerts_enrollments.filter(
                completed_at__isnull=True,
                aicerts_enrollment_status='active'
            ).count()
            certificates = user.aicerts_enrollments.filter(
                certificate_issued_at__isnull=False
            ).count()
            return {
                'total_enrolled': total_enrolled,
                'completed': completed,
                'in_progress': in_progress,
                'certificates_earned': certificates,
            }
        except Exception:
            return {
                'total_enrolled': 0,
                'completed': 0,
                'in_progress': 0,
                'certificates_earned': 0,
            }


def build_dashboard_data(user):
    """
    Returns role-appropriate dashboard data for a user.
    Used both at login and by the DashboardView.
    """
    if user.role_id == 2:
        serializer = InstructorDashboardSerializer()
        return serializer.to_representation(user)
    elif user.role_id == 3:
        serializer = StudentDashboardSerializer()
        return serializer.to_representation(user)
    else:
        return {'role': 'admin'}
