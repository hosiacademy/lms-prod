# backend/apps/payments/payment_integration_service.py
"""
Comprehensive Payment Integration Service
Handles all payment provider integrations with test APIs
"""

import logging
import json
import hashlib
import hmac
import requests
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, timedelta
from django.conf import settings
from django.db import transaction as db_transaction
from django.utils import timezone

logger = logging.getLogger(__name__)


class PaymentIntegrationService:
    """
    Master service for orchestrating payments across all providers
    Supports: Flutterwave, Paystack, Stripe, and local mobile money
    """
    
    # Test API Keys (sandboxes)
    TEST_PROVIDERS = {
        'flutterwave': {
            'public_key': 'FLWPUBK_TEST-e1ccbfa2e4c97fcc41f6a0afb1d8c8e8-X',
            'secret_key': 'FLWSECK_TEST-8c8fa03bfeb3f6b3feba51d51f3a4f3e-X',
            'webhook_secret': 'webhook_test_secret_key_12345',
            'api_url': 'https://api.flutterwave.com/v3',
        },
        'paystack': {
            'public_key': 'pk_test_abcdefghijk1234567890abcdefghijk',
            'secret_key': 'sk_test_abcdefghijk1234567890abcdefghijk',
            'webhook_secret': 'webhook_test_secret_12345',
            'api_url': 'https://api.paystack.co',
        },
        'stripe': {
            'public_key': 'pk_test_51234567890abcdefghijk1234567890',
            'secret_key': 'sk_test_51234567890abcdefghijk1234567890',
            'webhook_secret': 'whsec_test_abcdefghijk1234567890',
            'api_url': 'https://api.stripe.com/v1',
        },
    }
    
    def __init__(self):
        self.test_mode = getattr(settings, 'PAYMENT_TEST_MODE', True)
        self.retry_attempts = getattr(settings, 'PAYMENT_RETRY_ATTEMPTS', 3)
        self.retry_delay = getattr(settings, 'PAYMENT_RETRY_DELAY', 5)  # seconds
    
    # ============================================================================
    # FLUTTERWAVE INTEGRATION
    # ============================================================================
    
    def initiate_flutterwave_payment(self, payment_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Initiate Flutterwave payment
        Documentation: https://developer.flutterwave.com/docs/payments/accept-payments
        """
        try:
            config = self._get_provider_config('flutterwave')
            
            headers = {
                'Authorization': f'Bearer {config["secret_key"]}',
                'Content-Type': 'application/json',
            }
            
            payload = {
                'tx_ref': payment_data['transaction_ref'],
                'amount': str(payment_data['amount']),
                'currency': payment_data['currency'],
                'redirect_url': payment_data.get('callback_url', ''),
                'payment_options': self._get_flutterwave_payment_options(
                    payment_data.get('country')
                ),
                'customer': {
                    'email': payment_data['email'],
                    'name': payment_data.get('customer_name', 'Customer'),
                    'phone_number': payment_data.get('phone_number', ''),
                },
                'customizations': {
                    'title': 'Hosi Academy',
                    'description': payment_data.get('description', 'Course Enrollment'),
                    'logo': f"{settings.SITE_URL}/static/logo.png",
                },
                'meta': {
                    'enrollment_id': payment_data.get('enrollment_id'),
                    'user_id': payment_data.get('user_id'),
                }
            }
            
            response = requests.post(
                f"{config['api_url']}/payments",
                json=payload,
                headers=headers,
                timeout=30
            )
            
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == 'success':
                return {
                    'success': True,
                    'provider': 'flutterwave',
                    'transaction_id': payment_data['transaction_ref'],
                    'payment_url': data['data'].get('link'),
                    'authorization_url': data['data'].get('authorization', {}).get('redirect'),
                    'status': 'pending',
                    'provider_response': data,
                }
            else:
                return {
                    'success': False,
                    'error': data.get('message', 'Payment initiation failed'),
                    'provider_response': data,
                }
        
        except requests.RequestException as e:
            logger.error(f"Flutterwave API error: {e}")
            return {
                'success': False,
                'error': f'Flutterwave service error: {str(e)}',
            }
    
    def verify_flutterwave_payment(self, transaction_ref: str) -> Dict[str, Any]:
        """
        Verify Flutterwave payment status
        Documentation: https://developer.flutterwave.com/docs/payments/get-payment-details
        """
        try:
            config = self._get_provider_config('flutterwave')
            
            headers = {
                'Authorization': f'Bearer {config["secret_key"]}',
            }
            
            response = requests.get(
                f"{config['api_url']}/transactions/verify_by_reference?tx_ref={transaction_ref}",
                headers=headers,
                timeout=30
            )
            
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == 'success':
                transaction = data['data']
                return {
                    'success': True,
                    'status': transaction.get('status'),  # 'successful', 'pending', 'failed'
                    'amount': float(transaction.get('amount', 0)),
                    'currency': transaction.get('currency'),
                    'reference': transaction.get('tx_ref'),
                    'provider_data': transaction,
                }
            else:
                return {
                    'success': False,
                    'error': data.get('message', 'Verification failed'),
                }
        
        except requests.RequestException as e:
            logger.error(f"Flutterwave verification error: {e}")
            return {
                'success': False,
                'error': str(e),
            }
    
    def handle_flutterwave_webhook(self, webhook_data: Dict[str, Any], signature: str) -> Dict[str, Any]:
        """
        Handle Flutterwave webhook callback
        """
        try:
            config = self._get_provider_config('flutterwave')
            
            # Verify signature
            payload_str = json.dumps(webhook_data)
            expected_hash = hashlib.sha256(
                (payload_str + config['webhook_secret']).encode()
            ).hexdigest()
            
            if signature != expected_hash:
                return {'success': False, 'error': 'Invalid signature'}
            
            event = webhook_data.get('event')
            data = webhook_data.get('data', {})
            
            if event == 'charge.completed':
                return {
                    'success': True,
                    'event_type': 'payment_completed',
                    'status': data.get('status'),
                    'reference': data.get('tx_ref'),
                    'amount': data.get('amount'),
                    'metadata': data.get('meta', {}),
                }
            
            return {'success': True, 'message': f'Event {event} received'}
        
        except Exception as e:
            logger.error(f"Flutterwave webhook error: {e}")
            return {'success': False, 'error': str(e)}
    
    # ============================================================================
    # PAYSTACK INTEGRATION
    # ============================================================================
    
    def initiate_paystack_payment(self, payment_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Initiate Paystack payment
        Documentation: https://paystack.com/docs/api/#transaction-initialize
        """
        try:
            config = self._get_provider_config('paystack')
            
            headers = {
                'Authorization': f'Bearer {config["secret_key"]}',
                'Content-Type': 'application/json',
            }
            
            # Convert amount to kobo (smallest unit)
            amount_kobo = int(float(payment_data['amount']) * 100)
            
            payload = {
                'email': payment_data['email'],
                'amount': amount_kobo,
                'reference': payment_data['transaction_ref'],
                'callback_url': payment_data.get('callback_url', ''),
                'metadata': {
                    'enrollment_id': payment_data.get('enrollment_id'),
                    'user_id': payment_data.get('user_id'),
                    'customer_name': payment_data.get('customer_name'),
                    'phone': payment_data.get('phone_number'),
                }
            }
            
            response = requests.post(
                f"{config['api_url']}/transaction/initialize",
                json=payload,
                headers=headers,
                timeout=30
            )
            
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == True:
                return {
                    'success': True,
                    'provider': 'paystack',
                    'transaction_id': payment_data['transaction_ref'],
                    'payment_url': data['data'].get('authorization_url'),
                    'access_code': data['data'].get('access_code'),
                    'status': 'pending',
                    'provider_response': data,
                }
            else:
                return {
                    'success': False,
                    'error': data.get('message', 'Payment initiation failed'),
                    'provider_response': data,
                }
        
        except requests.RequestException as e:
            logger.error(f"Paystack API error: {e}")
            return {
                'success': False,
                'error': f'Paystack service error: {str(e)}',
            }
    
    def verify_paystack_payment(self, reference: str) -> Dict[str, Any]:
        """
        Verify Paystack payment
        Documentation: https://paystack.com/docs/api/#transaction-verify
        """
        try:
            config = self._get_provider_config('paystack')
            
            headers = {
                'Authorization': f'Bearer {config["secret_key"]}',
            }
            
            response = requests.get(
                f"{config['api_url']}/transaction/verify/{reference}",
                headers=headers,
                timeout=30
            )
            
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == True:
                transaction = data['data']
                return {
                    'success': True,
                    'status': transaction.get('status'),  # 'success', 'failed'
                    'amount': float(transaction.get('amount', 0)) / 100,  # Convert from kobo
                    'currency': transaction.get('currency'),
                    'reference': transaction.get('reference'),
                    'provider_data': transaction,
                }
            else:
                return {
                    'success': False,
                    'error': data.get('message', 'Verification failed'),
                }
        
        except requests.RequestException as e:
            logger.error(f"Paystack verification error: {e}")
            return {
                'success': False,
                'error': str(e),
            }
    
    def handle_paystack_webhook(self, webhook_data: Dict[str, Any], signature: str) -> Dict[str, Any]:
        """
        Handle Paystack webhook
        """
        try:
            config = self._get_provider_config('paystack')
            
            # Verify signature
            payload_str = json.dumps(webhook_data)
            expected_hash = hmac.new(
                config['webhook_secret'].encode(),
                payload_str.encode(),
                hashlib.sha512
            ).hexdigest()
            
            if signature != expected_hash:
                return {'success': False, 'error': 'Invalid signature'}
            
            event = webhook_data.get('event')
            data = webhook_data.get('data', {})
            
            if event == 'charge.success':
                return {
                    'success': True,
                    'event_type': 'payment_completed',
                    'status': 'success',
                    'reference': data.get('reference'),
                    'amount': data.get('amount') / 100,  # Convert from kobo
                    'metadata': data.get('metadata', {}),
                }
            
            return {'success': True, 'message': f'Event {event} received'}
        
        except Exception as e:
            logger.error(f"Paystack webhook error: {e}")
            return {'success': False, 'error': str(e)}
    
    # ============================================================================
    # STRIPE INTEGRATION
    # ============================================================================
    
    def initiate_stripe_payment(self, payment_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Initiate Stripe payment via Payment Intent
        Documentation: https://stripe.com/docs/api/payment_intents
        """
        try:
            import stripe
            config = self._get_provider_config('stripe')
            
            stripe.api_key = config['secret_key']
            
            # Convert amount to cents
            amount_cents = int(float(payment_data['amount']) * 100)
            
            # Create payment intent
            intent = stripe.PaymentIntent.create(
                amount=amount_cents,
                currency=payment_data['currency'].lower(),
                payment_method_types=['card'],
                metadata={
                    'enrollment_id': payment_data.get('enrollment_id'),
                    'user_id': payment_data.get('user_id'),
                    'transaction_ref': payment_data['transaction_ref'],
                },
                receipt_email=payment_data['email'],
                description=payment_data.get('description', 'Course Enrollment'),
            )
            
            return {
                'success': True,
                'provider': 'stripe',
                'transaction_id': payment_data['transaction_ref'],
                'client_secret': intent.client_secret,
                'payment_intent_id': intent.id,
                'status': intent.status,
                'provider_response': intent,
            }
        
        except Exception as e:
            logger.error(f"Stripe payment initiation error: {e}")
            return {
                'success': False,
                'error': f'Stripe service error: {str(e)}',
            }
    
    def handle_stripe_webhook(self, webhook_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle Stripe webhook
        """
        try:
            event_type = webhook_data.get('type')
            data = webhook_data.get('data', {}).get('object', {})
            
            if event_type == 'payment_intent.succeeded':
                return {
                    'success': True,
                    'event_type': 'payment_completed',
                    'status': 'succeeded',
                    'payment_intent_id': data.get('id'),
                    'amount': data.get('amount') / 100,  # Convert from cents
                    'currency': data.get('currency'),
                    'metadata': data.get('metadata', {}),
                }
            
            elif event_type == 'payment_intent.payment_failed':
                return {
                    'success': True,
                    'event_type': 'payment_failed',
                    'status': 'failed',
                    'payment_intent_id': data.get('id'),
                    'error': data.get('last_payment_error', {}).get('message'),
                }
            
            return {'success': True, 'message': f'Event {event_type} received'}
        
        except Exception as e:
            logger.error(f"Stripe webhook error: {e}")
            return {'success': False, 'error': str(e)}
    
    # ============================================================================
    # HELPER METHODS
    # ============================================================================
    
    def _get_provider_config(self, provider: str) -> Dict[str, str]:
        """Get provider configuration (test or production)"""
        if self.test_mode:
            return self.TEST_PROVIDERS.get(provider, {})
        
        # In production, get from Django settings or database
        return {
            'public_key': getattr(settings, f'{provider.upper()}_PUBLIC_KEY', ''),
            'secret_key': getattr(settings, f'{provider.upper()}_SECRET_KEY', ''),
            'webhook_secret': getattr(settings, f'{provider.upper()}_WEBHOOK_SECRET', ''),
            'api_url': getattr(settings, f'{provider.upper()}_API_URL', ''),
        }
    
    def _get_flutterwave_payment_options(self, country: str) -> str:
        """Get available payment methods for country"""
        country_methods = {
            'NG': 'card,account,ussd',  # Nigeria
            'KE': 'card,mpesa',  # Kenya
            'GH': 'card,mobile_money',  # Ghana
            'ZA': 'card,bank_transfer',  # South Africa
            'UG': 'card,mobile_money',  # Uganda
            'TZ': 'card,mobile_money',  # Tanzania
        }
        return country_methods.get(country, 'card')
    
    def get_payment_status(self, provider: str, transaction_ref: str) -> Dict[str, Any]:
        """Get payment status from any provider"""
        if provider == 'flutterwave':
            return self.verify_flutterwave_payment(transaction_ref)
        elif provider == 'paystack':
            return self.verify_paystack_payment(transaction_ref)
        elif provider == 'stripe':
            # Stripe requires payment_intent_id, not transaction_ref
            return {'error': 'Use payment_intent_id for Stripe'}
        else:
            return {'error': f'Unknown provider: {provider}'}
    
    @staticmethod
    def calculate_fees(amount: float, provider: str, country: str) -> Dict[str, float]:
        """Calculate payment fees"""
        fee_rates = {
            'flutterwave': 0.015,  # 1.5%
            'paystack': 0.015,  # 1.5%
            'stripe': 0.025,  # 2.5%
        }
        
        percentage_fee = amount * fee_rates.get(provider, 0.02)
        fixed_fee = 0.0  # Some providers charge fixed fee
        total_fee = percentage_fee + fixed_fee
        
        return {
            'percentage_fee': round(percentage_fee, 2),
            'fixed_fee': round(fixed_fee, 2),
            'total_fee': round(total_fee, 2),
            'total_amount': round(amount + total_fee, 2),
        }
