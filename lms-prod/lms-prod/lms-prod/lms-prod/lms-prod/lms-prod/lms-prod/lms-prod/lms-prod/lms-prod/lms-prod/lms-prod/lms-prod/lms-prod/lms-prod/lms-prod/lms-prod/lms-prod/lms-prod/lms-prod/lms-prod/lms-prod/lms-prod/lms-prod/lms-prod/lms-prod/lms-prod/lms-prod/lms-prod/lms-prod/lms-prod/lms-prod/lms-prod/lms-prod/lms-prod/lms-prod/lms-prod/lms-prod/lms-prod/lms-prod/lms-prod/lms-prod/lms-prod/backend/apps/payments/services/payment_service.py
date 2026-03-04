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
    Enrollment, EnrollmentStatus, EnrollmentType
)
from ..adapters import get_adapter, ADAPTER_REGISTRY, PaymentError, SignatureVerificationError

from apps.communication.services import SocketService, ChatEnforcerService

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
                        metadata: Dict[str, Any] = None,
                        enrollment_type: str = 'masterclass',
                        is_corporate: bool = False,
                        corporate_details: Dict[str, Any] = None,
                        individual_details: Dict[str, Any] = None,
                        **kwargs) -> Dict[str, Any]:
        """
        Initiate a payment with specified provider (with corporate/individual support)

        Args:
            user: User making payment
            amount: Payment amount
            currency: Currency code
            country: Country code
            provider_code: Payment provider code
            description: Payment description
            metadata: Additional metadata
            enrollment_type: Type of enrollment (masterclass, learnership, industry, custom_selection)
            is_corporate: Whether this is a corporate payment
            corporate_details: Corporate payment details (if is_corporate=True)
            individual_details: Individual payment details (if is_corporate=False)
            **kwargs: Provider-specific parameters

        Returns:
            Dict with payment initiation result
        """
        # Get provider config
        try:
            provider_config = ProviderCountryConfig.objects.get(
                provider__code=provider_code,
                country=country,
                is_active=True,
            )
        except ProviderCountryConfig.DoesNotExist:
            raise PaymentError(f"Provider {provider_code} not available for country {country}")
        
        # Validate amount limits
        if amount < float(provider_config.min_amount):
            raise PaymentError(f"Amount below minimum: {provider_config.min_amount}")
        if amount > float(provider_config.max_amount):
            raise PaymentError(f"Amount above maximum: {provider_config.max_amount}")
        
        # Create payment transaction with corporate/individual details
        payment_transaction = PaymentTransaction.objects.create(
            user=user,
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
            # NEW FIELDS FOR ENROLLMENT CONTEXT
            enrollment_type=enrollment_type,
            is_corporate=is_corporate,
        )

        # Store corporate details if provided
        if is_corporate and corporate_details:
            payment_transaction.company_name = corporate_details.get('company_name', '')
            payment_transaction.company_email = corporate_details.get('contact_email', '')
            payment_transaction.company_phone = corporate_details.get('contact_phone', '')
            payment_transaction.company_address = corporate_details.get('company_address', '')
            payment_transaction.vat_number = corporate_details.get('vat_number', '')

        # Store individual details if provided
        if not is_corporate and individual_details:
            payment_transaction.individual_name = individual_details.get('full_name', '')
            payment_transaction.individual_email = individual_details.get('email', '')
            payment_transaction.individual_phone = individual_details.get('phone', '')

        payment_transaction.save()
        
        try:
            # Get adapter and initiate payment
            adapter = self.get_adapter_for_provider(provider_code, provider_config)
            
            # Validate amount with adapter
            is_valid, message = adapter.validate_amount(amount, currency)
            if not is_valid:
                payment_transaction.status = PaymentStatus.FAILED
                payment_transaction.metadata['validation_error'] = message
                payment_transaction.save()
                raise PaymentError(message)
            
            # Initiate payment with provider
            result = adapter.initiate_payment(
                transaction=payment_transaction,
                callback_url=kwargs.get('callback_url') or 
                           f"{settings.SITE_URL}/api/payments/callback/{payment_transaction.id}/",
                **kwargs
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
                      headers: Dict[str, str]) -> PaymentTransaction:
        """
        Handle incoming webhook from payment provider
        
        Args:
            provider_code: Provider code
            payload: Webhook payload
            headers: Webhook headers
            
        Returns:
            Updated payment transaction
        """
        try:
            # Get adapter without config first for signature verification
            adapter = self.get_adapter_for_provider(provider_code)
            
            # Verify webhook signature
            if not adapter.verify_webhook_signature(
                json.dumps(payload, sort_keys=True).encode('utf-8'),  # <-- json is now imported
                headers
            ):
                raise SignatureVerificationError("Invalid webhook signature")  # <-- SignatureVerificationError is now imported
            
            # Parse webhook data
            webhook_data = adapter.parse_webhook(payload)
            reference = webhook_data.get('reference')
            
            if not reference:
                raise PaymentError("No reference found in webhook")
            
            # Find transaction
            try:
                transaction = PaymentTransaction.objects.get(
                    provider_reference=reference,
                    provider=provider_code,
                )
            except PaymentTransaction.DoesNotExist:
                # Try to find by checkout ID or other reference
                transaction = PaymentTransaction.objects.filter(
                    metadata__contains={'checkout_id': reference}
                ).first()
                
                if not transaction:
                    raise PaymentError(f"Transaction not found for reference: {reference}")
            
            # Update transaction based on webhook
            with db_transaction.atomic():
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
                    
                    # Trigger post-payment actions
                    self._handle_successful_payment(transaction)
                    
                elif 'fail' in event.lower() or 'fail' in status.lower():
                    transaction.status = PaymentStatus.FAILED
                    self._send_payment_failure_notification(transaction)
                    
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
                elif result['status'] == PaymentStatus.FAILED:
                    self._send_payment_failure_notification(transaction)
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
    
    @db_transaction.atomic
    def confirm_manual_payment(self, transaction_identifier: str, admin_user=None, notes: str = "") -> PaymentTransaction:
        """
        Manually confirm a pending transaction (usually for Cash/Bank Transfer).
        
        Args:
            transaction_identifier: ID or provider reference
            admin_user: User performing the confirmation
            notes: Reason or reference notes
            
        Returns:
            Updated PaymentTransaction
        """
        try:
            # Find transaction
            try:
                transaction = PaymentTransaction.objects.get(id=transaction_identifier)
            except (PaymentTransaction.DoesNotExist, ValueError):
                transaction = PaymentTransaction.objects.get(provider_reference=transaction_identifier)
            
            # Validate status
            if transaction.status == PaymentStatus.SUCCESSFUL:
                raise PaymentError("Transaction is already marked as successful")
            
            # Update status
            transaction.status = PaymentStatus.SUCCESSFUL
            transaction.completed_at = timezone.now()
            
            # Update metadata
            transaction.metadata['manual_confirmation'] = {
                'confirmed_by': admin_user.id if admin_user else 'system',
                'confirmed_at': timezone.now().isoformat(),
                'notes': notes
            }
            transaction.save()
            
            # Trigger provisioning
            logger.info(f"Manual payment confirmation for {transaction.provider_reference} by {admin_user}")
            self._handle_successful_payment(transaction)
            
            return transaction
            
        except PaymentTransaction.DoesNotExist:
            raise PaymentError(f"Transaction {transaction_identifier} not found")
        except Exception as e:
            logger.error(f"Manual confirmation failed: {str(e)}")
            raise PaymentError(f"Manual confirmation failed: {str(e)}")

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
        Handle post-payment actions with enrollment type logic.
        Orchestrates order completion, enrollment provisioning, and notifications.
        """
        # 1. Update order status if linked
        if transaction.order:
            try:
                transaction.order.payment_status = PaymentStatus.SUCCESSFUL
                transaction.order.status = 'completed'
                transaction.order.save()
            except Exception as e:
                logger.error(f"Failed to update order status: {e}")

        # 2. Get the main Enrollment record
        # This record is created during the multi-step form process on the frontend
        enrollment = Enrollment.objects.filter(order=transaction.order).first()
        if not enrollment:
            enrollment_id = transaction.metadata.get('enrollment_id')
            if enrollment_id:
                enrollment = Enrollment.objects.filter(id=enrollment_id).first()

        if enrollment:
            # Mark as enrolled
            enrollment.status = EnrollmentStatus.ENROLLED
            if not enrollment.enrolled_at:
                enrollment.enrolled_at = transaction.completed_at or timezone.now()
            enrollment.save()
            
            logger.info(f"Provisioning access for Enrollment: {enrollment.enrollment_code}")

            # 3. Provisioning Logic based on Enrollment Type
            self._provision_training_access(enrollment)

            # 4. Enforce Chat Enrollment (Community, Course, Instructor)
            try:
                ChatEnforcerService.enforce_enrollment_chats(enrollment)
            except Exception as e:
                logger.error(f"Failed to enforce chat enrollment: {e}")

            # 5. Send Confirmation Notifications (Email/SMS with SSO links)
            self._send_enrollment_notifications(enrollment)
            
            # 6. Real-time Socket.IO notification
            SocketService.notify_enrollment_success(transaction.user.id, {
                'enrollment_code': enrollment.enrollment_code,
                'program_name': str(enrollment.content_object),
                'status': 'enrolled'
            })
        else:
            # Fallback for transactions without direct enrollment linkage
            SocketService.notify_payment_status(transaction.user.id, 'successful', {
                'reference': transaction.provider_reference,
                'amount': float(transaction.amount),
                'currency': transaction.currency
            })
            logger.warning(f"No enrollment found for transaction {transaction.id}")

    def _provision_training_access(self, enrollment: Enrollment):
        """Provision access to content based on training type"""
        user = enrollment.user
        training_type = enrollment.enrollment_type
        
        try:
            # Get the enrolled item (Masterclass, LearnershipProgramme, AiCertsCourse, Offering)
            item = enrollment.get_enrolled_item()
            
            if training_type in [EnrollmentType.MASTERCLASS, EnrollmentType.INDUSTRY_TRAINING, EnrollmentType.ROLE_TRAINING, EnrollmentType.CUSTOM_SELECTION]:
                # Provision access in AICERTS
                courses_to_enroll = []
                
                if training_type == EnrollmentType.MASTERCLASS:
                    # Masterclass has provider_courses (ManyToMany to AiCertsCourse RAW)
                    if isinstance(item, Masterclass):
                        courses_to_enroll = list(item.provider_courses.all())
                
                elif training_type == EnrollmentType.INDUSTRY_TRAINING:
                    # industry_training points to AiCertsCourse (Hosi Managed)
                    if isinstance(item, AiCertsCourse):
                        if item.raw_course:
                            courses_to_enroll = [item.raw_course]
                
                elif training_type == EnrollmentType.ROLE_TRAINING:
                    # Role training points to Offering (Groups managed courses)
                    if isinstance(item, Offering):
                        courses_to_enroll = [ec.raw_course for ec in item.courses.all() if ec.raw_course]

                elif training_type == EnrollmentType.CUSTOM_SELECTION:
                    # Custom selection - metadata or enrollment data should contain the selected courses
                    # In Pathway 4 (Custom Selection), users can have multiple individual courses
                    selected_course_ids = enrollment.metadata.get('selected_course_ids', [])
                    if not selected_course_ids and enrollment.object_id:
                        selected_course_ids = [enrollment.object_id]
                    
                    if selected_course_ids:
                        from apps.industry_based_training.models import AiCertsCourse
                        for cid in selected_course_ids:
                            try:
                                c = AiCertsCourse.objects.get(pk=cid)
                                if c.raw_course:
                                    courses_to_enroll.append(c.raw_course)
                            except:
                                continue

                # Enroll user in all identified AICerts courses via the sync service
                from apps.aicerts_integration.services import EnrollmentSyncService
                for course in courses_to_enroll:
                    try:
                        EnrollmentSyncService.enroll_user_in_course(user, course)
                        logger.info(f"Successfully provisioned AICerts course {course.title} for {user.email}")
                    except Exception as e:
                        logger.error(f"Failed to provision AICerts course {course.title} for {user.email}: {e}")

            elif training_type == EnrollmentType.LEARNERSHIP:
                # Create/Update provisional learnership enrollment in the specialized learnerships app
                # This tracks the academic evidence review process.
                # P1: Provisional Enrollment created (Valid for 7 Working Days)
                from datetime import timedelta
                expiry_days = getattr(settings, 'LEARNERSHIP_PROVISIONAL_EXPIRY_DAYS', 7)
                expiry_date = timezone.now() + timedelta(days=expiry_days)

                from apps.learnerships.models import LearnershipEnrollment as AppLearnershipEnrollment
                learnership_enrollment, created = AppLearnershipEnrollment.objects.get_or_create(
                    user=user,
                    programme=item,
                    defaults={
                        'status': 'provisional',
                        'enrollment_type': 'individual' if not enrollment.company else 'company',
                        'company_name': enrollment.company.name if enrollment.company else '',
                        'number_of_learners': 1,
                        'expiry_date': expiry_date
                    }
                )
                
                if not created:
                    learnership_enrollment.status = 'provisional'
                    learnership_enrollment.expiry_date = expiry_date
                    learnership_enrollment.save()
                
                logger.info(f"Learnership provisional enrollment synced for {user.email} (Expires: {expiry_date})")
                
        except Exception as e:
            logger.error(f"Error during training provisioning for {enrollment.enrollment_code}: {e}", exc_info=True)

    def _send_enrollment_notifications(self, enrollment: Enrollment):
        """Trigger confirmation notifications via NotificationService"""
        try:
            from apps.notifications.services import NotificationService
            NotificationService.send_enrollment_notifications(
                enrollment_id=enrollment.id,
                success=True
            )
        except Exception as e:
            logger.error(f"Failed to send enrollment notifications: {e}")
    
    def _send_payment_confirmation(self, transaction: PaymentTransaction):
        """Send payment confirmation email"""
        from django.core.mail import send_mail
        
        try:
            # Determine best email recipient
            recipient_email = transaction.individual_email or \
                             transaction.company_email or \
                             transaction.user.email
            
            recipient_name = transaction.individual_name or \
                            transaction.company_name or \
                            transaction.user.get_full_name() or \
                            "Learner"

            subject = f"Payment Successful: {transaction.description or 'Enrollment'} - Hosi Academy"
            message = f"""
            Dear {recipient_name},
            
            Your payment for enrollment has been successful.
            
            Program: {transaction.description}
            Amount: {transaction.amount} {transaction.currency}
            Reference: {transaction.provider_reference}
            Status: Confirmed
            
            You can now access your program through the Student Portal.
            
            Best regards,
            Hosi Academy Team
            """
            
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [recipient_email],
                fail_silently=True,
            )
            
        except Exception as e:
            logger.error(f"Failed to send confirmation email: {str(e)}")

    def _send_payment_failure_notification(self, transaction: PaymentTransaction):
        """Send payment failure notification email"""
        from django.core.mail import send_mail
        
        try:
            # Determine best email recipient
            recipient_email = transaction.individual_email or \
                             transaction.company_email or \
                             transaction.user.email
            
            recipient_name = transaction.individual_name or \
                            transaction.company_name or \
                            transaction.user.get_full_name() or \
                            "Learner"

            subject = f"PAYMENT FAILED: {transaction.description or 'Enrollment'} - Hosi Academy"
            message = f"""
            Dear {recipient_name},
            
            We are writing to inform you that your payment for enrollment was not successful.
            
            Program: {transaction.description}
            Amount: {transaction.amount} {transaction.currency}
            Reference: {transaction.provider_reference}
            Status: Failed
            
            Common reasons for failure include:
            - Insufficient funds
            - Transaction limits exceeded
            - Incorrect payment details
            - Network issues with the payment provider
            
            Please try again or contact your bank for more information.
            
            Best regards,
            Hosi Academy Team
            """
            
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [recipient_email],
                fail_silently=True,
            )
            
            logger.info(f"Payment failure email sent to {recipient_email}")
            
        except Exception as e:
            # Send real-time failure notification
            try:
                SocketService.notify_payment_status(transaction.user.id, 'failed', {
                    'reference': transaction.provider_reference,
                    'reason': transaction.metadata.get('failure_reason', 'Transaction failed')
                })
            except: pass
            logger.error(f"Failed to send failure email: {str(e)}")
    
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