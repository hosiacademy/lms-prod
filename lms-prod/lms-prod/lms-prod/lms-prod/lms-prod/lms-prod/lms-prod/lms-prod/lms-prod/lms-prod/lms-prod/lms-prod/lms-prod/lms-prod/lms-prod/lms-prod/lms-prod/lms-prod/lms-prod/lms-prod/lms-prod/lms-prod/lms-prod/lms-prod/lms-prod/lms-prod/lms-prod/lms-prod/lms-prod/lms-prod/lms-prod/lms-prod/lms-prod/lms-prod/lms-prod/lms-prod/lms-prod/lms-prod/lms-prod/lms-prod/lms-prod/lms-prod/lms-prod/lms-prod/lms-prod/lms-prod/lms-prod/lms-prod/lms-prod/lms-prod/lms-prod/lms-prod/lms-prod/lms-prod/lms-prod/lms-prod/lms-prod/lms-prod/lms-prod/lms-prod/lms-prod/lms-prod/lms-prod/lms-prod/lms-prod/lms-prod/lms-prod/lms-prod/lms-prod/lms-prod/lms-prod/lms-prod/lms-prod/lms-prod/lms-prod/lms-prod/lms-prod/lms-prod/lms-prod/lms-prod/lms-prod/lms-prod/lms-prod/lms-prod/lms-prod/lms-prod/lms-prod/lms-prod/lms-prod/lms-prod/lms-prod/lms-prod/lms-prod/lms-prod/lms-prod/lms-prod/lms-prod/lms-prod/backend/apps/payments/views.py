# apps/payments/views.py
"""
Payment API views for all payment provider integrations.
Handles payment initiation, verification, webhooks, and refunds.
"""

import logging
import json
from rest_framework import views, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db import transaction as db_transaction
from django.shortcuts import get_object_or_404

from .models import (
    PaymentTransaction, Order, Enrollment, EnrollmentStatus, EnrollmentType,
    PaymentStatus, PaymentWebhookLog, PaymentProvider
)
from .services.payment_service import PaymentService
from .adapters import PaymentError, SignatureVerificationError

logger = logging.getLogger(__name__)


class AvailableProvidersView(views.APIView):
    """
    GET /api/payments/providers/

    Get available payment providers for a country.
    Query params:
        - country: Country code (required)
        - amount: Payment amount (optional)
        - currency: Currency code (optional)
    """
    permission_classes = [AllowAny]

    def get(self, request):
        country = request.query_params.get('country')
        amount = request.query_params.get('amount')
        currency = request.query_params.get('currency')

        if not country:
            return Response({
                'error': 'Country code is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            payment_service = PaymentService()
            providers = payment_service.get_available_providers(
                country=country,
                amount=float(amount) if amount else None,
                currency=currency
            )

            return Response({
                'country': country,
                'providers': providers,
                'count': len(providers)
            })

        except Exception as e:
            logger.error(f"Error getting providers: {str(e)}")
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class InitiatePaymentView(views.APIView):
    """
    POST /api/payments/initiate/

    Initiate payment with a provider.
    Body:
        - order_id: Order tracking ID (required)
        - provider_code: Payment provider code (required)
        - payment_method: Payment method (optional: card, mobile_money, etc.)
        - phone_number: Phone number for mobile money (optional)
        - redirect_url: URL to redirect after payment (optional)
        - metadata: Additional metadata (optional)
    """
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            order_id = request.data.get('order_id')
            provider_code = request.data.get('provider_code')
            payment_method = request.data.get('payment_method', 'card')
            phone_number = request.data.get('phone_number')
            redirect_url = request.data.get('redirect_url')
            metadata = request.data.get('metadata', {})

            # === GUEST USER HANDLING ===
            user = request.user
            if not user.is_authenticated:
                # Check for user details in metadata
                individual_details = metadata.get('individual_details')
                corporate_details = metadata.get('corporate_details')
                
                email = None
                if individual_details:
                    email = individual_details.get('email')
                elif corporate_details:
                    email = corporate_details.get('contact_email')
                
                if email:
                    from django.contrib.auth import get_user_model
                    User = get_user_model()
                    try:
                        user = User.objects.get(email=email)
                    except User.DoesNotExist:
                        # Create provisional user
                        username = email.split('@')[0]
                        # Ensure username uniqueness
                        base_username = username
                        counter = 1
                        while User.objects.filter(username=username).exists():
                            username = f"{base_username}{counter}"
                            counter += 1
                            
                        user = User.objects.create_user(username=username, email=email)
                        if individual_details and 'full_name' in individual_details:
                             names = individual_details['full_name'].split(' ', 1)
                             user.first_name = names[0]
                             if len(names) > 1:
                                 user.last_name = names[1]
                        user.save()
                else:
                    return Response({
                        'error': 'Authentication credentials were not provided and no guest email found.'
                    }, status=status.HTTP_401_UNAUTHORIZED)

            # === ORDER CREATION (If order_id is missing) ===
            if not order_id:
                # Frontend might be sending initiation data without creating order first
                program_id = request.data.get('program_id')
                amount = request.data.get('amount')
                currency = request.data.get('currency', 'USD')
                
                if program_id and amount:
                    # Create Order on the fly
                    import uuid
                    tracking_id = f"ORD-{uuid.uuid4().hex[:12].upper()}"
                    
                    # Try to create Enrollment key metadata
                    enrollment_metadata = {
                        'enrollment_type': metadata.get('enrollment_type', 'masterclass'),
                        'program_id': program_id,
                        **metadata
                    }
                    
                    order = Order.objects.create(
                        user=user,
                        tracking=tracking_id,
                        amount=amount,
                        currency=currency,
                        status='pending',
                        metadata=enrollment_metadata
                    )
                    order_id = order.tracking
                else:
                    return Response({
                        'error': 'order_id is required'
                    }, status=status.HTTP_400_BAD_REQUEST)
            else:
                # Get existing order
                try:
                    order = Order.objects.get(tracking=order_id, user=user)
                except Order.DoesNotExist:
                    return Response({
                        'error': 'Order not found'
                    }, status=status.HTTP_404_NOT_FOUND)

            # Check if order already paid
            if order.status == 'completed':
                return Response({
                    'error': 'Order already paid',
                    'order_id': order.tracking
                }, status=status.HTTP_400_BAD_REQUEST)

            # Get country from order metadata or user profile
            country = order.metadata.get('country') or getattr(user, 'country', 'KE')

            # Get enrollment info from order or request
            enrollment_type = metadata.get('enrollment_type') or order.metadata.get('enrollment_type', 'masterclass')
            is_corporate = metadata.get('is_corporate') or order.metadata.get('is_corporate', False)
            corporate_details = metadata.get('corporate_details') or order.metadata.get('corporate_details')
            individual_details = metadata.get('individual_details') or order.metadata.get('individual_details')

            # Initiate payment
            payment_service = PaymentService()

            result = payment_service.initiate_payment(
                user=user,
                amount=float(order.amount),
                currency=order.currency,
                country=country,
                provider_code=provider_code,
                description=f"Payment for order {order.tracking}",
                enrollment_type=enrollment_type,
                is_corporate=is_corporate,
                corporate_details=corporate_details,
                individual_details=individual_details,
                metadata={
                    **metadata,
                    'order_id': order.id,
                    'order_tracking': order.tracking,
                    'enrollment_type': enrollment_type,
                },
                payment_method=payment_method,
                phone_number=phone_number,
                redirect_url=redirect_url,
                ip_address=self._get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
            )

            transaction = result['transaction']

            # Update order with payment transaction
            order.payment_method = provider_code
            order.metadata['payment_transaction_id'] = str(transaction.id)
            order.status = 'processing'
            order.save()

            logger.info(
                f"Payment initiated for order {order.tracking}",
                extra={
                    'order_id': str(order.id),
                    'transaction_id': str(transaction.id),
                    'provider': provider_code,
                    'amount': float(order.amount),
                }
            )

            return Response({
                'transaction_id': str(transaction.id),
                'provider_reference': transaction.provider_reference,
                'checkout_url': result.get('checkout_url'),
                'requires_redirect': result.get('requires_redirect', False),
                'requires_stk_push': result.get('requires_stk_push', False),
                'status': transaction.status,
                'amount': float(transaction.amount),
                'currency': transaction.currency,
                'provider': transaction.provider,
                'additional_data': result.get('additional_data', {}),
            }, status=status.HTTP_201_CREATED)

        except PaymentError as e:
            logger.error(f"Payment initiation failed: {str(e)}")
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            logger.error(f"Unexpected error initiating payment: {str(e)}", exc_info=True)
            return Response({
                'error': 'Payment initiation failed. Please try again.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class VerifyPaymentView(views.APIView):
    """
    GET /api/payments/verify/{transaction_id}/

    Verify payment status with provider.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, transaction_id):
        try:
            # Verify user owns this transaction
            transaction = get_object_or_404(
                PaymentTransaction,
                id=transaction_id,
                user=request.user
            )

            payment_service = PaymentService()
            result = payment_service.verify_payment(str(transaction.id))

            transaction = result['transaction']

            return Response({
                'transaction_id': str(transaction.id),
                'provider_reference': transaction.provider_reference,
                'status': transaction.status,
                'amount': float(transaction.amount),
                'currency': transaction.currency,
                'provider': transaction.provider,
                'completed_at': transaction.completed_at,
                'verified_at': result['verified_at'],
                'provider_data': result.get('provider_data', {}),
            })

        except PaymentError as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            logger.error(f"Payment verification failed: {str(e)}", exc_info=True)
            return Response({
                'error': 'Payment verification failed'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PaymentCallbackView(views.APIView):
    """
    GET /api/payments/callback/{transaction_id}/

    Handle redirect callback after payment (user returns from payment gateway).
    """
    permission_classes = [AllowAny]

    def get(self, request, transaction_id):
        try:
            transaction = get_object_or_404(PaymentTransaction, id=transaction_id)

            # Get query parameters from provider
            provider_status = request.query_params.get('status')
            provider_reference = request.query_params.get('reference') or request.query_params.get('tx_ref')

            # Verify payment with provider
            payment_service = PaymentService()
            result = payment_service.verify_payment(str(transaction.id))

            transaction = result['transaction']

            # Determine redirect URL based on status
            if transaction.status == PaymentStatus.SUCCESSFUL:
                redirect_url = f"/payment/success?transaction={transaction.id}"
            elif transaction.status == PaymentStatus.FAILED:
                redirect_url = f"/payment/failed?transaction={transaction.id}"
            elif transaction.status == PaymentStatus.CANCELLED:
                redirect_url = f"/payment/cancelled?transaction={transaction.id}"
            else:
                redirect_url = f"/payment/pending?transaction={transaction.id}"

            # Return JSON with redirect info for frontend
            return Response({
                'transaction_id': str(transaction.id),
                'status': transaction.status,
                'redirect_url': redirect_url,
                'message': self._get_status_message(transaction.status),
            })

        except Exception as e:
            logger.error(f"Payment callback handling failed: {str(e)}", exc_info=True)
            return Response({
                'error': 'Payment callback handling failed',
                'redirect_url': '/payment/error'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _get_status_message(self, status):
        """Get user-friendly status message"""
        messages = {
            PaymentStatus.SUCCESSFUL: 'Payment completed successfully!',
            PaymentStatus.FAILED: 'Payment failed. Please try again.',
            PaymentStatus.CANCELLED: 'Payment was cancelled.',
            PaymentStatus.PENDING: 'Payment is being processed. Please wait.',
        }
        return messages.get(status, 'Payment status unknown')


class RefundPaymentView(views.APIView):
    """
    POST /api/payments/refund/{transaction_id}/

    Process refund for a transaction (admin only).
    Body:
        - amount: Refund amount (optional, defaults to full amount)
        - reason: Refund reason (required)
    """
    permission_classes = [IsAdminUser]

    def post(self, request, transaction_id):
        try:
            amount = request.data.get('amount')
            reason = request.data.get('reason')

            if not reason:
                return Response({
                    'error': 'Refund reason is required'
                }, status=status.HTTP_400_BAD_REQUEST)

            payment_service = PaymentService()
            result = payment_service.refund_payment(
                transaction_id=str(transaction_id),
                amount=float(amount) if amount else None,
                reason=reason
            )

            refund = result['refund']
            transaction = result['transaction']

            return Response({
                'refund_id': str(refund.id),
                'refund_reference': refund.refund_reference,
                'original_transaction_id': str(transaction.id),
                'refund_amount': float(refund.refund_amount),
                'status': refund.status,
                'message': 'Refund processed successfully'
            })

        except PaymentError as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            logger.error(f"Refund failed: {str(e)}", exc_info=True)
            return Response({
                'error': 'Refund processing failed'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def provider_webhook(request, provider_code):
    """
    POST /api/payments/webhooks/{provider_code}/

    Handle webhook from payment provider.
    """
    try:
        # Log webhook receipt
        logger.info(f"Webhook received from {provider_code}")

        # Get raw body and headers
        body = request.body
        headers = dict(request.META)

        # Parse JSON payload
        try:
            payload = json.loads(body.decode('utf-8'))
        except json.JSONDecodeError:
            payload = request.POST.dict()

        # Create webhook log
        webhook_log = PaymentWebhookLog.objects.create(
            provider=provider_code,
            event_type=payload.get('event') or payload.get('type') or 'unknown',
            payload=payload,
            headers={k: v for k, v in headers.items() if k.startswith('HTTP_')},
            raw_body=body.decode('utf-8', errors='ignore'),
            processed=False,
        )

        try:
            # Process webhook
            payment_service = PaymentService()
            transaction = payment_service.handle_webhook(
                provider_code=provider_code,
                payload=payload,
                headers=headers
            )

            # Update webhook log
            webhook_log.processed = True
            webhook_log.transaction = transaction
            webhook_log.save()

            # If payment successful, log it (provisioning handled in handle_webhook -> _handle_successful_payment)
            if transaction.status == PaymentStatus.SUCCESSFUL:
                 logger.info(f"Payment successful for transaction {transaction.id}, provisioning via Service completed.")

            logger.info(
                f"Webhook processed successfully: {provider_code}",
                extra={
                    'webhook_id': str(webhook_log.id),
                    'transaction_id': str(transaction.id) if transaction else None,
                    'provider': provider_code,
                }
            )

            # Return success response in format expected by provider
            return Response({
                'status': 'success',
                'message': 'Webhook processed'
            }, status=status.HTTP_200_OK)

        except SignatureVerificationError as e:
            webhook_log.signature_valid = False
            webhook_log.processing_error = str(e)
            webhook_log.save()

            logger.warning(f"Webhook signature verification failed: {provider_code}")
            return Response({
                'error': 'Invalid signature'
            }, status=status.HTTP_401_UNAUTHORIZED)

        except PaymentError as e:
            webhook_log.processing_error = str(e)
            webhook_log.save()

            logger.error(f"Webhook processing failed: {str(e)}")
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

    except Exception as e:
        logger.error(f"Webhook handling failed: {str(e)}", exc_info=True)
        return Response({
            'error': 'Webhook handling failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def country_webhook(request, provider_code, country_code):
    """
    POST /api/payments/webhooks/{provider_code}/{country_code}/

    Handle country-specific webhook from payment provider.
    """
    # Delegate to main webhook handler
    return provider_webhook(request, provider_code)

