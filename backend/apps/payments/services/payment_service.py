# apps/payments/services/payment_service.py
import json  # <-- Add this import
import logging
from typing import Dict, Any, Optional, List
from django.conf import settings
from django.db import transaction as db_transaction
from django.utils import timezone
from ..models import (
    PaymentTransaction, PaymentProvider, PaymentStatus, TransactionType,
    ProviderCountryConfig, CountryPaymentLandscape, PaymentProviderIntegration,
    Order
)
from ..adapters import get_adapter, ADAPTER_REGISTRY, PaymentError, SignatureVerificationError

# Import Sentry monitoring
from .sentry_service import sentry_monitor, monitor_payment_performance
from apps.enrollments.models import ProvisionalEnrollment
from apps.masterclasses.models import Masterclass
from apps.learnerships.models import LearnershipProgramme

logger = logging.getLogger(__name__)


class PaymentService:
    """
    Main service for orchestrating payments across all providers
    """
    
    def __init__(self):
        self.adapters = {}  # Cache for adapter instances
    
    def get_adapter_for_provider(self, provider_code: str, 
                                provider_config: ProviderCountryConfig = None):
        """Get or create adapter instance for provider"""
        if provider_code not in self.adapters:
            self.adapters[provider_code] = get_adapter(provider_code, provider_config)
        return self.adapters[provider_code]
    
    def get_available_providers(self, country: str, amount: float = None, 
                               currency: str = None) -> List[Dict[str, Any]]:
        """
        Get available payment providers for a country
        
        Args:
            country: Country code (ISO 3166-1 alpha-2)
            amount: Transaction amount (for validation)
            currency: Preferred currency
            
        Returns:
            List of available providers with details
        """
        providers = []
        
        # Get country landscape
        try:
            landscape = CountryPaymentLandscape.objects.get(country_code=country)
        except CountryPaymentLandscape.DoesNotExist:
            landscape = None
        
        # Get active provider configs for country
        configs = ProviderCountryConfig.objects.filter(
            country=country,
            is_active=True,
            provider__is_active=True,
        ).select_related('provider')
        
        for config in configs:
            try:
                adapter = self.get_adapter_for_provider(config.provider.code, config)
                
                # Check if adapter supports country
                if country not in adapter.get_supported_countries():
                    continue
                
                # Check currency support
                if currency and currency not in adapter.get_supported_currencies():
                    continue
                
                # Validate amount if provided
                if amount:
                    is_valid, message = adapter.validate_amount(amount, currency or config.supported_currencies[0])
                    if not is_valid:
                        continue
                
                # Get integration status
                integration = PaymentProviderIntegration.objects.filter(
                    provider=config.provider
                ).first()
                
                providers.append({
                    'code': config.provider.code,
                    'name': config.provider.name,
                    'category': config.provider.category,
                    'methods': adapter.get_supported_methods(),
                    'currencies': adapter.get_supported_currencies(),
                    'min_amount': float(config.min_amount),
                    'max_amount': float(config.max_amount),
                    'fee_percentage': float(config.fee_percentage),
                    'fixed_fee': float(config.fixed_fee),
                    'integration_status': integration.integration_status if integration else 'not_started',
                    'is_recommended': config.provider.is_recommended,
                    'priority': config.provider.priority,
                })
                
            except Exception as e:
                logger.error(f"Error getting provider {config.provider.code}: {e}")
                continue
        
        # Sort by priority and recommendation
        providers.sort(key=lambda x: (-x['priority'], -x['is_recommended'], x['name']))
        
        return providers
    
    @db_transaction.atomic
    def initiate_payment(self, user, amount: float, currency: str, country: str,
                        provider_code: str, description: str = "", 
                        metadata: Dict[str, Any] = None, **kwargs) -> Dict[str, Any]:
        """
        Initiate a payment with specified provider
        
        Args:
            user: User making payment
            amount: Payment amount
            currency: Currency code
            country: Country code
            provider_code: Payment provider code
            description: Payment description
            metadata: Additional metadata
            **kwargs: Provider-specific parameters
            
        Returns:
            Dict with payment initiation result
        """
        # Get provider config - special handling for EFT
        try:
            provider_config = ProviderCountryConfig.objects.get(
                provider__code=provider_code,
                country=country,
                is_active=True,
            )
        except ProviderCountryConfig.DoesNotExist:
            # Special case for EFT/Bank Transfer
            if provider_code == 'eft':
                try:
                    # Get or create EFT provider
                    from apps.payments.models import PaymentProviderModel
                    eft_provider, created = PaymentProviderModel.objects.get_or_create(
                        code='eft',
                        defaults={
                            'name': 'EFT / Bank Transfer',
                            'category': 'manual',
                            'is_active': True,
                        }
                    )
                    
                    # Create provider config for this country
                    provider_config, created = ProviderCountryConfig.objects.get_or_create(
                        provider=eft_provider,
                        country=country,
                        defaults={
                            'is_active': True,
                            'is_sandbox': False,
                            'min_amount': 1.00,
                            'max_amount': 1000000.00,
                            'fee_percentage': 0.0,
                            'fixed_fee': 0,
                            'supported_currencies': ['ZAR', 'USD', 'EUR'],
                            'supported_methods': ['bank_transfer'],
                        }
                    )
                except Exception as e:
                    raise PaymentError(f"Failed to setup EFT provider: {str(e)}")
            else:
                raise PaymentError(f"Provider {provider_code} not available for country {country}")
        
        # Validate amount limits
        if amount < float(provider_config.min_amount):
            raise PaymentError(f"Amount below minimum: {provider_config.min_amount}")
        if amount > float(provider_config.max_amount):
            raise PaymentError(f"Amount above maximum: {provider_config.max_amount}")
        
        # Extract details for guest/user
        is_corporate = kwargs.get('is_corporate', False)
        corp_details = kwargs.get('corporate_details', {})
        indiv_details = kwargs.get('individual_details', {})

        # Create payment transaction
        payment_transaction = PaymentTransaction.objects.create(
            user=user,
            order=metadata.get('order_id') if isinstance(metadata.get('order_id'), Order) else Order.objects.filter(id=metadata.get('order_id')).first() if metadata.get('order_id') else None,
            amount=amount,
            currency=currency,
            country=country,
            provider=provider_code,
            provider_config=provider_config,
            transaction_type=TransactionType.PURCHASE,
            provider_reference=self._generate_reference(provider_code),
            description=description or f"Payment of {amount} {currency}",
            status=PaymentStatus.PENDING,
            metadata=metadata or {},
            ip_address=kwargs.get('ip_address'),
            user_agent=kwargs.get('user_agent'),
            callback_url=kwargs.get('callback_url'),
            redirect_url=kwargs.get('redirect_url'),
            
            # Populate additional fields
            is_corporate=is_corporate,
            company_name=corp_details.get('company_name'),
            company_email=corp_details.get('contact_email'),
            company_phone=corp_details.get('contact_phone'),
            individual_name=indiv_details.get('full_name') or indiv_details.get('name'),
            individual_email=indiv_details.get('email'),
            individual_phone=indiv_details.get('phone'),
            enrollment_type=metadata.get('enrollment_type'),
        )

        # Track payment initiation in Sentry
        sentry_monitor.track_payment_initiation(payment_transaction)

        try:
            # Get adapter and initiate payment
            adapter = self.get_adapter_for_provider(provider_code, provider_config)

            # Fallback to Flutterwave for bank APIs without dedicated adapters
            if adapter is None:
                logger.info(f"No adapter for {provider_code}, using Flutterwave fallback")
                adapter = self.get_adapter_for_provider('flutterwave', None)
            
            if adapter is None:
                raise PaymentError(f"No payment adapter available for provider {provider_code}")

            # Validate amount with adapter
            is_valid, message = adapter.validate_amount(amount, currency)
            if not is_valid:
                payment_transaction.status = PaymentStatus.FAILED
                payment_transaction.metadata['validation_error'] = message
                payment_transaction.save()
                raise PaymentError(message)
            
            # Initiate payment with provider
            # Prepare kwargs for adapter - remove fields we pass explicitly
            adapter_kwargs = kwargs.copy()
            adapter_kwargs.pop('callback_url', None)
            adapter_kwargs.pop('redirect_url', None)

            result = adapter.initiate_payment(
                transaction=payment_transaction,
                callback_url=kwargs.get('callback_url') or 
                           f"{settings.SITE_URL}/api/v1/payments/callback/{payment_transaction.id}/",
                **adapter_kwargs
            )
            
            # Update transaction with provider response
            payment_transaction.metadata['provider_response'] = result
            payment_transaction.save()
            
            logger.info(
                f"Payment initiated: {payment_transaction.provider_reference} "
                f"via {provider_code} for {amount} {currency}",
                extra={
                    'transaction_id': str(payment_transaction.id),
                    'provider': provider_code,
                    'amount': amount,
                    'currency': currency,
                }
            )
            
            return {
                'transaction': payment_transaction,
                'checkout_url': result.get('checkout_url'),
                'requires_redirect': result.get('requires_redirect', False),
                'requires_stk_push': result.get('requires_stk_push', False),
                'provider_reference': result.get('provider_reference'),
                'additional_data': result.get('additional_data', {}),
            }
            
        except Exception as e:
            payment_transaction.status = PaymentStatus.FAILED
            payment_transaction.metadata['error'] = str(e)
            payment_transaction.save()

            # Track failure in Sentry with full context
            sentry_monitor.capture_payment_exception(
                exception=e,
                transaction=payment_transaction,
                context={
                    'operation': 'payment_initiation',
                    'provider': provider_code,
                    'error_message': str(e),
                }
            )

            logger.error(
                f"Payment initiation failed: {str(e)}",
                extra={
                    'transaction_id': str(payment_transaction.id),
                    'provider': provider_code,
                    'error': str(e),
                }
            )
            raise PaymentError(f"Payment initiation failed: {str(e)}")
    
    def handle_webhook(self, provider_code: str, payload: Dict[str, Any],
                      headers: Dict[str, str], raw_body: bytes = None) -> PaymentTransaction:
        """
        Handle incoming webhook from payment provider
        
        CRITICAL FIXES APPLIED:
        1. Idempotency: Checks if order already successful before processing
        2. Row locking: Uses select_for_update() to prevent race conditions
        3. Raw body: Accepts raw body for proper signature verification

        Args:
            provider_code: Provider code
            payload: Webhook payload
            headers: Webhook headers
            raw_body: Raw request body (bytes) for signature verification

        Returns:
            Updated payment transaction
        """
        # Track webhook reception in Sentry
        sentry_monitor.track_webhook_received(
            provider=provider_code,
            event_type=payload.get('event', 'unknown'),
            payload=payload
        )

        try:
            # Get adapter without config first for signature verification
            adapter = self.get_adapter_for_provider(provider_code)

            # CRITICAL FIX #4: Verify signature using RAW body if provided
            # This prevents signature verification failures due to JSON serialization differences
            body_for_verification = raw_body if raw_body else json.dumps(payload, sort_keys=True).encode('utf-8')
            
            if not adapter.verify_webhook_signature(body_for_verification, headers):
                raise SignatureVerificationError("Invalid webhook signature")

            # Parse webhook data
            webhook_data = adapter.parse_webhook(payload)
            reference = webhook_data.get('reference')

            if not reference:
                raise PaymentError("No reference found in webhook")

            # CRITICAL FIX #3: Use select_for_update() to prevent race conditions
            # This ensures only one webhook/process can update the transaction at a time
            with db_transaction.atomic():
                try:
                    transaction = PaymentTransaction.objects.select_for_update().get(
                        provider_reference=reference,
                        provider=provider_code,
                    )
                except PaymentTransaction.DoesNotExist:
                    # Try to find by checkout ID or other reference
                    transaction = PaymentTransaction.objects.select_for_update().filter(
                        metadata__contains={'checkout_id': reference}
                    ).first()

                    if not transaction:
                        raise PaymentError(f"Transaction not found for reference: {reference}")

                # CRITICAL FIX #2: IDEMPOTENCY CHECK
                # If transaction is already successful, skip processing but return OK
                # This handles webhook retries from payment gateways
                if transaction.status == PaymentStatus.SUCCESSFUL:
                    logger.info(
                        f"Webhook idempotency: Transaction {reference} already successful, skipping",
                        extra={
                            'transaction_id': str(transaction.id),
                            'provider': provider_code,
                        }
                    )
                    # Still update webhook metadata for audit trail
                    transaction.metadata['webhook_received'] = {
                        'payload': payload,
                        'headers': headers,
                        'parsed_data': webhook_data,
                        'received_at': timezone.now().isoformat(),
                    }
                    transaction.webhook_received = True
                    transaction.webhook_processed_at = timezone.now()
                    transaction.save(update_fields=['metadata', 'webhook_received', 'webhook_processed_at'])
                    return transaction

                # Update transaction based on webhook
                transaction.metadata['webhook_received'] = {
                    'payload': payload,
                    'headers': headers,
                    'parsed_data': webhook_data,
                    'received_at': timezone.now().isoformat(),
                }
                transaction.webhook_received = True
                transaction.webhook_processed_at = timezone.now()

                # Update status based on webhook event
                event = webhook_data.get('event', '')
                status = webhook_data.get('status', '')

                if 'success' in event.lower() or 'success' in status.lower():
                    transaction.status = PaymentStatus.SUCCESSFUL
                    transaction.completed_at = timezone.now()

                    # Track success in Sentry
                    sentry_monitor.track_payment_success(transaction)

                    # Trigger post-payment actions (now async)
                    self._handle_successful_payment(transaction)

                elif 'fail' in event.lower() or 'fail' in status.lower():
                    transaction.status = PaymentStatus.FAILED

                    # Track failure in Sentry
                    error_message = webhook_data.get('error_message', status)
                    sentry_monitor.track_payment_failure(transaction, error_message)

                elif 'cancel' in event.lower():
                    transaction.status = PaymentStatus.CANCELLED

                elif 'refund' in event.lower():
                    transaction.status = PaymentStatus.REFUNDED

                transaction.save()

                # Log webhook processing
                logger.info(
                    f"Webhook processed: {reference} -> {transaction.status}",
                    extra={
                        'transaction_id': str(transaction.id),
                        'provider': provider_code,
                        'event': event,
                        'status': transaction.status,
                    }
                )

                return transaction

        except Exception as e:
            logger.error(
                f"Webhook processing failed: {str(e)}",
                extra={
                    'provider': provider_code,
                    'payload': payload,
                    'error': str(e),
                }
            )
            raise PaymentError(f"Webhook processing failed: {str(e)}")
    
    def verify_payment(self, transaction_id: str) -> Dict[str, Any]:
        """
        Verify payment status with provider
        
        Args:
            transaction_id: Transaction ID or provider reference
            
        Returns:
            Verification result
        """
        try:
            # Find transaction
            try:
                transaction = PaymentTransaction.objects.get(id=transaction_id)
            except (PaymentTransaction.DoesNotExist, ValueError):
                # Try provider reference
                transaction = PaymentTransaction.objects.get(
                    provider_reference=transaction_id
                )
            
            # Get adapter and verify
            adapter = self.get_adapter_for_provider(
                transaction.provider,
                transaction.provider_config
            )
            
            result = adapter.verify_payment(transaction.provider_reference)
            
            # Update transaction if status changed
            if result.get('status') and result['status'] != transaction.status:
                transaction.status = result['status']
                if result['status'] == PaymentStatus.SUCCESSFUL:
                    transaction.completed_at = timezone.now()
                    self._handle_successful_payment(transaction)
                transaction.save()
            
            return {
                'transaction': transaction,
                'status': result['status'],
                'provider_data': result.get('provider_data', {}),
                'verified_at': timezone.now(),
            }
            
        except Exception as e:
            logger.error(f"Payment verification failed: {str(e)}")
            raise PaymentError(f"Payment verification failed: {str(e)}")
    
    def refund_payment(self, transaction_id: str, amount: float = None, 
                      reason: str = "") -> Dict[str, Any]:
        """
        Process refund for transaction
        
        Args:
            transaction_id: Original transaction ID
            amount: Refund amount (None = full amount)
            reason: Refund reason
            
        Returns:
            Refund result
        """
        try:
            # Find transaction
            transaction = PaymentTransaction.objects.get(id=transaction_id)
            
            # Validate transaction can be refunded
            if transaction.status != PaymentStatus.SUCCESSFUL:
                raise PaymentError("Only successful transactions can be refunded")
            
            if transaction.metadata.get('refunded'):
                raise PaymentError("Transaction already refunded")
            
            # Get adapter and process refund
            adapter = self.get_adapter_for_provider(
                transaction.provider,
                transaction.provider_config
            )
            
            result = adapter.refund_payment(
                transaction=transaction,
                amount=amount,
                reason=reason,
            )
            
            # Create refund record
            from ..models import PaymentRefund
            refund = PaymentRefund.objects.create(
                original_transaction=transaction,
                refund_amount=amount or transaction.amount,
                refund_reason=reason,
                refund_reference=result.get('refund_id') or self._generate_reference('REFUND'),
                status='completed' if result.get('status') == 'success' else 'failed',
                provider_response=result.get('provider_data', {}),
                provider_refund_id=result.get('refund_id'),
                provider_config=transaction.provider_config,
                initiated_by=transaction.user,
                completed_at=timezone.now(),
            )
            
            # Update original transaction
            transaction.status = PaymentStatus.REFUNDED
            transaction.metadata['refunded'] = True
            transaction.metadata['refund_id'] = str(refund.id)
            transaction.save()
            
            logger.info(
                f"Refund processed: {refund.refund_reference} for {transaction.provider_reference}",
                extra={
                    'transaction_id': str(transaction.id),
                    'refund_id': str(refund.id),
                    'amount': refund.refund_amount,
                    'provider': transaction.provider,
                }
            )
            
            return {
                'refund': refund,
                'transaction': transaction,
                'provider_data': result.get('provider_data', {}),
            }
            
        except Exception as e:
            logger.error(f"Refund failed: {str(e)}")
            raise PaymentError(f"Refund failed: {str(e)}")
    
    def _generate_reference(self, prefix: str = "HOSI") -> str:
        """Generate unique reference"""
        import uuid
        import time
        timestamp = int(time.time())
        unique_id = uuid.uuid4().hex[:8].upper()
        return f"{prefix}_{timestamp}_{unique_id}"
    
    def _handle_successful_payment(self, transaction: PaymentTransaction):
        """
        Handle post-payment actions.
        CRITICAL: Only updates financial state. Provisioning is done async via Celery.
        
        This ensures:
        1. Payment is marked SUCCESSFUL even if external APIs fail
        2. External API calls (AICerts, Moodle, email) are retried automatically
        3. No database rollback due to external service failures
        """
        from apps.payments.tasks import (
            provision_enrollment_async,
            send_payment_confirmation_email,
            send_payment_confirmation_sms,
        )
        
        # === 1. GUEST USER CREATION ===
        user = transaction.user
        if not user:
            # Create user from transaction details
            from django.contrib.auth import get_user_model
            User = get_user_model()

            # Try to get email from transaction fields or metadata
            email = (transaction.individual_email or
                     transaction.company_email or
                     transaction.metadata.get('individual_details', {}).get('email') or
                     transaction.metadata.get('corporate_details', {}).get('contact_email') or
                     transaction.metadata.get('email'))

            if not email:
                logger.error(f"Cannot create user for transaction {transaction.id}: No email found")
                return # Can't proceed without email

            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                # Create new user
                username = email.split('@')[0]
                base_username = username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{counter}"
                    counter += 1

                # Determine name
                full_name = transaction.individual_name or transaction.company_name or ""
                first_name = ""
                last_name = ""
                if full_name:
                    parts = full_name.split(' ')
                    first_name = parts[0]
                    if len(parts) > 1:
                        last_name = ' '.join(parts[1:])

                user = User.objects.create_user(
                    username=username,
                    email=email,
                    first_name=first_name,
                    last_name=last_name
                )
                # Set a random password they can reset
                import secrets
                user.set_password(secrets.token_urlsafe(12))
                user.country = transaction.country
                user.save()
                logger.info(f"Created new user {user.email} after successful payment")

            # Link user to transaction
            transaction.user = user
            transaction.save()

        # === 2. ORDER LINKING & UPDATING ===
        order = transaction.order
        if order:
            if not order.user:
                order.user = user
            order.status = 'completed'
            # Support both payment_status and status fields for safety
            if hasattr(order, 'payment_status'):
                order.payment_status = PaymentStatus.SUCCESSFUL
            order.save()
            logger.info(f"Order {order.tracking} marked as completed for user {user.email}")

        # === 3. ASYNC ENROLLMENT PROVISIONING ===
        # Trigger Celery task instead of synchronous provisioning
        # This decouples financial success from fulfillment
        enrollment_type = transaction.enrollment_type or transaction.metadata.get('enrollment_type')
        program_id = transaction.metadata.get('program_id')
        course_ids = transaction.metadata.get('course_ids', [])

        has_content = program_id or (enrollment_type == 'custom_selection' and course_ids)

        if enrollment_type and has_content:
            # Queue async provisioning task with automatic retries
            provision_enrollment_async.delay(str(transaction.id))
            logger.info(
                f"Queued async provisioning for transaction {transaction.id}",
                extra={
                    'user_email': user.email if user else 'unknown',
                    'enrollment_type': enrollment_type,
                }
            )
        else:
            logger.warning(
                f"No enrollment data for transaction {transaction.id}, skipping provisioning",
                extra={'enrollment_type': enrollment_type}
            )

        # === 4. ASYNC NOTIFICATIONS ===
        # Send email and SMS notifications in parallel via Celery
        try:
            send_payment_confirmation_email.delay(str(transaction.id))
            send_payment_confirmation_sms.delay(str(transaction.id))
            logger.info(f"Queued payment notifications for transaction {transaction.id}")
        except Exception as e:
            logger.error(f"Failed to queue notifications: {str(e)}")
            # Don't fail - notifications are not critical

        # === 5. UPDATE INSTRUCTOR REVENUE ===
        # This is internal, can remain synchronous
        self._update_instructor_revenue(transaction)

    def _provision_enrollment(self, user, enrollment_type, program_id, transaction):
        """
        Provision enrollment based on type.
        """
        from apps.aicerts_integration.services import EnrollmentSyncService
        from apps.aicerts_courses.models import AiCertsCourse

        logger.info(f"Provisioning {enrollment_type} for user {user.email}")

        if enrollment_type == 'masterclass':
            # Enroll directly in masterclass and its linked AICerts courses
            try:
                masterclass = Masterclass.objects.get(id=program_id)

                for course in masterclass.provider_courses.all():
                    try:
                        EnrollmentSyncService.enroll_user_in_course(user, course)
                        logger.info(f"Enrolled {user.email} in AICerts course {course.title} (Masterclass)")
                    except Exception as e:
                        logger.error(f"Failed to enroll {user.email} in course {course.id}: {e}")

                masterclass.current_participants += 1
                masterclass.save()

            except Masterclass.DoesNotExist:
                logger.error(f"Masterclass {program_id} not found for provisioning")

        elif enrollment_type == 'custom_selection':
            # Student paid for individual AICerts courses via the catalog cart.
            # metadata['course_ids'] are the object_id values from CartItem (AiCertsCourse PKs).
            course_ids = transaction.metadata.get('course_ids', [])
            if not course_ids:
                logger.error(f"custom_selection enrollment has no course_ids in metadata for tx {transaction.id}")
                return

            for course_id in course_ids:
                try:
                    course = AiCertsCourse.objects.get(id=course_id)
                    EnrollmentSyncService.enroll_user_in_course(user, course)
                    logger.info(f"Enrolled {user.email} in AICerts course {course.title} (custom_selection)")
                except AiCertsCourse.DoesNotExist:
                    logger.error(f"AiCertsCourse id={course_id} not found (custom_selection tx {transaction.id})")
                except Exception as e:
                    logger.error(f"Failed to enroll {user.email} in course {course_id}: {e}")

        elif enrollment_type == 'learnership':
            # Create a provisional enrollment that requires prerequisite verification
            try:
                programme = LearnershipProgramme.objects.get(id=program_id)
                ProvisionalEnrollment.objects.create(
                    user=user,
                    programme=programme,
                    payment_transaction=transaction,
                    enrollment_type='learnership',
                    status='provisional',
                    metadata=transaction.metadata
                )
                logger.info(f"Created provisional learnership enrollment for user {user.email}")
            except LearnershipProgramme.DoesNotExist:
                logger.error(f"LearnershipProgramme {program_id} not found")

    def _enroll_user_in_course(self, user, course_id):
        """Enroll user in single course (legacy handler)"""
        from apps.aicerts_integration.services import SSOService
        from apps.aicerts_courses.models import AiCertsCourse
        
        try:
            course = AiCertsCourse.objects.get(id=course_id)
            sso_service = SSOService()
            sso_service.enroll_user(user, course)
            logger.info(f"Successfully enrolled user {user.email} in course {course.title}")
        except Exception as e:
            logger.error(f"Failed to enroll user in course {course_id}: {str(e)}")
    
    def _send_payment_notifications(self, transaction: PaymentTransaction):
        """
        Send async payment notifications (email + SMS)

        Uses Celery to send notifications asynchronously:
        - Email confirmation
        - SMS confirmation (if phone number available)

        Args:
            transaction: Successful payment transaction
        """
        try:
            # Import Celery task
            from ..tasks import send_payment_notifications

            # Queue notifications (async via Celery)
            send_payment_notifications.delay(
                transaction_id=str(transaction.id),
                include_sms=True
            )

            logger.info(
                f"Payment notifications queued for transaction {transaction.id}",
                extra={
                    'transaction_id': str(transaction.id),
                    'user_id': transaction.user.id,
                    'amount': float(transaction.amount),
                }
            )

        except Exception as e:
            logger.error(
                f"Failed to queue payment notifications: {str(e)}",
                extra={'transaction_id': str(transaction.id)}
            )
            # Fallback to synchronous email if Celery fails
            self._send_payment_confirmation_fallback(transaction)

    def _send_payment_confirmation_fallback(self, transaction: PaymentTransaction):
        """
        Fallback method to send email synchronously if Celery is unavailable

        Args:
            transaction: Payment transaction
        """
        from django.core.mail import send_mail

        try:
            subject = f"Payment Confirmation - Hosi Academy"
            message = f"""
Dear {transaction.user.get_full_name() or transaction.user.email},

Your payment of {transaction.amount} {transaction.currency} has been confirmed.
Transaction Reference: {transaction.provider_reference}

Thank you for your purchase!

Best regards,
Hosi Academy Team
            """

            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [transaction.user.email],
                fail_silently=True,
            )

            logger.warning(
                f"Sent payment email via fallback (Celery unavailable)",
                extra={'transaction_id': str(transaction.id)}
            )

        except Exception as e:
            logger.error(f"Fallback email also failed: {str(e)}")
    
    def _update_instructor_revenue(self, transaction: PaymentTransaction):
        """Update instructor revenue after successful payment"""
        try:
            from ..models import InstructorPayout
            
            # Get instructor ID from metadata or order items
            instructor_id = transaction.metadata.get('instructor_id')
            if not instructor_id and transaction.order:
                # Get from first order item
                item = transaction.order.items.first()
                if item:
                    instructor_id = item.instructor_id
            
            if instructor_id:
                payout, created = InstructorPayout.objects.get_or_create(
                    instructor_id=instructor_id,
                )
                payout.revenue += transaction.amount
                payout.pending_amount += transaction.amount * 0.7  # 70% to instructor
                payout.save()
                
        except Exception as e:
            logger.error(f"Failed to update instructor revenue: {str(e)}")
    
    def reconcile_payments(self, provider_code: str, date=None):
        """
        Reconcile payments for provider
        
        Args:
            provider_code: Provider code
            date: Reconciliation date (defaults to yesterday)
        """
        from ..models import PaymentReconciliation
        from datetime import datetime, timedelta
        
        try:
            if not date:
                date = (datetime.now() - timedelta(days=1)).date()
            
            # Get provider configs
            configs = ProviderCountryConfig.objects.filter(
                provider__code=provider_code,
                is_active=True,
            )
            
            for config in configs:
                # Create reconciliation record
                reconciliation = PaymentReconciliation.objects.create(
                    provider_config=config,
                    reconciliation_date=date,
                    currency=config.supported_currencies[0] if config.supported_currencies else 'USD',
                    status='processing',
                    started_at=timezone.now(),
                )
                
                try:
                    # Get transactions for date
                    transactions = PaymentTransaction.objects.filter(
                        provider_config=config,
                        created_at__date=date,
                        reconciled=False,
                    )
                    
                    # Get adapter for fetching provider statement
                    adapter = self.get_adapter_for_provider(provider_code, config)
                    
                    # Fetch provider statement (implementation depends on provider)
                    # provider_data = adapter.fetch_statement(date)
                    
                    # Match transactions
                    matched = 0
                    total_amount = 0
                    
                    for tx in transactions:
                        # Try to match with provider data
                        # if self._match_transaction(tx, provider_data):
                        #     tx.reconciled = True
                        #     tx.reconciliation_date = date
                        #     tx.save()
                        #     matched += 1
                        total_amount += float(tx.amount)
                    
                    # Update reconciliation
                    reconciliation.total_transactions = transactions.count()
                    reconciliation.matched_transactions = matched
                    reconciliation.unmatched_transactions = transactions.count() - matched
                    reconciliation.total_amount = total_amount
                    reconciliation.matched_amount = total_amount  # Simplified
                    reconciliation.status = 'completed'
                    reconciliation.completed_at = timezone.now()
                    reconciliation.save()
                    
                    logger.info(
                        f"Reconciliation completed for {provider_code} on {date}: "
                        f"{matched}/{transactions.count()} matched",
                        extra={
                            'provider': provider_code,
                            'date': date.isoformat(),
                            'matched': matched,
                            'total': transactions.count(),
                        }
                    )
                    
                except Exception as e:
                    reconciliation.status = 'failed'
                    reconciliation.notes = str(e)
                    reconciliation.save()
                    logger.error(f"Reconciliation failed: {str(e)}")
                    
        except Exception as e:
            logger.error(f"Reconciliation process failed: {str(e)}")
            raise PaymentError(f"Reconciliation failed: {str(e)}")


# Singleton instance
payment_service = PaymentService()