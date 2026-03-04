# apps/learnerships/signals.py
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from .models import LearnershipEnrollment, EnrollmentStatusHistory


@receiver(pre_save, sender=LearnershipEnrollment)
def track_enrollment_status_change(sender, instance, **kwargs):
    """
    Track status changes for audit trail before saving.
    Creates EnrollmentStatusHistory record when status changes.
    """
    if instance.pk:  # Only for updates, not new enrollments
        try:
            old_instance = LearnershipEnrollment.objects.get(pk=instance.pk)
            if old_instance.status != instance.status:
                # Status changed - will create history record after save
                instance._status_changed = True
                instance._old_status = old_instance.status
        except LearnershipEnrollment.DoesNotExist:
            pass


@receiver(post_save, sender=LearnershipEnrollment)
def create_status_history(sender, instance, created, **kwargs):
    """
    Create status history record after enrollment is saved.
    """
    if created:
        # Initial enrollment - create history for provisional status
        EnrollmentStatusHistory.objects.create(
            enrollment=instance,
            from_status='',
            to_status=instance.status,
            changed_by=instance.user,  # Student enrolled themselves
            reason='Initial enrollment'
        )
    elif getattr(instance, '_status_changed', False):
        # Status changed - create history record
        EnrollmentStatusHistory.objects.create(
            enrollment=instance,
            from_status=instance._old_status,
            to_status=instance.status,
            changed_by=getattr(instance, '_changed_by', None),
            reason=getattr(instance, '_change_reason', 'Status updated')
        )
        # Clean up temporary attributes
        delattr(instance, '_status_changed')
        delattr(instance, '_old_status')


@receiver(post_save, sender=LearnershipEnrollment)
def setup_chat_rooms_for_enrollment(sender, instance, created, **kwargs):
    """
    Automatically create chat rooms when a learner enrolls.
    Adds learner to:
    1. Community chat (all students & instructors)
    2. Course-specific chat
    3. Direct chat with instructor
    """
    if created:
        try:
            from apps.communication.services import ChatEnforcerService
            ChatEnforcerService.enforce_enrollment_chats(instance)
        except Exception as e:
            # Log error but don't block enrollment
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to setup chat rooms for enrollment {instance.id}: {e}")


@receiver(post_save, sender=LearnershipEnrollment)
def trigger_aicerts_on_confirmation(sender, instance, **kwargs):
    """
    Trigger AICerts course enrollments when a learnership enrollment is confirmed.
    """
    if getattr(instance, '_status_changed', False) and instance.status == 'confirmed':
        from apps.aicerts_integration.services import EnrollmentSyncService
        import logging
        logger = logging.getLogger(__name__)

        try:
            # 1. Collect all courses from all phases of the programme
            courses_to_enroll = []
            for phase in instance.programme.phases.all():
                # We need to map learnership Courses to AICerts raw courses
                for course in phase.courses.all():
                    # Check if this course has an external ID linking to AICerts
                    if course.external_id:
                        # Find the corresponding raw course for AICerts
                        from apps.aicerts_courses.models import AiCertsCourse
                        raw_course = AiCertsCourse.objects.filter(external_id=course.external_id).first()
                        if raw_course:
                            courses_to_enroll.append(raw_course)

            # 2. Enroll user in each course
            for raw_course in courses_to_enroll:
                try:
                    EnrollmentSyncService.enroll_user_in_course(instance.user, raw_course)
                    logger.info(f"Provisioned learnership course {raw_course.title} for {instance.user.email}")
                except Exception as e:
                    logger.error(f"Failed to provision learnership course {raw_course.id} for {instance.user.email}: {e}")

            # 3. Mark the Hosi Enrollment as active for learning
            from apps.payments.models import Enrollment, EnrollmentStatus
            hosi_enrollment = Enrollment.objects.filter(
                user=instance.user,
                training_id=instance.programme.id,
                enrollment_type='learnership'
            ).first()
            if hosi_enrollment:
                hosi_enrollment.status = EnrollmentStatus.ENROLLED
                hosi_enrollment.save(update_fields=['status'])

        except Exception as e:
            logger.error(f"Error triggering AICerts enrollment for confirmed learnership: {e}", exc_info=True)
