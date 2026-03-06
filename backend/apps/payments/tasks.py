"""
Celery Tasks for Payment Notifications
Handles async email and SMS delivery
"""
import logging
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

# Import Sentry monitoring
from apps.payments.services.sentry_service import sentry_monitor

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_payment_confirmation_email(self, transaction_id: str):
    """
    Send payment confirmation email (async)

    Args:
        transaction_id: UUID of the payment transaction

    Retries: 3 times with 5-minute delay
    """
    try:
        from apps.payments.models import PaymentTransaction

        # Get transaction
        transaction = PaymentTransaction.objects.get(id=transaction_id)

        # Prepare email
        subject = "Payment Confirmation - Hosi Academy"
        message = f"""
Dear {transaction.user.first_name or transaction.user.username},

Your payment of {transaction.amount} {transaction.currency} has been confirmed.

Transaction Details:
- Amount: {transaction.amount} {transaction.currency}
- Reference: {transaction.provider_reference}
- Date: {transaction.completed_at or timezone.now()}
- Description: {transaction.description or 'Course Payment'}

Thank you for your purchase!

If you have any questions, please contact our support team.

Best regards,
Hosi Academy Team
"""


        # Auto-generate chat messages
        try:
            from apps.enrollments.models import Enrollment
            enrollment = Enrollment.objects.filter(payment_transaction=transaction).first()
            if enrollment:
                from apps.communication.services import ChatEnforcerService
                ChatEnforcerService.enforce_enrollment_chats(enrollment)
        except Exception as e:
            logger.error(f"Failed to generate chat messages: {e}")
            
        # Send email

        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [transaction.user.email],
            fail_silently=False,
        )

        logger.info(
            f"Payment confirmation email sent to {transaction.user.email}",
            extra={
                'transaction_id': str(transaction_id),
                'user_email': transaction.user.email,
                'amount': float(transaction.amount),
            }
        )

        # Track email success in Sentry
        sentry_monitor.track_email_sent(
            transaction_id=str(transaction_id),
            email=transaction.user.email,
            success=True
        )

        return {'success': True, 'email': transaction.user.email}

    except PaymentTransaction.DoesNotExist:
        logger.error(f"Transaction {transaction_id} not found")
        return {'success': False, 'error': 'Transaction not found'}

    except Exception as e:
        logger.error(
            f"Failed to send payment email for transaction {transaction_id}: {str(e)}",
            exc_info=True
        )

        # Track email failure in Sentry
        try:
            from apps.payments.models import PaymentTransaction
            transaction = PaymentTransaction.objects.get(id=transaction_id)
            sentry_monitor.track_email_sent(
                transaction_id=str(transaction_id),
                email=transaction.user.email,
                success=False,
                error=str(e)
            )
        except Exception:
            pass  # Don't fail if tracking fails

        # Retry on failure
        try:
            raise self.retry(exc=e)
        except self.MaxRetriesExceededError:
            logger.error(f"Max retries exceeded for email {transaction_id}")
            return {'success': False, 'error': str(e)}


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_payment_confirmation_sms(self, transaction_id: str):
    """
    Send payment confirmation SMS (async)

    Args:
        transaction_id: UUID of the payment transaction

    Retries: 3 times with 5-minute delay
    """
    try:
        from apps.payments.models import PaymentTransaction
        from apps.payments.services.sms_service import sms_service, sms_template

        # Get transaction
        transaction = PaymentTransaction.objects.get(id=transaction_id)

        # Check if user has phone number
        phone_number = getattr(transaction.user, 'phone_number', None)
        if not phone_number:
            logger.warning(
                f"No phone number for user {transaction.user.id} - skipping SMS"
            )
            return {'success': False, 'error': 'No phone number'}

        # Generate SMS message
        message = sms_template.payment_success(
            amount=float(transaction.amount),
            currency=transaction.currency,
            reference=transaction.provider_reference or str(transaction.id)[:8],
            description=transaction.description
        )

        # Send SMS
        result = sms_service.send_sms(
            to_number=phone_number,
            message=message
        )

        if result['success']:
            logger.info(
                f"Payment SMS sent to {phone_number}",
                extra={
                    'transaction_id': str(transaction_id),
                    'phone_number': phone_number,
                    'message_sid': result['message_sid'],
                }
            )
        else:
            logger.warning(
                f"Failed to send SMS: {result['error']}",
                extra={'transaction_id': str(transaction_id)}
            )

        # Track SMS delivery in Sentry
        sentry_monitor.track_sms_sent(
            transaction_id=str(transaction_id),
            phone_number=phone_number,
            success=result['success'],
            error=result.get('error')
        )

        return result

    except PaymentTransaction.DoesNotExist:
        logger.error(f"Transaction {transaction_id} not found")
        return {'success': False, 'error': 'Transaction not found'}

    except Exception as e:
        logger.error(
            f"Failed to send payment SMS for transaction {transaction_id}: {str(e)}",
            exc_info=True
        )

        # Retry on failure
        try:
            raise self.retry(exc=e)
        except self.MaxRetriesExceededError:
            logger.error(f"Max retries exceeded for SMS {transaction_id}")
            return {'success': False, 'error': str(e)}


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_payment_failed_sms(self, transaction_id: str, reason: str = None):
    """
    Send payment failure SMS notification

    Args:
        transaction_id: UUID of the payment transaction
        reason: Failure reason
    """
    try:
        from apps.payments.models import PaymentTransaction
        from apps.payments.services.sms_service import sms_service, sms_template

        transaction = PaymentTransaction.objects.get(id=transaction_id)
        phone_number = getattr(transaction.user, 'phone_number', None)

        if not phone_number:
            return {'success': False, 'error': 'No phone number'}

        message = sms_template.payment_failed(
            amount=float(transaction.amount),
            currency=transaction.currency,
            reason=reason
        )

        result = sms_service.send_sms(to_number=phone_number, message=message)

        logger.info(f"Payment failure SMS sent to {phone_number}")
        return result

    except Exception as e:
        logger.error(f"Failed to send failure SMS: {str(e)}")
        try:
            raise self.retry(exc=e)
        except self.MaxRetriesExceededError:
            return {'success': False, 'error': str(e)}


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_refund_confirmation_sms(self, transaction_id: str):
    """
    Send refund confirmation SMS

    Args:
        transaction_id: UUID of the refund transaction
    """
    try:
        from apps.payments.models import PaymentRefund
        from apps.payments.services.sms_service import sms_service, sms_template

        refund = PaymentRefund.objects.get(id=transaction_id)
        phone_number = getattr(refund.original_transaction.user, 'phone_number', None)

        if not phone_number:
            return {'success': False, 'error': 'No phone number'}

        message = sms_template.refund_success(
            amount=float(refund.refund_amount),
            currency=refund.original_transaction.currency,
            reference=refund.provider_refund_id or str(refund.id)[:8]
        )

        result = sms_service.send_sms(to_number=phone_number, message=message)

        logger.info(f"Refund SMS sent to {phone_number}")
        return result

    except Exception as e:
        logger.error(f"Failed to send refund SMS: {str(e)}")
        try:
            raise self.retry(exc=e)
        except self.MaxRetriesExceededError:
            return {'success': False, 'error': str(e)}


@shared_task
def send_payment_notifications(transaction_id: str, include_sms: bool = True):
    """
    Send both email and SMS notifications for payment (parallel execution)

    Args:
        transaction_id: UUID of the payment transaction
        include_sms: Whether to send SMS (default: True)
    """
    # Trigger both tasks in parallel
    send_payment_confirmation_email.delay(transaction_id)

    if include_sms:
        send_payment_confirmation_sms.delay(transaction_id)

    logger.info(
        f"Payment notifications queued for transaction {transaction_id}",
        extra={'include_sms': include_sms}
    )
