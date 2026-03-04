from django.db import models
from django.utils.translation import gettext_lazy as _
# import uuid  # Removed - using BigAutoField instead

# Module constants for course types
COURSE_TYPE_AICERTS = "aicerts_courses"
COURSE_TYPE_LEARNERSHIPS = "learnerships"
COURSE_TYPE_CHOICES = [
    (COURSE_TYPE_AICERTS, "AI Certs Course"),
    (COURSE_TYPE_LEARNERSHIPS, "Learnership"),
]

# ==================== PAYMENT ENUMS ====================
class ProviderCategory(models.TextChoices):
    """Categories of payment providers"""
    AGGREGATOR = 'aggregator', 'Pan-African Aggregator'
    MOBILE_MONEY = 'mobile_money', 'Mobile Money Operator'
    LOCAL_GATEWAY = 'local_gateway', 'Country-Specific Gateway'
    BANK_API = 'bank_api', 'Bank API/Virtual Account'
    REMITTANCE = 'remittance', 'Remittance Provider'
    POS_QR = 'pos_qr', 'POS/QR/Agent Network'
    INTERNATIONAL = 'international', 'International Gateway'
    MANUAL = 'manual', 'Manual/Offline'


class PaymentProvider(models.TextChoices):
    """Complete list of African payment providers - 100+ providers"""
    
    # ===== PAN-AFRICAN AGGREGATORS (6) =====
    FLUTTERWAVE = 'flutterwave', 'Flutterwave'
    PAYSTACK = 'paystack', 'Paystack'
    MFS_AFRICA = 'mfs_africa', 'MFS Africa'
    PESAPAL = 'pesapal', 'Pesapal'
    DPO = 'dpo', 'DPO Group'
    CELLULANT = 'cellulant', 'Cellulant'
    CHIPPER_CASH = 'chipper_cash', 'Chipper Cash'
    
    # ===== MOBILE MONEY OPERATORS (15) =====
    MPESA = 'mpesa', 'Safaricom M-Pesa'
    MTN_MOMO = 'mtn_momo', 'MTN Mobile Money'
    AIRTEL_MONEY = 'airtel_money', 'Airtel Money'
    ORANGE_MONEY = 'orange_money', 'Orange Money'
    VODACOM_MPESA = 'vodacom_mpesa', 'Vodacom M-Pesa'
    ECASH = 'ecash', 'EcoCash (Zimbabwe)'
    TIGO_PESA = 'tigo_pesa', 'Tigo Pesa'
    TIGO_CASH = 'tigo_cash', 'Tigo Cash'
    ONEMONEY = 'onemoney', 'OneMoney (Zimbabwe)'
    TELECASH = 'telecash', 'Telecash (Zimbabwe)'
    WAVE = 'wave', 'Wave (Senegal)'
    FREE_MONEY = 'free_money', 'Free Money (Senegal)'
    MVOLA = 'mvola', 'MVola (Madagascar)'
    HELLOCASH = 'hellocash', 'HelloCash (Ethiopia)'
    TELEBIRR = 'telebirr', 'Telebirr (Ethiopia)'
    TNM_MPAMBA = 'tnm_mpamba', 'TNM Mpamba (Malawi)'
    
    # ===== WEST AFRICA GATEWAYS (15) =====
    MONNIFY = 'monnify', 'Monnify (Nigeria)'
    INTERSWITCH = 'interswitch', 'Interswitch (Nigeria)'
    VOGUEPAY = 'voguepay', 'VoguePay (Nigeria)'
    OPAY = 'opay', 'Opay (Nigeria)'
    PALMPAY = 'palmPay', 'PalmPay (Nigeria)'
    PAGA = 'paga', 'Paga (Nigeria)'
    REMITA = 'remita', 'Remita (Nigeria)'
    ETRAZACT = 'etranzact', 'eTranzact (West Africa)'
    PAYU = 'payu', 'PayU (Nigeria/Ghana)'
    EXPRESSPAY = 'expresspay', 'ExpressPay (Ghana)'
    ZEEPAY = 'zeepay', 'Zeepay (Ghana)'
    SLYDEPAY = 'slydepay', 'Slydepay (Ghana)'
    HUBTEL = 'hubtel', 'Hubtel (Ghana)'
    EXPRESS_UNION = 'express_union', 'Express Union (Cameroon)'
    UBA_CARD = 'uba_card', 'UBA Card'
    
    # ===== EAST AFRICA GATEWAYS (10) =====
    CHAPA = 'chapa', 'Chapa (Ethiopia)'
    IPAY = 'ipay', 'iPay (Zambia)'
    ZANACO_EXPRESS = 'zanaco_express', 'Zanaco Express (Zambia)'
    ZOONA = 'zoona', 'Zoona (Zambia)'
    NMB_API = 'nmb_api', 'NMB Bank API (Tanzania)'
    CRDB_API = 'crdb_api', 'CRDB Bank API (Tanzania)'
    CENTENARY_BANK = 'centenary_bank', 'Centenary Bank (Uganda)'
    STANBIC_API = 'stanbic_api', 'Stanbic Bank API'
    BANK_OF_KIGALI = 'bank_of_kigali', 'Bank of Kigali'
    EQUITY_BANK = 'equity_bank', 'Equity Bank'
    
    # ===== SOUTHERN AFRICA GATEWAYS (12) =====
    PAYFAST = 'payfast', 'PayFast (South Africa)'
    PEACH = 'peach', 'Peach Payments (South Africa)'
    OZOW = 'ozow', 'Ozow (South Africa)'
    YOCO = 'yoco', 'Yoco (South Africa)'
    SNAPSCAN = 'snapscan', 'SnapScan (South Africa)'
    ZAPPER = 'zapper', 'Zapper (South Africa)'
    SELCOM = 'selcom', 'Selcom (Botswana)'
    STANDARD_BANK_API = 'standard_bank_api', 'Standard Bank API'
    ABSA_API = 'absa_api', 'Absa/FirstRand API'
    FNB_API = 'fnb_api', 'FNB API'
    MULTICAIXA = 'multicaixa', 'Multicaixa (Angola)'
    EMOLA = 'emola', 'e-Mola (Mozambique)'
    
    # ===== NORTH AFRICA GATEWAYS (10) =====
    FAWRY = 'fawry', 'Fawry (Egypt)'
    VALU = 'valu', 'Valu (Egypt)'
    MASARY = 'masary', 'Masary (Egypt)'
    PAYMOB = 'paymob', 'Paymob (Egypt)'
    CMI = 'cmi', 'CMI (Morocco)'
    PAYZONE = 'payzone', 'PayZone (Morocco)'
    HPS = 'hps', 'HPS (Morocco)'
    EDAHABIA = 'edahabia', 'EDAHABIA (Algeria)'
    FLOUCI = 'flouci', 'Flouci (Tunisia)'
    ATTIJARIWAFA = 'attijariwafa', 'Attijariwafa Bank'
    
    # ===== ISLAND NATIONS (4) =====
    MCB_JUICE = 'mcb_juice', 'MCB Juice (Mauritius)'
    MY_T_MONEY = 'my_t_money', 'My.t Money (Mauritius)'
    SBM_API = 'sbm_api', 'SBM Bank API (Mauritius)'
    BNI = 'bni', 'BNI Madagascar'
    
    # ===== REMITTANCE PROVIDERS (5) =====
    WORLDREMIT = 'worldremit', 'WorldRemit'
    TRANSFERWISE = 'transferwise', 'Wise (TransferWise)'
    REMITLY = 'remitly', 'Remitly'
    SENDWAVE = 'sendwave', 'Sendwave'
    WESTERN_UNION = 'western_union', 'Western Union'
    
    # ===== BANK APIS (15) =====
    ZENITH_API = 'zenith_api', 'Zenith Bank API'
    GTBANK_API = 'gtbank_api', 'GTBank API'
    ECOBANK_API = 'ecobank_api', 'Ecobank API'
    COMMERCIAL_BANK_ETHIOPIA = 'cbe', 'Commercial Bank of Ethiopia'
    BMCE = 'bmce', 'BMCE Bank'
    BNA = 'bna', 'BNA (Algeria)'
    BIA_NIGER = 'bia_niger', 'BIA Niger'
    BICIGUI = 'bicigui', 'BICIGUI (Guinea)'
    BFV = 'bfv', 'BFV Madagascar'
    BCM = 'bcm', 'BCM Mauritania'
    ROYAL_BANK = 'royal_bank', 'Royal Bank (Malawi)'
    BAI = 'bai', 'BAI Angola'
    BFA = 'bfa', 'BFA Angola'
    BANK_WINDHOEK = 'bank_windhoek', 'Bank Windhoek (Namibia)'
    ROKEL_BANK = 'rokel_bank', 'Rokel Bank (Sierra Leone)'
    
    # ===== POS/QR/AGENT NETWORKS (4) =====
    YOCO_POS = 'yoco_pos', 'Yoco POS'
    POYNT = 'poynt', 'Poynt'
    SHOPRITE_CHECKOUT = 'shoprite_checkout', 'Shoprite Checkout'
    AGENT_NETWORK = 'agent_network', 'Agent Network'
    
    # ===== INTERNATIONAL (6) =====
    STRIPE = 'stripe', 'Stripe'
    PAYPAL = 'paypal', 'PayPal'
    BANK_TRANSFER = 'bank_transfer', 'Bank Transfer'
    CASH = 'cash', 'Cash'
    MANUAL = 'manual', 'Manual/Offline'
    CRYPTO = 'crypto', 'Cryptocurrency'


class PaymentMethod(models.TextChoices):
    """Payment methods/types"""
    CARD = 'card', 'Credit/Debit Card'
    MOBILE_MONEY = 'mobile_money', 'Mobile Money'
    BANK_TRANSFER = 'bank_transfer', 'Bank Transfer'
    USSD = 'ussd', 'USSD'
    BANK_REDIRECT = 'bank_redirect', 'Bank Redirect'
    QR_CODE = 'qr_code', 'QR Code'
    CASH = 'cash', 'Cash Deposit'
    WALLET = 'wallet', 'Digital Wallet'
    POS = 'pos', 'Point of Sale'
    AGENT = 'agent', 'Agent Network'
    CHEQUE = 'cheque', 'Cheque'
    EFT = 'eft', 'Electronic Funds Transfer'


class Currency(models.TextChoices):
    """African and international currencies"""
    # West Africa
    NGN = 'NGN', 'Nigerian Naira'
    GHS = 'GHS', 'Ghanaian Cedi'
    XOF = 'XOF', 'West African CFA Franc'
    SLL = 'SLL', 'Sierra Leonean Leone'
    GMD = 'GMD', 'Gambian Dalasi'
    LRD = 'LRD', 'Liberian Dollar'
    GNF = 'GNF', 'Guinean Franc'
    
    # East Africa
    KES = 'KES', 'Kenyan Shilling'
    TZS = 'TZS', 'Tanzanian Shilling'
    UGX = 'UGX', 'Ugandan Shilling'
    RWF = 'RWF', 'Rwandan Franc'
    ETB = 'ETB', 'Ethiopian Birr'
    SOS = 'SOS', 'Somali Shilling'
    BIF = 'BIF', 'Burundian Franc'
    DJF = 'DJF', 'Djiboutian Franc'
    
    # Southern Africa
    ZAR = 'ZAR', 'South African Rand'
    ZMW = 'ZMW', 'Zambian Kwacha'
    ZWL = 'ZWL', 'Zimbabwean Dollar'
    MWK = 'MWK', 'Malawian Kwacha'
    MZN = 'MZN', 'Mozambican Metical'
    AOA = 'AOA', 'Angolan Kwanza'
    SZL = 'SZL', 'Swazi Lilangeni'
    LSL = 'LSL', 'Lesotho Loti'
    NAD = 'NAD', 'Namibian Dollar'
    BWP = 'BWP', 'Botswana Pula'
    MGA = 'MGA', 'Malagasy Ariary'
    SCR = 'SCR', 'Seychellois Rupee'
    MUR = 'MUR', 'Mauritian Rupee'
    
    # North Africa
    EGP = 'EGP', 'Egyptian Pound'
    MAD = 'MAD', 'Moroccan Dirham'
    DZD = 'DZD', 'Algerian Dinar'
    TND = 'TND', 'Tunisian Dinar'
    LYD = 'LYD', 'Libyan Dinar'
    SDG = 'SDG', 'Sudanese Pound'
    MRU = 'MRU', 'Mauritanian Ouguiya'
    
    # Central Africa
    XAF = 'XAF', 'Central African CFA Franc'  # Keep only this one
    CDF = 'CDF', 'Congolese Franc'
    
    # International
    USD = 'USD', 'US Dollar'
    EUR = 'EUR', 'Euro'
    GBP = 'GBP', 'British Pound'
    CNY = 'CNY', 'Chinese Yuan'
    INR = 'INR', 'Indian Rupee'
    AED = 'AED', 'UAE Dirham'
    
class PaymentStatus(models.TextChoices):
    """Payment transaction statuses"""
    PENDING = 'pending', 'Pending'
    PROCESSING = 'processing', 'Processing'
    SUCCESSFUL = 'successful', 'Successful'
    FAILED = 'failed', 'Failed'
    CANCELLED = 'cancelled', 'Cancelled'
    REFUNDED = 'refunded', 'Refunded'
    DISPUTED = 'disputed', 'Disputed'
    EXPIRED = 'expired', 'Expired'
    PARTIALLY_REFUNDED = 'partially_refunded', 'Partially Refunded'


class TransactionType(models.TextChoices):
    """Types of financial transactions"""
    DEPOSIT = 'deposit', 'Deposit'
    WITHDRAWAL = 'withdrawal', 'Withdrawal'
    PURCHASE = 'purchase', 'Purchase'
    REFUND = 'refund', 'Refund'
    PAYOUT = 'payout', 'Payout'
    SUBSCRIPTION = 'subscription', 'Subscription'
    COMMISSION = 'commission', 'Commission'
    TRANSFER = 'transfer', 'Transfer'
    FEE = 'fee', 'Fee'
    CHARGEBACK = 'chargeback', 'Chargeback'


class CountryCode(models.TextChoices):
    """ISO Country codes for Africa"""
    # West Africa
    NG = 'NG', 'Nigeria'
    GH = 'GH', 'Ghana'
    CI = 'CI', "Côte d'Ivoire"
    SN = 'SN', 'Senegal'
    GN = 'GN', 'Guinea'
    ML = 'ML', 'Mali'
    BF = 'BF', 'Burkina Faso'
    BJ = 'BJ', 'Benin'
    NE = 'NE', 'Niger'
    TG = 'TG', 'Togo'
    LR = 'LR', 'Liberia'
    SL = 'SL', 'Sierra Leone'
    GM = 'GM', 'Gambia'
    GW = 'GW', 'Guinea-Bissau'
    CV = 'CV', 'Cabo Verde'
    
    # East Africa
    KE = 'KE', 'Kenya'
    TZ = 'TZ', 'Tanzania'
    UG = 'UG', 'Uganda'
    RW = 'RW', 'Rwanda'
    ET = 'ET', 'Ethiopia'
    SS = 'SS', 'South Sudan'
    SO = 'SO', 'Somalia'
    DJ = 'DJ', 'Djibouti'
    ER = 'ER', 'Eritrea'
    
    # Southern Africa
    ZA = 'ZA', 'South Africa'
    ZM = 'ZM', 'Zambia'
    ZW = 'ZW', 'Zimbabwe'
    MW = 'MW', 'Malawi'
    MZ = 'MZ', 'Mozambique'
    AO = 'AO', 'Angola'
    SZ = 'SZ', 'Eswatini'
    LS = 'LS', 'Lesotho'
    NA = 'NA', 'Namibia'
    BW = 'BW', 'Botswana'
    MG = 'MG', 'Madagascar'
    MU = 'MU', 'Mauritius'
    SC = 'SC', 'Seychelles'
    KM = 'KM', 'Comoros'
    
    # North Africa
    EG = 'EG', 'Egypt'
    MA = 'MA', 'Morocco'
    DZ = 'DZ', 'Algeria'
    TN = 'TN', 'Tunisia'
    LY = 'LY', 'Libya'
    SD = 'SD', 'Sudan'
    MR = 'MR', 'Mauritania'
    
    # Central Africa
    CM = 'CM', 'Cameroon'
    CD = 'CD', 'DR Congo'
    CG = 'CG', 'Republic of Congo'
    GA = 'GA', 'Gabon'
    TD = 'TD', 'Chad'
    CF = 'CF', 'Central African Republic'
    GQ = 'GQ', 'Equatorial Guinea'
    ST = 'ST', 'São Tomé and Príncipe'

# ==================== ORDER MODELS (DEFINED FIRST) ====================
class Order(models.Model):
    """Order model for course purchases"""
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='orders')
    tracking = models.CharField(max_length=100, unique=True, verbose_name=_("Tracking ID"))
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Amount"))
    currency = models.CharField(max_length=5, choices=Currency.choices, default=Currency.USD,
                               verbose_name=_("Currency"))
    status = models.CharField(max_length=20, default='pending', choices=[
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ], verbose_name=_("Status"))
    payment_method = models.CharField(max_length=50, blank=True, verbose_name=_("Payment Method"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("Metadata"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))
    
    class Meta:
        db_table = 'orders'
        verbose_name = _("Order")
        verbose_name_plural = _("Orders")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order {self.tracking} - {self.amount} {self.currency}"


class Cart(models.Model):
    """Shopping cart for users"""
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='carts')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name=_("Total Amount"))
    currency = models.CharField(max_length=5, choices=Currency.choices, default=Currency.USD,
                               verbose_name=_("Currency"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))
    
    class Meta:
        db_table = 'carts'
        verbose_name = _("Cart")
        verbose_name_plural = _("Carts")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Cart {self.id} - {self.user}"


class CartItem(models.Model):
    """Items in shopping cart"""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    course = models.ForeignKey('courses.Course', on_delete=models.CASCADE, null=True, blank=True, verbose_name=_("Course"))
    description = models.CharField(max_length=255, verbose_name=_("Description"))
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Amount"))
    quantity = models.IntegerField(default=1, verbose_name=_("Quantity"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    
    class Meta:
        db_table = 'cart_items'
        verbose_name = _("Cart Item")
        verbose_name_plural = _("Cart Items")
    
    def __str__(self):
        return f"{self.description} - {self.amount} x {self.quantity}"

# ==================== PAYMENT PROVIDER MODELS ====================
class PaymentProviderModel(models.Model):
    """Complete provider model with all metadata"""
    code = models.CharField(max_length=50, unique=True, verbose_name=_("Provider Code"))
    name = models.CharField(max_length=100, verbose_name=_("Provider Name"))
    category = models.CharField(max_length=20, choices=ProviderCategory.choices,
                               verbose_name=_("Category"))
    
    # Provider metadata
    website = models.URLField(blank=True, verbose_name=_("Website"))
    api_docs = models.URLField(blank=True, verbose_name=_("API Documentation"))
    support_email = models.EmailField(blank=True, verbose_name=_("Support Email"))
    support_phone = models.CharField(max_length=20, blank=True, verbose_name=_("Support Phone"))
    
    # Capabilities
    supports_cards = models.BooleanField(default=False, verbose_name=_("Supports Cards"))
    supports_mobile_money = models.BooleanField(default=False, verbose_name=_("Supports Mobile Money"))
    supports_bank_transfer = models.BooleanField(default=False, verbose_name=_("Supports Bank Transfer"))
    supports_ussd = models.BooleanField(default=False, verbose_name=_("Supports USSD"))
    supports_qr = models.BooleanField(default=False, verbose_name=_("Supports QR"))
    supports_tokenization = models.BooleanField(default=False, verbose_name=_("Supports Tokenization"))
    supports_recurring = models.BooleanField(default=False, verbose_name=_("Supports Recurring Payments"))
    supports_payouts = models.BooleanField(default=False, verbose_name=_("Supports Payouts"))
    supports_refunds = models.BooleanField(default=False, verbose_name=_("Supports Refunds"))
    
    # Regional coverage
    supported_countries = models.JSONField(default=list, verbose_name=_("Supported Countries"))
    headquarters_country = models.CharField(max_length=2, blank=True, 
                                          verbose_name=_("Headquarters Country"))
    
    # Compliance
    pci_dss_compliant = models.BooleanField(default=False, verbose_name=_("PCI DSS Compliant"))
    requires_kyc = models.BooleanField(default=True, verbose_name=_("Requires KYC"))
    
    # Status
    is_active = models.BooleanField(default=True, verbose_name=_("Active"))
    is_recommended = models.BooleanField(default=False, verbose_name=_("Recommended"))
    priority = models.IntegerField(default=0, verbose_name=_("Priority"))
    
    # Description
    description = models.TextField(blank=True, verbose_name=_("Description"))
    setup_instructions = models.TextField(blank=True, verbose_name=_("Setup Instructions"))
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))
    
    class Meta:
        db_table = 'payment_providers'
        verbose_name = _("Payment Provider")
        verbose_name_plural = _("Payment Providers")
        ordering = ['priority', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.category})"
    
    def get_supported_methods(self, country=None):
        """Get supported methods for a country"""
        if country:
            return self.provider_methods.filter(country=country, is_active=True)
        return self.provider_methods.filter(is_active=True)


class ProviderCountryConfig(models.Model):
    """Provider configuration per country"""
    provider = models.ForeignKey(PaymentProviderModel, on_delete=models.CASCADE,
                                related_name='country_configs', verbose_name=_("Provider"))
    country = models.CharField(max_length=2, choices=CountryCode.choices,
                              verbose_name=_("Country"))
    
    # Country-specific settings
    is_active = models.BooleanField(default=False, verbose_name=_("Active"))
    min_amount = models.DecimalField(max_digits=10, decimal_places=2, default=1.00,
                                    verbose_name=_("Minimum Amount"))
    max_amount = models.DecimalField(max_digits=10, decimal_places=2, default=100000.00,
                                    verbose_name=_("Maximum Amount"))
    supported_currencies = models.JSONField(default=list, verbose_name=_("Supported Currencies"))
    supported_methods = models.JSONField(default=list, verbose_name=_("Supported Methods"))
    
    # Fee structure
    fee_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                        verbose_name=_("Fee Percentage"))
    fixed_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00,
                                   verbose_name=_("Fixed Fee"))
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                        verbose_name=_("Tax Percentage"))
    
    # Country-specific endpoints
    api_url = models.URLField(blank=True, verbose_name=_("API URL"))
    webhook_url = models.URLField(blank=True, verbose_name=_("Webhook URL"))
    callback_url = models.URLField(blank=True, verbose_name=_("Callback URL"))
    
    # Country-specific credentials
    api_key = models.CharField(max_length=500, blank=True, verbose_name=_("API Key"))
    secret_key = models.CharField(max_length=500, blank=True, verbose_name=_("Secret Key"))
    merchant_id = models.CharField(max_length=500, blank=True, verbose_name=_("Merchant ID"))
    
    # Settlement
    settlement_days = models.IntegerField(default=1, verbose_name=_("Settlement Days"))
    supports_instant_settlement = models.BooleanField(default=False,
                                                     verbose_name=_("Instant Settlement"))
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("Metadata"))
    last_sync = models.DateTimeField(null=True, blank=True, verbose_name=_("Last Sync"))
    
    class Meta:
        db_table = 'provider_country_configs'
        verbose_name = _("Provider Country Config")
        verbose_name_plural = _("Provider Country Configs")
        unique_together = ['provider', 'country']
        ordering = ['country', 'provider']
    
    def __str__(self):
        return f"{self.provider.name} - {self.get_country_display()}"
    
    def get_country_name(self):
        """Get country name from code"""
        return dict(CountryCode.choices).get(self.country, self.country)


class ProviderPaymentMethod(models.Model):
    """Which payment methods a provider supports in which countries"""
    provider = models.ForeignKey(PaymentProviderModel, on_delete=models.CASCADE,
                                related_name='payment_methods', verbose_name=_("Provider"))
    country = models.CharField(max_length=2, choices=CountryCode.choices,
                              verbose_name=_("Country"))
    method = models.CharField(max_length=20, choices=PaymentMethod.choices,
                             verbose_name=_("Payment Method"))
    
    # Method-specific config
    is_active = models.BooleanField(default=True, verbose_name=_("Active"))
    requires_phone = models.BooleanField(default=False, verbose_name=_("Requires Phone"))
    requires_bank = models.BooleanField(default=False, verbose_name=_("Requires Bank"))
    requires_ussd_code = models.BooleanField(default=False, verbose_name=_("Requires USSD Code"))
    requires_bvn = models.BooleanField(default=False, verbose_name=_("Requires BVN"))
    
    # Limits
    min_amount = models.DecimalField(max_digits=10, decimal_places=2, default=1.00,
                                    verbose_name=_("Minimum Amount"))
    max_amount = models.DecimalField(max_digits=10, decimal_places=2, default=100000.00,
                                    verbose_name=_("Maximum Amount"))
    daily_limit = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True,
                                     verbose_name=_("Daily Limit"))
    monthly_limit = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True,
                                       verbose_name=_("Monthly Limit"))
    
    # Fees
    fee_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                        verbose_name=_("Fee Percentage"))
    fixed_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00,
                                   verbose_name=_("Fixed Fee"))
    
    # Processing
    processing_time = models.CharField(max_length=20, default='instant', choices=[
        ('instant', 'Instant'),
        ('minutes', 'Minutes'),
        ('hours', 'Hours'),
        ('days', 'Days'),
    ], verbose_name=_("Processing Time"))
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("Metadata"))
    
    class Meta:
        db_table = 'provider_payment_methods'
        verbose_name = _("Provider Payment Method")
        verbose_name_plural = _("Provider Payment Methods")
        unique_together = ['provider', 'country', 'method']
        ordering = ['country', 'provider', 'method']
    
    def __str__(self):
        return f"{self.provider.name} - {self.get_country_display()} - {self.get_method_display()}"


class CountryPaymentLandscape(models.Model):
    """Complete payment landscape for each African country"""
    country_code = models.CharField(max_length=2, choices=CountryCode.choices,
                                   unique=True, verbose_name=_("Country Code"))
    country_name = models.CharField(max_length=100, verbose_name=_("Country Name"))
    
    # Dominant payment methods
    dominant_methods = models.JSONField(default=list, verbose_name=_("Dominant Methods"))
    emerging_methods = models.JSONField(default=list, verbose_name=_("Emerging Methods"))
    
    # Penetration rates
    mobile_money_penetration = models.DecimalField(max_digits=5, decimal_places=2, null=True,
                                                  verbose_name=_("Mobile Money Penetration %"))
    card_penetration = models.DecimalField(max_digits=5, decimal_places=2, null=True,
                                          verbose_name=_("Card Penetration %"))
    bank_account_penetration = models.DecimalField(max_digits=5, decimal_places=2, null=True,
                                                  verbose_name=_("Bank Account Penetration %"))
    internet_penetration = models.DecimalField(max_digits=5, decimal_places=2, null=True,
                                              verbose_name=_("Internet Penetration %"))
    smartphone_penetration = models.DecimalField(max_digits=5, decimal_places=2, null=True,
                                                verbose_name=_("Smartphone Penetration %"))
    
    # Dominant providers
    dominant_mobile_money = models.JSONField(default=list, verbose_name=_("Dominant Mobile Money"))
    dominant_card_networks = models.JSONField(default=list, verbose_name=_("Dominant Card Networks"))
    dominant_banks = models.JSONField(default=list, verbose_name=_("Dominant Banks"))
    popular_gateways = models.JSONField(default=list, verbose_name=_("Popular Gateways"))
    
    # Currency information
    local_currency = models.CharField(max_length=5, choices=Currency.choices,
                                     verbose_name=_("Local Currency"))
    accepts_usd = models.BooleanField(default=False, verbose_name=_("Accepts USD"))
    accepts_eur = models.BooleanField(default=False, verbose_name=_("Accepts EUR"))
    forex_restrictions = models.BooleanField(default=False, verbose_name=_("Forex Restrictions"))
    
    # Regulatory
    central_bank = models.CharField(max_length=100, blank=True, verbose_name=_("Central Bank"))
    requires_psp_license = models.BooleanField(default=True, verbose_name=_("Requires PSP License"))
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.0,
                                        verbose_name=_("Tax Percentage"))
    regulatory_body = models.CharField(max_length=100, blank=True, verbose_name=_("Regulatory Body"))
    
    # Recommendations for Hosi Academy
    recommended_providers = models.JSONField(default=list, verbose_name=_("Recommended Providers"))
    fallback_providers = models.JSONField(default=list, verbose_name=_("Fallback Providers"))
    priority_level = models.IntegerField(default=0, verbose_name=_("Priority Level"))
    
    # Statistics
    population = models.IntegerField(null=True, verbose_name=_("Population"))
    gdp_per_capita = models.DecimalField(max_digits=12, decimal_places=2, null=True,
                                        verbose_name=_("GDP Per Capita"))
    estimated_edtech_market = models.DecimalField(max_digits=12, decimal_places=2, null=True,
                                                 verbose_name=_("Estimated EdTech Market (USD)"))
    english_speaking = models.BooleanField(default=False, verbose_name=_("English Speaking"))
    
    # Market notes
    market_notes = models.TextField(blank=True, verbose_name=_("Market Notes"))
    opportunities = models.TextField(blank=True, verbose_name=_("Opportunities"))
    challenges = models.TextField(blank=True, verbose_name=_("Challenges"))
    
    # Timestamps
    last_updated = models.DateTimeField(auto_now=True, verbose_name=_("Last Updated"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    
    class Meta:
        db_table = 'country_payment_landscapes'
        verbose_name = _("Country Payment Landscape")
        verbose_name_plural = _("Country Payment Landscapes")
        ordering = ['-priority_level', 'country_name']
    
    def __str__(self):
        return f"{self.country_name} - {self.local_currency}"
    
    def get_payment_penetration_summary(self):
        """Get summary of payment penetration"""
        return {
            'mobile_money': self.mobile_money_penetration,
            'cards': self.card_penetration,
            'bank_accounts': self.bank_account_penetration,
            'internet': self.internet_penetration,
        }


class PaymentProviderIntegration(models.Model):
    """Track which providers are integrated and their status"""
    provider = models.ForeignKey(PaymentProviderModel, on_delete=models.CASCADE,
                                related_name='integrations', verbose_name=_("Provider"))
    
    # Integration status
    integration_status = models.CharField(max_length=20, choices=[
        ('not_started', 'Not Started'),
        ('planned', 'Planned'),
        ('in_progress', 'In Progress'),
        ('testing', 'Testing'),
        ('live', 'Live'),
        ('paused', 'Paused'),
        ('deprecated', 'Deprecated'),
    ], default='not_started', verbose_name=_("Integration Status"))
    
    # Implementation details
    implemented_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='implemented_integrations', verbose_name=_("Implemented By"))
    implementation_date = models.DateField(null=True, blank=True, verbose_name=_("Implementation Date"))
    planned_live_date = models.DateField(null=True, blank=True, verbose_name=_("Planned Live Date"))
    
    # Technical details
    adapter_class = models.CharField(max_length=100, blank=True, verbose_name=_("Adapter Class"))
    webhook_url = models.URLField(blank=True, verbose_name=_("Webhook URL"))
    callback_url = models.URLField(blank=True, verbose_name=_("Callback URL"))
    api_version = models.CharField(max_length=20, blank=True, verbose_name=_("API Version"))
    
    # Coverage
    implemented_countries = models.JSONField(default=list, verbose_name=_("Implemented Countries"))
    implemented_methods = models.JSONField(default=list, verbose_name=_("Implemented Methods"))
    
    # Performance metrics
    success_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.0,
                                      verbose_name=_("Success Rate %"))
    avg_settlement_time = models.IntegerField(default=0, verbose_name=_("Avg Settlement Time (hours)"))
    total_volume = models.DecimalField(max_digits=15, decimal_places=2, default=0.0,
                                      verbose_name=_("Total Volume"))
    total_transactions = models.IntegerField(default=0, verbose_name=_("Total Transactions"))
    
    # Operational
    requires_reconciliation = models.BooleanField(default=True, verbose_name=_("Requires Reconciliation"))
    reconciliation_frequency = models.CharField(max_length=20, default='daily', choices=[
        ('hourly', 'Hourly'),
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ], verbose_name=_("Reconciliation Frequency"))
    
    # Support
    support_contact = models.EmailField(blank=True, verbose_name=_("Support Contact"))
    escalation_contact = models.EmailField(blank=True, verbose_name=_("Escalation Contact"))
    sla_agreement = models.URLField(blank=True, verbose_name=_("SLA Agreement"))
    
    # Documentation
    integration_docs = models.URLField(blank=True, verbose_name=_("Integration Docs"))
    troubleshooting_guide = models.URLField(blank=True, verbose_name=_("Troubleshooting Guide"))
    
    # Notes
    notes = models.TextField(blank=True, verbose_name=_("Notes"))
    known_issues = models.TextField(blank=True, verbose_name=_("Known Issues"))
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))
    
    class Meta:
        db_table = 'payment_provider_integrations'
        verbose_name = _("Payment Provider Integration")
        verbose_name_plural = _("Payment Provider Integrations")
        ordering = ['integration_status', 'provider']
    
    def __str__(self):
        return f"{self.provider.name} - {self.integration_status}"
    
    def get_implemented_countries_display(self):
        """Get formatted country names"""
        country_names = dict(CountryCode.choices)
        return [country_names.get(code, code) for code in self.implemented_countries]

# ==================== PAYMENT TRANSACTION MODELS ====================
class PaymentTransaction(models.Model):
    """
    Master payment transaction model for all payment providers
    """
    id = models.BigAutoField(primary_key=True)
    
    # User & Order references
    user = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='payment_transactions')
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True, 
                             related_name='payment_transactions')
    
    # Transaction details
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name=_("Amount"))
    currency = models.CharField(max_length=5, choices=Currency.choices, default=Currency.USD,
                               verbose_name=_("Currency"))
    transaction_type = models.CharField(max_length=20, choices=TransactionType.choices,
                                       default=TransactionType.PURCHASE, verbose_name=_("Transaction Type"))
    
    # Provider details
    provider = models.CharField(max_length=50, choices=PaymentProvider.choices,
                               verbose_name=_("Payment Provider"))
    provider_reference = models.CharField(max_length=255, db_index=True, unique=True,
                                         verbose_name=_("Provider Reference"))
    provider_method = models.CharField(max_length=20, choices=PaymentMethod.choices,
                                      verbose_name=_("Payment Method"))
    
    # Transaction metadata
    description = models.TextField(verbose_name=_("Description"))
    status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING,
                             verbose_name=_("Status"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("Metadata"))
    
    # Webhook & reconciliation
    webhook_received = models.BooleanField(default=False, verbose_name=_("Webhook Received"))
    webhook_processed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Webhook Processed At"))
    reconciled = models.BooleanField(default=False, verbose_name=_("Reconciled"))
    reconciliation_date = models.DateField(null=True, blank=True, verbose_name=_("Reconciliation Date"))
    
    # Technical details
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name=_("IP Address"))
    user_agent = models.TextField(blank=True, verbose_name=_("User Agent"))
    callback_url = models.URLField(null=True, blank=True, verbose_name=_("Callback URL"))
    redirect_url = models.URLField(null=True, blank=True, verbose_name=_("Redirect URL"))
    
    # Country information
    country = models.CharField(max_length=2, choices=CountryCode.choices, blank=True,
                              verbose_name=_("Country Code"))
    phone_number = models.CharField(max_length=20, blank=True, verbose_name=_("Phone Number"))

    # ===== ENROLLMENT CONTEXT AND CORPORATE/INDIVIDUAL PAYMENT DETAILS =====
    # Enrollment type context
    enrollment_type = models.CharField(
        max_length=20,
        choices=[
            ('masterclass', 'Masterclass'),
            ('learnership', 'Learnership'),
            ('industry', 'Industry Training'),
            ('custom_selection', 'Custom Selection'),
        ],
        blank=True,
        verbose_name=_("Enrollment Type"),
        help_text=_("Type of enrollment this payment is for")
    )

    # Corporate/Individual flag
    is_corporate = models.BooleanField(
        default=False,
        verbose_name=_("Corporate Payment"),
        help_text=_("Whether this is a corporate/company payment")
    )

    # Corporate payment details
    company_name = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Company Name")
    )
    company_email = models.EmailField(
        blank=True,
        verbose_name=_("Company Email")
    )
    company_phone = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_("Company Phone")
    )
    company_address = models.TextField(
        blank=True,
        verbose_name=_("Company Address")
    )
    vat_number = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_("VAT/Tax Number")
    )

    # Individual payment details
    individual_name = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Individual Name")
    )
    individual_email = models.EmailField(
        blank=True,
        verbose_name=_("Individual Email")
    )
    individual_phone = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_("Individual Phone")
    )
    # ===== END ENROLLMENT CONTEXT AND PAYMENT DETAILS =====

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Completed At"))
    
    # Audit fields
    initiated_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True,
                                   related_name='initiated_payments', verbose_name=_("Initiated By"))
    
    # Link to provider config
    provider_config = models.ForeignKey(ProviderCountryConfig, on_delete=models.SET_NULL,
                                       null=True, blank=True, related_name='transactions',
                                       verbose_name=_("Provider Config"))
    
    class Meta:
        db_table = 'payment_transactions'
        verbose_name = _("Payment Transaction")
        verbose_name_plural = _("Payment Transactions")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_corporate', 'created_at']),
            models.Index(fields=['enrollment_type', 'status']),
        ]
    
    def __str__(self):
        return f"{self.provider_reference} - {self.amount} {self.currency}"


class PaymentWebhookLog(models.Model):
    """Log of payment provider webhooks"""
    id = models.BigAutoField(primary_key=True)
    provider = models.CharField(max_length=50, choices=PaymentProvider.choices, verbose_name=_("Provider"))
    event_type = models.CharField(max_length=100, verbose_name=_("Event Type"))
    payload = models.JSONField(default=dict, verbose_name=_("Payload"))
    headers = models.JSONField(default=dict, verbose_name=_("Headers"))
    raw_body = models.TextField(blank=True, verbose_name=_("Raw Body"))
    processed = models.BooleanField(default=False, verbose_name=_("Processed"))
    processing_error = models.TextField(blank=True, verbose_name=_("Processing Error"))
    signature_valid = models.BooleanField(default=True, verbose_name=_("Signature Valid"))
    transaction = models.ForeignKey(PaymentTransaction, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='webhook_logs', verbose_name=_("Transaction"))
    provider_config = models.ForeignKey(ProviderCountryConfig, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='webhook_logs', verbose_name=_("Provider Config"))
    received_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Received At"))
    processed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Processed At"))
    
    class Meta:
        db_table = 'payment_webhook_logs'
        verbose_name = _("Payment Webhook Log")
        verbose_name_plural = _("Payment Webhook Logs")
        ordering = ['-received_at']
    
    def __str__(self):
        return f"Webhook {self.provider} - {self.event_type}"


class PaymentRefund(models.Model):
    """Refund records for payments"""
    id = models.BigAutoField(primary_key=True)
    original_transaction = models.ForeignKey(PaymentTransaction, on_delete=models.PROTECT,
                                            related_name='refunds', verbose_name=_("Original Transaction"))
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Refund Amount"))
    refund_reason = models.TextField(blank=True, verbose_name=_("Refund Reason"))
    refund_reference = models.CharField(max_length=100, unique=True, verbose_name=_("Refund Reference"))
    status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING,
                             verbose_name=_("Status"))
    provider_response = models.JSONField(default=dict, blank=True, verbose_name=_("Provider Response"))
    provider_refund_id = models.CharField(max_length=100, blank=True, verbose_name=_("Provider Refund ID"))
    provider_config = models.ForeignKey(ProviderCountryConfig, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='refunds', verbose_name=_("Provider Config"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Completed At"))
    initiated_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True,
                                   related_name='initiated_refunds', verbose_name=_("Initiated By"))
    
    class Meta:
        db_table = 'payment_refunds'
        verbose_name = _("Payment Refund")
        verbose_name_plural = _("Payment Refunds")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Refund {self.refund_reference} - {self.refund_amount}"


class PaymentReconciliation(models.Model):
    """Payment reconciliation records"""
    id = models.BigAutoField(primary_key=True)
    reconciliation_date = models.DateField(verbose_name=_("Reconciliation Date"))
    status = models.CharField(max_length=20, default='pending', choices=[
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ], verbose_name=_("Status"))
    provider = models.CharField(max_length=50, choices=PaymentProvider.choices, verbose_name=_("Provider"))
    transactions_count = models.IntegerField(default=0, verbose_name=_("Transactions Count"))
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00, verbose_name=_("Total Amount"))
    discrepancies = models.IntegerField(default=0, verbose_name=_("Discrepancies"))
    report_file = models.FileField(upload_to='reconciliation_reports/', null=True, blank=True,
                                  verbose_name=_("Report File"))
    notes = models.TextField(blank=True, verbose_name=_("Notes"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))
    
    class Meta:
        db_table = 'payment_reconciliations'
        verbose_name = _("Payment Reconciliation")
        verbose_name_plural = _("Payment Reconciliations")
        ordering = ['-reconciliation_date']
    
    def __str__(self):
        return f"Reconciliation {self.reconciliation_date} - {self.provider}"


class DepositRecord(models.Model):
    """Deposit records for wallet top-ups"""
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='deposits')
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Amount"))
    currency = models.CharField(max_length=5, choices=Currency.choices, default=Currency.USD,
                               verbose_name=_("Currency"))
    status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING,
                             verbose_name=_("Status"))
    payment_method = models.CharField(max_length=50, choices=PaymentMethod.choices, verbose_name=_("Payment Method"))
    provider = models.CharField(max_length=50, choices=PaymentProvider.choices, blank=True,
                               verbose_name=_("Provider"))
    provider_reference = models.CharField(max_length=255, blank=True, verbose_name=_("Provider Reference"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("Metadata"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Completed At"))
    
    class Meta:
        db_table = 'deposit_records'
        verbose_name = _("Deposit Record")
        verbose_name_plural = _("Deposit Records")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Deposit {self.id} - {self.amount} {self.currency}"


# ==================== ENROLLMENT MODELS ====================

class EnrollmentType(models.TextChoices):
    """Types of enrollments"""
    MASTERCLASS = 'masterclass', 'Masterclass'
    LEARNERSHIP = 'learnership', 'Learnership'
    INDUSTRY_TRAINING = 'industry_training', 'Industry-Based Training'
    ROLE_TRAINING = 'role_training', 'Role-Based Training'
    CUSTOM_SELECTION = 'custom_selection', 'Custom Course Selection'


class EnrollmentStatus(models.TextChoices):
    """Enrollment statuses"""
    PENDING_INFO = 'pending_info', 'Pending Information'
    PENDING_PAYMENT = 'pending_payment', 'Pending Payment'
    PAYMENT_PROCESSING = 'payment_processing', 'Payment Processing'
    ENROLLED = 'enrolled', 'Enrolled'
    CANCELLED = 'cancelled', 'Cancelled'
    COMPLETED = 'completed', 'Completed'


class Enrollment(models.Model):
    """
    Universal enrollment model for all training types.
    Tracks the complete enrollment lifecycle from form submission to completion.
    """

    # User & Company
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='enrollments',
        verbose_name=_("Learner")
    )

    company = models.ForeignKey(
        'organizations.Company',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='enrollments',
        verbose_name=_("Company"),
        help_text=_("Company paying for this enrollment (optional)")
    )

    # Enrollment type & target (polymorphic)
    enrollment_type = models.CharField(
        max_length=20,
        choices=EnrollmentType.choices,
        verbose_name=_("Enrollment Type")
    )

    # Generic relation to the enrolled item (Masterclass, LearnershipProgramme, etc.)
    content_type = models.ForeignKey(
        'contenttypes.ContentType',
        on_delete=models.CASCADE,
        limit_choices_to={
            'model__in': ('masterclass', 'learnershipprogramme', 'aicertscourse', 'offering')
        }
    )
    object_id = models.PositiveIntegerField()

    # Enrollment details
    enrollment_code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_("Enrollment Code"),
        help_text=_("Unique enrollment reference code")
    )

    status = models.CharField(
        max_length=20,
        choices=EnrollmentStatus.choices,
        default=EnrollmentStatus.PENDING_INFO,
        verbose_name=_("Status")
    )

    # Required user information (collected in enrollment form)
    learner_full_name = models.CharField(
        max_length=255,
        verbose_name=_("Full Name")
    )

    learner_email = models.EmailField(
        max_length=255,
        verbose_name=_("Email")
    )

    learner_phone = models.CharField(
        max_length=20,
        verbose_name=_("Phone Number")
    )

    learner_id_number = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name=_("ID/Passport Number")
    )

    learner_address = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Address")
    )

    learner_city = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name=_("City")
    )

    learner_country = models.CharField(
        max_length=100,
        verbose_name=_("Country")
    )

    learner_postal_code = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name=_("Postal Code")
    )

    # Additional personal information
    learner_dob = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name=_("Date of Birth"),
        help_text=_("Format: YYYY-MM-DD")
    )

    learner_gender = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name=_("Gender"),
        choices=[
            ('male', 'Male'),
            ('female', 'Female'),
            ('other', 'Other'),
            ('prefer_not_to_say', 'Prefer not to say')
        ]
    )

    # Educational/Professional background
    current_occupation = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name=_("Current Occupation")
    )

    education_level = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name=_("Highest Education Level")
    )

    institution = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name=_("Institution/Company")
    )

    # Emergency contact
    emergency_contact_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name=_("Emergency Contact Name")
    )

    emergency_contact_phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name=_("Emergency Contact Phone")
    )

    emergency_contact_relationship = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name=_("Relationship to Emergency Contact")
    )

    # Special requirements/notes
    dietary_requirements = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Dietary Requirements"),
        help_text=_("Any dietary restrictions or allergies")
    )

    accessibility_needs = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Accessibility Needs"),
        help_text=_("Any accessibility requirements")
    )

    additional_notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Additional Notes")
    )

    # Payment link
    order = models.ForeignKey(
        Order,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='enrollments',
        verbose_name=_("Order")
    )

    # Pricing
    enrollment_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_("Enrollment Fee")
    )

    currency = models.CharField(
        max_length=5,
        default='USD',
        verbose_name=_("Currency")
    )

    discount_applied = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        verbose_name=_("Discount Applied")
    )

    final_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_("Final Amount")
    )

    # Metadata & tracking
    enrollment_data = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Enrollment Data"),
        help_text=_("Additional enrollment metadata")
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name=_("IP Address")
    )

    user_agent = models.TextField(
        blank=True,
        verbose_name=_("User Agent")
    )

    # Terms & Conditions
    terms_accepted = models.BooleanField(
        default=False,
        verbose_name=_("Terms & Conditions Accepted")
    )

    terms_accepted_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Terms Accepted At")
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))
    enrolled_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Enrolled At"))
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Completed At"))

    class Meta:
        db_table = 'enrollments'
        verbose_name = _("Enrollment")
        verbose_name_plural = _("Enrollments")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['company', 'status']),
            models.Index(fields=['enrollment_type', 'status']),
            models.Index(fields=['enrollment_code']),
            models.Index(fields=['content_type', 'object_id']),
        ]

    def __str__(self):
        return f"{self.enrollment_code} - {self.learner_full_name} ({self.get_enrollment_type_display()})"

    def save(self, *args, **kwargs):
        # Generate enrollment code if not exists
        if not self.enrollment_code:
            import uuid
            self.enrollment_code = f"ENR-{uuid.uuid4().hex[:8].upper()}"

        # Set enrolled_at when status changes to enrolled
        if self.status == EnrollmentStatus.ENROLLED and not self.enrolled_at:
            from django.utils import timezone
            self.enrolled_at = timezone.now()

        super().save(*args, **kwargs)

    @property
    def is_paid(self):
        """Check if enrollment is paid"""
        return self.order and self.order.status == 'completed'

    @property
    def payment_pending(self):
        """Check if payment is pending"""
        return self.status in [EnrollmentStatus.PENDING_PAYMENT, EnrollmentStatus.PAYMENT_PROCESSING]

    @property
    def can_access_content(self):
        """Check if learner can access content"""
        return self.status == EnrollmentStatus.ENROLLED and self.is_paid

    def get_enrolled_item(self):
        """Get the enrolled item (Masterclass, LearnershipProgramme, etc.)"""
        from django.contrib.contenttypes.models import ContentType
        model_class = self.content_type.model_class()
        return model_class.objects.get(pk=self.object_id)


class BulkEnrollment(models.Model):
    """
    Tracks bulk enrollments for companies registering multiple learners.
    Links multiple Enrollment records together as a single transaction.
    """

    company = models.ForeignKey(
        'organizations.Company',
        on_delete=models.CASCADE,
        related_name='bulk_enrollments',
        verbose_name=_("Company")
    )

    bulk_code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_("Bulk Enrollment Code")
    )

    enrollment_type = models.CharField(
        max_length=20,
        choices=EnrollmentType.choices,
        verbose_name=_("Enrollment Type")
    )

    # Target training (same for all learners in bulk)
    content_type = models.ForeignKey(
        'contenttypes.ContentType',
        on_delete=models.CASCADE,
        limit_choices_to={
            'model__in': ('masterclass', 'learnershipprogramme', 'aicertscourse', 'offering')
        }
    )
    object_id = models.PositiveIntegerField()

    total_learners = models.PositiveIntegerField(
        verbose_name=_("Total Learners")
    )

    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name=_("Total Amount")
    )

    currency = models.CharField(
        max_length=5,
        default='USD',
        verbose_name=_("Currency")
    )

    status = models.CharField(
        max_length=20,
        choices=[
            ('draft', 'Draft'),
            ('pending_payment', 'Pending Payment'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        default='draft',
        verbose_name=_("Status")
    )

    # Payment
    order = models.ForeignKey(
        Order,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bulk_enrollments',
        verbose_name=_("Order")
    )

    # Contact person for this bulk enrollment
    contact_name = models.CharField(
        max_length=255,
        verbose_name=_("Contact Person Name")
    )

    contact_email = models.EmailField(
        max_length=255,
        verbose_name=_("Contact Person Email")
    )

    contact_phone = models.CharField(
        max_length=20,
        verbose_name=_("Contact Person Phone")
    )

    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Notes")
    )

    created_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_bulk_enrollments',
        verbose_name=_("Created By")
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))

    class Meta:
        db_table = 'bulk_enrollments'
        verbose_name = _("Bulk Enrollment")
        verbose_name_plural = _("Bulk Enrollments")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['bulk_code']),
            models.Index(fields=['content_type', 'object_id']),
        ]

    def __str__(self):
        return f"{self.bulk_code} - {self.company.name} ({self.total_learners} learners)"

    def save(self, *args, **kwargs):
        if not self.bulk_code:
            import uuid
            self.bulk_code = f"BULK-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    @property
    def enrollments_list(self):
        """Get all individual enrollments in this bulk"""
        return Enrollment.objects.filter(
            enrollment_data__bulk_enrollment_id=self.id
        )

    @property
    def completed_enrollments(self):
        """Get count of completed enrollments"""
        return self.enrollments_list.filter(status=EnrollmentStatus.ENROLLED).count()

    @property
    def progress_percentage(self):
        """Calculate completion percentage"""
        if self.total_learners == 0:
            return 0
        return (self.completed_enrollments / self.total_learners) * 100

    def get_training_item(self):
        """Get the training item (Masterclass, LearnershipProgramme, etc.)"""
        from django.contrib.contenttypes.models import ContentType
        model_class = self.content_type.model_class()
        return model_class.objects.get(pk=self.object_id)


# ==================== PAYMENT REFERENCE & PROVISIONAL ENROLLMENT ====================

class PaymentReference(models.Model):
    """
    Payment reference tracking for cash payments.
    Generates unique reference numbers for offline payment tracking.
    Format: HOSI-[TYPE]-[DATE]-[SEQUENCE]
    """

    reference = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        verbose_name=_("Reference Number"),
        help_text=_("Unique payment reference (e.g., HOSI-MCLASS-20270204-001)")
    )

    training_type = models.CharField(
        max_length=50,
        verbose_name=_("Training Type"),
        help_text=_("masterclass, learnership, industry_training, custom_selection")
    )

    training_id = models.IntegerField(
        verbose_name=_("Training ID"),
        help_text=_("ID of the training program")
    )

    training_title = models.CharField(
        max_length=255,
        verbose_name=_("Training Title")
    )

    training_date = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("Training Start Date"),
        help_text=_("When the training begins (if applicable)")
    )

    learner_name = models.CharField(
        max_length=255,
        verbose_name=_("Learner Name")
    )

    learner_email = models.EmailField(
        verbose_name=_("Learner Email")
    )

    learner_phone = models.CharField(
        max_length=20,
        verbose_name=_("Learner Phone")
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_("Amount")
    )

    currency = models.CharField(
        max_length=5,
        choices=Currency.choices,
        default=Currency.USD,
        verbose_name=_("Currency")
    )

    # Payment deadline tracking
    generated_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Generated At")
    )

    payment_deadline = models.DateTimeField(
        verbose_name=_("Payment Deadline"),
        help_text=_("7 working days from generation OR before training start date")
    )

    # Status tracking
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending Payment'),
            ('paid', 'Payment Received'),
            ('verified', 'Payment Verified'),
            ('expired', 'Expired'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending',
        verbose_name=_("Status")
    )

    # Company information (for invoicing)
    company_name = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Company Name")
    )

    company_registration = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Company Registration Number")
    )

    company_tax_number = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Tax/VAT Number")
    )

    company_address = models.TextField(
        blank=True,
        verbose_name=_("Company Address")
    )

    company_postal_code = models.CharField(
        max_length=20,
        blank=True,
        verbose_name=_("Postal Code")
    )

    billing_contact_name = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Billing Contact Name")
    )

    billing_contact_email = models.EmailField(
        blank=True,
        verbose_name=_("Billing Contact Email")
    )

    billing_contact_phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name=_("Billing Contact Phone")
    )

    # Metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Metadata"),
        help_text=_("Additional payment reference data")
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))

    class Meta:
        db_table = 'payment_references'
        verbose_name = _("Payment Reference")
        verbose_name_plural = _("Payment References")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['reference']),
            models.Index(fields=['status', 'payment_deadline']),
            models.Index(fields=['learner_email']),
        ]

    def __str__(self):
        return f"{self.reference} - {self.learner_name} ({self.amount} {self.currency})"

    @property
    def is_expired(self):
        """Check if reference has expired"""
        from django.utils import timezone
        return timezone.now() > self.payment_deadline and self.status == 'pending'

    @property
    def days_until_deadline(self):
        """Calculate days remaining until deadline"""
        from django.utils import timezone
        if self.payment_deadline:
            delta = self.payment_deadline - timezone.now()
            return max(0, delta.days)
        return 0


# ==================== ADMIN ROLE MANAGEMENT ====================

class AdminRole(models.Model):
    """
    Role-based access control for admin users.
    Supports three admin types: Payment Admin, HR Admin, Executive Admin.
    """

    ROLE_CHOICES = [
        ('payment_admin', 'Payment Admin'),
        ('hr_admin', 'HR Admin'),
        ('executive_admin', 'Executive Admin'),
    ]

    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='admin_roles',
        verbose_name=_("User")
    )

    role_type = models.CharField(
        max_length=50,
        choices=ROLE_CHOICES,
        verbose_name=_("Role Type")
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name=_("Active"),
        help_text=_("Whether this admin role is currently active")
    )

    # Permissions metadata
    permissions = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Custom Permissions"),
        help_text=_("Additional role-specific permissions")
    )

    # Assignment tracking
    assigned_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_admin_roles',
        verbose_name=_("Assigned By")
    )

    assigned_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Assigned At")
    )

    # Revocation tracking
    revoked_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='revoked_admin_roles',
        verbose_name=_("Revoked By")
    )

    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Revoked At")
    )

    revocation_reason = models.TextField(
        blank=True,
        verbose_name=_("Revocation Reason")
    )

    # Notes
    notes = models.TextField(
        blank=True,
        verbose_name=_("Notes")
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated At"))

    class Meta:
        db_table = 'admin_roles'
        verbose_name = _("Admin Role")
        verbose_name_plural = _("Admin Roles")
        ordering = ['role_type', 'user']
        unique_together = ['user', 'role_type']
        indexes = [
            models.Index(fields=['user', 'role_type', 'is_active']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.get_role_type_display()}"

    def revoke(self, admin_user, reason=""):
        """Revoke this admin role"""
        from django.utils import timezone

        self.is_active = False
        self.revoked_by = admin_user
        self.revoked_at = timezone.now()
        self.revocation_reason = reason
        self.save()

    @classmethod
    def get_user_roles(cls, user):
        """Get all active roles for a user"""
        return cls.objects.filter(user=user, is_active=True).values_list('role_type', flat=True)

    @classmethod
    def has_role(cls, user, role_type):
        """Check if user has a specific role"""
        return cls.objects.filter(user=user, role_type=role_type, is_active=True).exists()

    @classmethod
    def is_payment_admin(cls, user):
        """Check if user is a payment admin"""
        return cls.has_role(user, 'payment_admin')

    @classmethod
    def is_hr_admin(cls, user):
        """Check if user is an HR admin"""
        return cls.has_role(user, 'hr_admin')

    @classmethod
    def is_executive_admin(cls, user):
        """Check if user is an executive admin"""
        return cls.has_role(user, 'executive_admin')

