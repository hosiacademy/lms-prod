"""
Django model for African Banks - Comprehensive database for EFT/Bank Transfer payments
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class AfricanCountry(models.Model):
    """African countries with their payment landscapes"""
    code = models.CharField(max_length=2, unique=True, help_text="ISO 3166-1 alpha-2 country code")
    name = models.CharField(max_length=100)
    currency_code = models.CharField(max_length=3, help_text="ISO 4217 currency code")
    currency_symbol = models.CharField(max_length=5, blank=True)
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(default=0, help_text="Sort order for dropdown")
    
    class Meta:
        verbose_name = _("African Country")
        verbose_name_plural = _("African Countries")
        ordering = ['priority', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class AfricanBank(models.Model):
    """
    Comprehensive database of African banks for EFT/Bank Transfer payments
    Links to payment providers that serve each bank
    """
    country = models.ForeignKey(
        AfricanCountry,
        on_delete=models.CASCADE,
        related_name='banks',
        help_text="Country where bank operates"
    )
    
    # Basic Info
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, help_text="Internal bank code (e.g., 'absa', 'kcb')")
    swift_code = models.CharField(max_length=11, blank=True, help_text="SWIFT/BIC code")
    bank_code = models.CharField(max_length=20, blank=True, help_text="Local bank/branch code")
    
    # Payment Provider Integration
    payment_providers = models.ManyToManyField(
        'payments.PaymentProviderModel',
        blank=True,
        related_name='banks',
        help_text="Payment providers that can process transfers from this bank"
    )
    
    # Contact Info
    website = models.URLField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    
    # Address
    headquarters = models.CharField(max_length=200, blank=True)
    address_line1 = models.CharField(max_length=200, blank=True)
    address_line2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_recommended = models.BooleanField(default=False, help_text="Show as recommended option")
    priority = models.IntegerField(default=0, help_text="Sort order within country")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _("African Bank")
        verbose_name_plural = _("African Banks")
        ordering = ['country', 'priority', 'name']
        unique_together = [['country', 'code']]
        indexes = [
            models.Index(fields=['country', 'is_active']),
            models.Index(fields=['country', 'is_recommended']),
            models.Index(fields=['swift_code']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.country.code})"
    
    def get_full_name(self):
        return f"{self.name} - {self.country.name}"


class BankAccountTemplate(models.Model):
    """
    Account number templates and validation rules for each bank
    Helps users enter correct account numbers
    """
    bank = models.OneToOneField(
        AfricanBank,
        on_delete=models.CASCADE,
        related_name='account_template'
    )
    
    # Account Number Format
    account_number_length = models.IntegerField(
        null=True, blank=True,
        help_text="Expected length of account number"
    )
    account_number_prefix = models.CharField(
        max_length=20, blank=True,
        help_text="Common prefix (e.g., '00' for some banks)"
    )
    account_number_pattern = models.CharField(
        max_length=100, blank=True,
        help_text="Regex pattern for validation"
    )
    
    # Account Types
    supports_savings = models.BooleanField(default=True)
    supports_current = models.BooleanField(default=True)
    supports_business = models.BooleanField(default=True)
    
    # Transfer Limits
    min_transfer_amount = models.DecimalField(
        max_digits=12, decimal_places=2,
        null=True, blank=True,
        help_text="Minimum transfer amount in local currency"
    )
    max_transfer_amount = models.DecimalField(
        max_digits=12, decimal_places=2,
        null=True, blank=True,
        help_text="Maximum transfer amount per transaction"
    )
    max_daily_amount = models.DecimalField(
        max_digits=12, decimal_places=2,
        null=True, blank=True,
        help_text="Maximum daily transfer limit"
    )
    
    # Fees
    transfer_fee_fixed = models.DecimalField(
        max_digits=10, decimal_places=2,
        default=0.00,
        help_text="Fixed fee per transfer"
    )
    transfer_fee_percentage = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=0.00,
        help_text="Percentage fee of transfer amount"
    )
    
    class Meta:
        verbose_name = _("Bank Account Template")
        verbose_name_plural = _("Bank Account Templates")
    
    def __str__(self):
        return f"Template for {self.bank.name}"
