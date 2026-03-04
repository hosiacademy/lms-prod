"""
SMS Service for Payment Notifications
Uses Twilio for SMS delivery
"""
import logging
from typing import Dict, Optional
from django.conf import settings
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

logger = logging.getLogger(__name__)


class TwilioSMSService:
    """Twilio SMS service for payment notifications"""

    def __init__(self):
        """Initialize Twilio client"""
        self.account_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', None)
        self.auth_token = getattr(settings, 'TWILIO_AUTH_TOKEN', None)
        self.from_number = getattr(settings, 'TWILIO_PHONE_NUMBER', None)

        if self.account_sid and self.auth_token:
            try:
                self.client = Client(self.account_sid, self.auth_token)
                self.enabled = True
            except Exception as e:
                logger.error(f"Failed to initialize Twilio client: {str(e)}")
                self.enabled = False
        else:
            self.enabled = False
            logger.warning("Twilio credentials not configured - SMS disabled")

    def send_sms(self, to_number: str, message: str) -> Dict:
        """
        Send SMS via Twilio

        Args:
            to_number: Recipient phone number (E.164 format: +27123456789)
            message: SMS message content

        Returns:
            dict: {'success': bool, 'message_sid': str, 'error': str}
        """
        if not self.enabled:
            logger.warning("SMS service disabled - skipping SMS")
            return {
                'success': False,
                'error': 'SMS service not configured',
                'message_sid': None
            }

        if not to_number:
            return {
                'success': False,
                'error': 'No phone number provided',
                'message_sid': None
            }

        # Ensure phone number is in E.164 format
        if not to_number.startswith('+'):
            logger.warning(f"Phone number {to_number} missing country code")
            return {
                'success': False,
                'error': 'Phone number must include country code (e.g., +27)',
                'message_sid': None
            }

        try:
            # Send SMS
            message_obj = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to_number
            )

            logger.info(
                f"SMS sent successfully to {to_number}",
                extra={
                    'message_sid': message_obj.sid,
                    'to_number': to_number,
                    'status': message_obj.status
                }
            )

            return {
                'success': True,
                'message_sid': message_obj.sid,
                'status': message_obj.status,
                'error': None
            }

        except TwilioRestException as e:
            logger.error(
                f"Twilio API error sending SMS to {to_number}: {str(e)}",
                extra={
                    'error_code': e.code,
                    'error_message': e.msg,
                    'to_number': to_number
                }
            )
            return {
                'success': False,
                'error': f"Twilio error: {e.msg}",
                'message_sid': None
            }

        except Exception as e:
            logger.error(f"Unexpected error sending SMS: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'message_sid': None
            }

    def send_whatsapp(self, to_number: str, message: str) -> Dict:
        """
        Send WhatsApp message via Twilio

        Args:
            to_number: Recipient phone number (E.164 format: +27123456789)
            message: WhatsApp message content

        Returns:
            dict: {'success': bool, 'message_sid': str, 'error': str}
        """
        if not self.enabled:
            return {
                'success': False,
                'error': 'WhatsApp service not configured',
                'message_sid': None
            }

        whatsapp_number = getattr(settings, 'TWILIO_WHATSAPP_NUMBER', None)
        if not whatsapp_number:
            return {
                'success': False,
                'error': 'WhatsApp number not configured',
                'message_sid': None
            }

        try:
            # Send WhatsApp message
            message_obj = self.client.messages.create(
                body=message,
                from_=whatsapp_number,
                to=f"whatsapp:{to_number}"
            )

            logger.info(f"WhatsApp sent successfully to {to_number}")

            return {
                'success': True,
                'message_sid': message_obj.sid,
                'status': message_obj.status,
                'error': None
            }

        except Exception as e:
            logger.error(f"Error sending WhatsApp: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'message_sid': None
            }


class SMSTemplateService:
    """Generate SMS message templates for payments"""

    @staticmethod
    def payment_success(
        amount: float,
        currency: str,
        reference: str,
        description: Optional[str] = None
    ) -> str:
        """
        Generate payment success SMS message

        Args:
            amount: Payment amount
            currency: Currency code (ZAR, USD, etc.)
            reference: Transaction reference number
            description: Optional payment description

        Returns:
            str: Formatted SMS message (max 160 chars for standard SMS)
        """
        # Get currency symbol
        currency_symbols = {
            'ZAR': 'R',
            'USD': '$',
            'EUR': '€',
            'GBP': '£',
            'NGN': '₦',
            'KES': 'KSh',
            'GHS': 'GH₵',
            'ZMW': 'ZK',
            'ZWL': 'Z$',
            'UGX': 'USh',
        }
        symbol = currency_symbols.get(currency, currency)

        # Format amount with currency
        amount_str = f"{symbol}{amount:,.2f}"

        # Build message (keep under 160 chars for single SMS)
        if description:
            message = (
                f"✅ Payment Confirmed!\n"
                f"Amount: {amount_str}\n"
                f"Course: {description[:30]}\n"
                f"Ref: {reference[:15]}\n"
                f"- Hosi Academy"
            )
        else:
            message = (
                f"✅ Payment Confirmed!\n"
                f"Amount: {amount_str}\n"
                f"Reference: {reference}\n"
                f"Thank you!\n"
                f"- Hosi Academy"
            )

        return message

    @staticmethod
    def payment_failed(
        amount: float,
        currency: str,
        reason: Optional[str] = None
    ) -> str:
        """Generate payment failure SMS"""
        currency_symbols = {
            'ZAR': 'R',
            'USD': '$',
            'NGN': '₦',
            'KES': 'KSh',
        }
        symbol = currency_symbols.get(currency, currency)
        amount_str = f"{symbol}{amount:,.2f}"

        if reason:
            message = (
                f"❌ Payment Failed\n"
                f"Amount: {amount_str}\n"
                f"Reason: {reason[:40]}\n"
                f"Please try again\n"
                f"- Hosi Academy"
            )
        else:
            message = (
                f"❌ Payment Failed\n"
                f"Amount: {amount_str}\n"
                f"Please try again or contact support\n"
                f"- Hosi Academy"
            )

        return message

    @staticmethod
    def payment_pending(amount: float, currency: str, reference: str) -> str:
        """Generate payment pending SMS"""
        currency_symbols = {'ZAR': 'R', 'USD': '$', 'NGN': '₦', 'KES': 'KSh'}
        symbol = currency_symbols.get(currency, currency)
        amount_str = f"{symbol}{amount:,.2f}"

        message = (
            f"⏳ Payment Processing\n"
            f"Amount: {amount_str}\n"
            f"Ref: {reference[:15]}\n"
            f"We'll notify you when confirmed\n"
            f"- Hosi Academy"
        )

        return message

    @staticmethod
    def refund_success(amount: float, currency: str, reference: str) -> str:
        """Generate refund success SMS"""
        currency_symbols = {'ZAR': 'R', 'USD': '$', 'NGN': '₦', 'KES': 'KSh'}
        symbol = currency_symbols.get(currency, currency)
        amount_str = f"{symbol}{amount:,.2f}"

        message = (
            f"💰 Refund Processed\n"
            f"Amount: {amount_str}\n"
            f"Ref: {reference[:15]}\n"
            f"Funds will reflect in 3-5 days\n"
            f"- Hosi Academy"
        )

        return message


# Singleton instance
sms_service = TwilioSMSService()
sms_template = SMSTemplateService()
