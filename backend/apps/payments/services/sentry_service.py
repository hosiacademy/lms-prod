"""
Sentry Integration for Payment System
Provides comprehensive error tracking, performance monitoring, and debugging
"""
import logging
from typing import Dict, Optional, Any
from functools import wraps
from django.conf import settings

logger = logging.getLogger(__name__)

# Check if Sentry is available
try:
    import sentry_sdk
    from sentry_sdk import capture_exception, capture_message, set_context, set_tag, set_user
    SENTRY_AVAILABLE = True
except ImportError:
    SENTRY_AVAILABLE = False
    logger.warning("Sentry SDK not installed - error tracking disabled")


class SentryPaymentMonitor:
    """
    Custom Sentry integration for payment monitoring

    Features:
    - Transaction performance tracking
    - Payment event breadcrumbs
    - Custom context for debugging
    - User identification
    - Tag-based filtering
    """

    def __init__(self):
        self.enabled = SENTRY_AVAILABLE and hasattr(settings, 'SENTRY_DSN') and settings.SENTRY_DSN

        if self.enabled:
            logger.info("Sentry payment monitoring enabled")
        else:
            logger.warning("Sentry payment monitoring disabled")

    def track_payment_initiation(self, transaction):
        """Track when a payment is initiated"""
        if not self.enabled:
            return

        try:
            # Add breadcrumb
            sentry_sdk.add_breadcrumb(
                category='payment',
                message='Payment initiated',
                level='info',
                data={
                    'transaction_id': str(transaction.id),
                    'amount': float(transaction.amount),
                    'currency': transaction.currency,
                    'provider': transaction.provider,
                    'country': transaction.country,
                }
            )

            # Set context
            set_context('payment_initiation', {
                'transaction_id': str(transaction.id),
                'amount': float(transaction.amount),
                'currency': transaction.currency,
                'provider': transaction.provider,
                'country': transaction.country,
                'description': transaction.description,
            })

            # Set tags for filtering
            set_tag('payment.provider', transaction.provider)
            set_tag('payment.currency', transaction.currency)
            set_tag('payment.country', transaction.country)

            # Set user context
            if transaction.user:
                set_user({
                    'id': str(transaction.user.id),
                    'email': transaction.user.email,
                    'username': transaction.user.username,
                })

        except Exception as e:
            logger.error(f"Error tracking payment initiation in Sentry: {e}")

    def track_payment_success(self, transaction):
        """Track successful payment"""
        if not self.enabled:
            return

        try:
            # Add breadcrumb
            sentry_sdk.add_breadcrumb(
                category='payment',
                message='Payment successful',
                level='info',
                data={
                    'transaction_id': str(transaction.id),
                    'amount': float(transaction.amount),
                    'currency': transaction.currency,
                    'provider_reference': transaction.provider_reference,
                }
            )

            # Set tags
            set_tag('payment.status', 'successful')
            set_tag('payment.amount_range', self._get_amount_range(float(transaction.amount)))

            # Capture message for analytics
            capture_message(
                f"Payment successful: {transaction.currency} {transaction.amount}",
                level='info'
            )

        except Exception as e:
            logger.error(f"Error tracking payment success in Sentry: {e}")

    def track_payment_failure(self, transaction, error_message: str = None):
        """Track failed payment"""
        if not self.enabled:
            return

        try:
            # Add breadcrumb
            sentry_sdk.add_breadcrumb(
                category='payment',
                message='Payment failed',
                level='error',
                data={
                    'transaction_id': str(transaction.id),
                    'amount': float(transaction.amount),
                    'currency': transaction.currency,
                    'error': error_message,
                }
            )

            # Set tags
            set_tag('payment.status', 'failed')

            # Set failure context
            set_context('payment_failure', {
                'transaction_id': str(transaction.id),
                'error_message': error_message,
                'provider': transaction.provider,
                'amount': float(transaction.amount),
            })

            # Capture the failure
            capture_message(
                f"Payment failed: {error_message or 'Unknown error'}",
                level='error'
            )

        except Exception as e:
            logger.error(f"Error tracking payment failure in Sentry: {e}")

    def track_webhook_received(self, provider: str, event_type: str, payload: Dict):
        """Track webhook reception"""
        if not self.enabled:
            return

        try:
            # Add breadcrumb
            sentry_sdk.add_breadcrumb(
                category='webhook',
                message=f'Webhook received: {event_type}',
                level='info',
                data={
                    'provider': provider,
                    'event_type': event_type,
                    'payload_size': len(str(payload)),
                }
            )

            # Set tags
            set_tag('webhook.provider', provider)
            set_tag('webhook.event_type', event_type)

        except Exception as e:
            logger.error(f"Error tracking webhook in Sentry: {e}")

    def track_sms_sent(self, transaction_id: str, phone_number: str, success: bool, error: str = None):
        """Track SMS delivery"""
        if not self.enabled:
            return

        try:
            # Add breadcrumb
            sentry_sdk.add_breadcrumb(
                category='notification',
                message=f'SMS {"sent" if success else "failed"}',
                level='info' if success else 'warning',
                data={
                    'transaction_id': transaction_id,
                    'phone_number': phone_number[-4:],  # Only last 4 digits for privacy
                    'success': success,
                    'error': error,
                }
            )

            # Set tags
            set_tag('notification.type', 'sms')
            set_tag('notification.success', str(success))

            # Capture failure
            if not success:
                capture_message(
                    f"SMS delivery failed: {error}",
                    level='warning'
                )

        except Exception as e:
            logger.error(f"Error tracking SMS in Sentry: {e}")

    def track_email_sent(self, transaction_id: str, email: str, success: bool, error: str = None):
        """Track email delivery"""
        if not self.enabled:
            return

        try:
            # Add breadcrumb
            sentry_sdk.add_breadcrumb(
                category='notification',
                message=f'Email {"sent" if success else "failed"}',
                level='info' if success else 'warning',
                data={
                    'transaction_id': transaction_id,
                    'email': email,
                    'success': success,
                    'error': error,
                }
            )

            # Set tags
            set_tag('notification.type', 'email')
            set_tag('notification.success', str(success))

            # Capture failure
            if not success:
                capture_message(
                    f"Email delivery failed: {error}",
                    level='warning'
                )

        except Exception as e:
            logger.error(f"Error tracking email in Sentry: {e}")

    def capture_payment_exception(
        self,
        exception: Exception,
        transaction=None,
        context: Dict[str, Any] = None
    ):
        """
        Capture payment-related exception with full context

        Args:
            exception: The exception to capture
            transaction: Optional payment transaction object
            context: Additional context dictionary
        """
        if not self.enabled:
            return

        try:
            # Add transaction context if available
            if transaction:
                set_context('transaction', {
                    'id': str(transaction.id),
                    'amount': float(transaction.amount),
                    'currency': transaction.currency,
                    'provider': transaction.provider,
                    'status': transaction.status,
                    'user_id': str(transaction.user.id) if transaction.user else None,
                })

                # Set tags
                set_tag('payment.provider', transaction.provider)
                set_tag('payment.status', transaction.status)

            # Add custom context
            if context:
                set_context('custom', context)

            # Capture the exception
            capture_exception(exception)

            logger.error(
                f"Payment exception captured in Sentry: {str(exception)}",
                extra={
                    'transaction_id': str(transaction.id) if transaction else None,
                    'exception_type': type(exception).__name__,
                }
            )

        except Exception as e:
            logger.error(f"Error capturing exception in Sentry: {e}")

    def start_transaction(self, name: str, op: str) -> Optional[Any]:
        """
        Start a Sentry transaction for performance monitoring

        Args:
            name: Transaction name (e.g., "payment.initiate")
            op: Operation type (e.g., "payment", "webhook")

        Returns:
            Transaction object or None
        """
        if not self.enabled:
            return None

        try:
            return sentry_sdk.start_transaction(
                name=name,
                op=op,
            )
        except Exception as e:
            logger.error(f"Error starting Sentry transaction: {e}")
            return None

    def _get_amount_range(self, amount: float) -> str:
        """Categorize transaction amount for filtering"""
        if amount < 50:
            return 'micro'
        elif amount < 200:
            return 'small'
        elif amount < 1000:
            return 'medium'
        elif amount < 5000:
            return 'large'
        else:
            return 'enterprise'


# Decorator for automatic Sentry transaction monitoring
def monitor_payment_performance(operation_name: str):
    """
    Decorator to automatically monitor function performance in Sentry

    Usage:
        @monitor_payment_performance('payment.initiate')
        def initiate_payment(transaction):
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not SENTRY_AVAILABLE:
                return func(*args, **kwargs)

            # Start transaction
            with sentry_sdk.start_transaction(
                op='payment',
                name=operation_name
            ) as transaction:
                try:
                    # Execute function
                    result = func(*args, **kwargs)

                    # Mark as successful
                    transaction.set_status('ok')

                    return result

                except Exception as e:
                    # Mark as failed
                    transaction.set_status('internal_error')

                    # Capture exception
                    capture_exception(e)

                    # Re-raise
                    raise

        return wrapper
    return decorator


# Singleton instance
sentry_monitor = SentryPaymentMonitor()
