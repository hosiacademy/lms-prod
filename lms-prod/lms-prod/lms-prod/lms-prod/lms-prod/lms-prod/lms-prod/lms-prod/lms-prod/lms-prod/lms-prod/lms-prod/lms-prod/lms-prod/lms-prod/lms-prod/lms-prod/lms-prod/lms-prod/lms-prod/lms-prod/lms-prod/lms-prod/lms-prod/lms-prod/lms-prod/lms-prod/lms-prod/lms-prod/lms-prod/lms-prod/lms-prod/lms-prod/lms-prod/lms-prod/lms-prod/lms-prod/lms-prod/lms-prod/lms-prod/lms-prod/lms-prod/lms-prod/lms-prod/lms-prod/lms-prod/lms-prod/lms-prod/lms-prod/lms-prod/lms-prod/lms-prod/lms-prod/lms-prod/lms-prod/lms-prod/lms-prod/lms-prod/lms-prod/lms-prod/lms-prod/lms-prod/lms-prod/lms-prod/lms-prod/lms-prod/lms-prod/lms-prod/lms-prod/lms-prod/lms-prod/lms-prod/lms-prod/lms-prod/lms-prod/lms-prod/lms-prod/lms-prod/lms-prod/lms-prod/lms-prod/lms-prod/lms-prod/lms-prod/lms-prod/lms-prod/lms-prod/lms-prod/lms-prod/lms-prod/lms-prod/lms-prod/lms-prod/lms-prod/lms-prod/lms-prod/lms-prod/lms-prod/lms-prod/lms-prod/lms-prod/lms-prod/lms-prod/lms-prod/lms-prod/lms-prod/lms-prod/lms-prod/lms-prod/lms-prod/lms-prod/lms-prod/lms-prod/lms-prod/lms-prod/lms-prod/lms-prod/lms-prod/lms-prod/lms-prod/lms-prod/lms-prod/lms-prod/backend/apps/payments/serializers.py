# apps/payments/serializers.py
from rest_framework import serializers
from .models import Order, Cart, PaymentTransaction, PaymentRefund, DepositRecord


class OrderCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating orders"""
    class Meta:
        model = Order
        fields = (
            'user', 'total_amount', 'currency', 'payment_method',
            'billing_address', 'shipping_address', 'notes', 'metadata'
        )
        read_only_fields = ('order_number', 'created_at', 'updated_at')


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for viewing orders"""
    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = (
            'order_number', 'created_at', 'updated_at', 'payment_status',
            'transaction_id', 'completed_at'
        )


class CartSerializer(serializers.ModelSerializer):
    """Serializer for shopping cart"""
    item_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Cart
        fields = (
            'id', 'user', 'items', 'total_amount', 'currency',
            'created_at', 'updated_at', 'item_count'
        )
        read_only_fields = ('created_at', 'updated_at', 'item_count')
    
    def get_item_count(self, obj):
        return obj.items.count() if hasattr(obj, 'items') else 0


class CartItemSerializer(serializers.ModelSerializer):
    """Serializer for cart items (if you have a CartItem model)"""
    # If you have a CartItem model, define it here
    # Otherwise, remove this serializer
    pass


class PaymentTransactionSerializer(serializers.ModelSerializer):
    """Serializer for payment transactions"""
    class Meta:
        model = PaymentTransaction
        fields = '__all__'
        read_only_fields = (
            'transaction_id', 'created_at', 'updated_at', 'status',
            'provider_reference', 'webhook_received', 'webhook_processed_at'
        )


class PaymentRefundSerializer(serializers.ModelSerializer):
    """Serializer for refunds"""
    class Meta:
        model = PaymentRefund
        fields = '__all__'
        read_only_fields = (
            'refund_id', 'created_at', 'updated_at', 'status',
            'provider_refund_id', 'completed_at'
        )


class DepositRecordSerializer(serializers.ModelSerializer):
    """Serializer for deposit records"""
    class Meta:
        model = DepositRecord
        fields = '__all__'
        read_only_fields = (
            'deposit_id', 'created_at', 'updated_at', 'status'
        )


# ==================== CORPORATE/INDIVIDUAL PAYMENT SERIALIZERS ====================

class IndividualDetailsSerializer(serializers.Serializer):
    """Serializer for individual payment details"""
    full_name = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=50, required=False, allow_blank=True)

    def validate_email(self, value):
        """Email validation and normalization"""
        if not value:
            raise serializers.ValidationError("Email is required for individual payments")
        return value.lower()


class CorporateDetailsSerializer(serializers.Serializer):
    """Serializer for corporate payment details"""
    company_name = serializers.CharField(max_length=255)
    contact_email = serializers.EmailField()
    contact_phone = serializers.CharField(max_length=50)
    company_address = serializers.CharField(
        max_length=500,
        required=False,
        allow_blank=True
    )
    vat_number = serializers.CharField(
        max_length=50,
        required=False,
        allow_blank=True
    )

    def validate_contact_email(self, value):
        """Email validation and normalization"""
        return value.lower()


class PaymentInitiateSerializer(serializers.Serializer):
    """Enhanced payment initiation with corporate/individual support"""
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    currency = serializers.CharField(max_length=3)
    country = serializers.CharField(max_length=2)
    provider = serializers.CharField(max_length=50)
    description = serializers.CharField(max_length=500, required=False, allow_blank=True)
    metadata = serializers.JSONField(required=False, default=dict)

    # NEW FIELDS FOR ENROLLMENT CONTEXT
    enrollment_type = serializers.ChoiceField(
        choices=['masterclass', 'learnership', 'industry', 'custom_selection'],
        default='masterclass'
    )
    is_corporate = serializers.BooleanField(default=False)
    corporate_details = CorporateDetailsSerializer(required=False, allow_null=True)
    individual_details = IndividualDetailsSerializer(required=False, allow_null=True)

    def validate(self, data):
        """Validate that appropriate details are provided"""
        is_corporate = data.get('is_corporate', False)

        if is_corporate:
            if not data.get('corporate_details'):
                raise serializers.ValidationError({
                    'corporate_details': 'Corporate details required for corporate payments'
                })
        else:
            if not data.get('individual_details'):
                raise serializers.ValidationError({
                    'individual_details': 'Individual details required for individual payments'
                })

        return data


# If you need to keep the old Checkout serializer names for compatibility,
# you can create aliases or adapters:

class CheckoutCreateSerializer(serializers.Serializer):
    """
    Adapter serializer for compatibility with old checkout API.
    Maps to OrderCreateSerializer functionality.
    """
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    billing_detail = serializers.JSONField(required=False)
    package = serializers.CharField(required=False)
    coupon = serializers.CharField(required=False, allow_blank=True)
    purchase_price = serializers.DecimalField(max_digits=10, decimal_places=2)
    price = serializers.DecimalField(max_digits=10, decimal_places=2)
    payment_method = serializers.CharField(max_length=50)
    currency = serializers.CharField(max_length=3, default='USD')
    
    def create(self, validated_data):
        # Convert checkout data to order data
        from .models import Order
        
        # Extract user from context
        user = self.context['request'].user
        
        # Create order from checkout data
        order = Order.objects.create(
            user=user,
            total_amount=validated_data.get('purchase_price', 0),
            currency=validated_data.get('currency', 'USD'),
            payment_method=validated_data.get('payment_method', 'card'),
            metadata={
                'billing_detail': validated_data.get('billing_detail'),
                'package': validated_data.get('package'),
                'coupon': validated_data.get('coupon'),
                'original_price': validated_data.get('price', 0),
            }
        )
        
        return order


class CheckoutSerializer(serializers.ModelSerializer):
    """
    Adapter serializer for compatibility with old checkout API.
    Maps to OrderSerializer for viewing.
    """
    # Map old checkout fields to order fields
    tracking = serializers.CharField(source='order_number')
    status = serializers.BooleanField(source='payment_status_bool')  # Need to add this property
    response = serializers.JSONField(source='metadata')
    
    class Meta:
        model = Order
        fields = (
            'tracking', 'user', 'billing_address', 'items', 'total_amount',
            'currency', 'payment_method', 'payment_status', 'metadata',
            'created_at'
        )
        read_only_fields = fields