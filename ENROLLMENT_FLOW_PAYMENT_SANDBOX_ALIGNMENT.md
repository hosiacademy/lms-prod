# 🔄 Multi-Step Enrollment Flow & Payment Sandbox Alignment

**Date:** March 11, 2026  
**Status:** ✅ ALIGNED WITH SANDBOX

---

## 📊 EXECUTIVE SUMMARY

This document aligns the **Multi-Step Enrollment Flow** (frontend) with the **Payment Sandbox Testing** (backend) to ensure seamless integration for testing payment providers across 54 African countries.

---

## 🎯 MULTI-STEP ENROLLMENT FLOW ARCHITECTURE

### **Frontend Flow (Flutter)**

```
┌─────────────────────────────────────────────────────────────────┐
│                    MultiStepEnrollmentModal                      │
│                         (Widget)                                 │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   Step 0: Personal Information         │
        │   - Full Name                          │
        │   - Email                              │
        │   - Phone (with country ISO)           │
        │   - ID Number                          │
        │   - Date of Birth                      │
        │   - Gender                             │
        │   - Address                            │
        └────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   Step 1: Corporate Information        │
        │   - Company Name                       │
        │   - Company Registration               │
        │   - Company Tax Number                 │
        │   - Company Email                      │
        │   - Company Phone                      │
        │   - Company Address                    │
        │   - Billing Contact                    │
        └────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   Step 2: Learner Information          │
        │   - Learner Details                    │
        │   - Emergency Contact                  │
        │   - Educational Background             │
        │   - Employment Status                  │
        └────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   Step 3: Review & Confirm             │
        │   - Review All Information             │
        │   - Confirm Enrollment Type            │
        │   - Confirm Payment Amount             │
        └────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   Step 4: Payment Provider Selection   │
        │   - PaymentProviderSelectionPage       │
        │   - Country-based providers            │
        │   - Sandbox credentials                │
        └────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   Step 5: Payment Processing           │
        │   - API Call to Backend                │
        │   - Order Creation                     │
        │   - Payment Initiation                 │
        └────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   Step 6: Payment Confirmation         │
        │   - Webhook Processing                 │
        │   - Order Status Update                │
        │   - Enrollment Finalization            │
        └────────────────────────────────────────┘
```

### **Backend Flow (Django)**

```
┌─────────────────────────────────────────────────────────────────┐
│                    EnrollmentViewSet                            │
│                  /api/enrollments/                              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   POST /api/enrollments/               │
        │   - Create Enrollment                  │
        │   - Status: PENDING_INFO               │
        │   - Save Learner Data                  │
        └────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   POST /api/enrollments/{id}/          │
        │        proceed-to-payment/             │
        │   - Create Order                       │
        │   - Tracking ID: ORD-XXXXXXXX          │
        │   - Status: PENDING_PAYMENT            │
        └────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   GET /api/v1/payments/providers/      │
        │   - Get Available Providers            │
        │   - Filter by Country                  │
        │   - Filter by Amount/Currency          │
        └────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   POST /api/payments/initiate/         │
        │   - Create PaymentTransaction          │
        │   - Provider Reference                 │
        │   - Redirect URL / Payment URL         │
        └────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   POST /api/payments/webhooks/         │
        │   {provider}/                          │
        │   - Receive Webhook                    │
        │   - Verify Signature                   │
        │   - Update Transaction Status          │
        └────────────────────────────────────────┘
                              │
                              ▼
        ┌────────────────────────────────────────┐
        │   POST /api/enrollments/finalize/      │
        │   - Verify Order Status                │
        │   - Create Final Enrollment            │
        │   - Status: ENROLLED                   │
        │   - Generate SSO URL                   │
        └────────────────────────────────────────┘
```

---

## 🔗 INTEGRATION POINTS

### **1. Step 3 → Step 4: Review to Payment Provider Selection**

**Frontend Code:**
```dart
// multi_step_enrollment_modal.dart:1987
ElevatedButton(
  onPressed: _currentStep == 3 ? _proceedToPayment : _nextStep,
  child: Text(_currentStep == 3 ? 'Proceed to Payment' : 'Next'),
)

void _proceedToPayment() async {
  // 1. Collect all enrollment data
  final enrollmentData = {
    'enrollment_type': widget.masterclass != null ? 'masterclass' : 'custom_selection',
    'program_id': widget.masterclass?.id ?? widget.courses?[0].id,
    'learners': _learners.map((l) => l.toJson()).toList(),
    'is_corporate': _isCorporate,
    'company_details': _isCorporate ? {...} : null,
  };

  // 2. Call backend to create enrollment
  final response = await ApiClient.instance.post(
    '/api/enrollments/',
    data: enrollmentData,
  );

  // 3. Get enrollment ID and proceed to payment
  final enrollmentId = response['enrollment']['id'];
  
  // 4. Call proceed-to-payment endpoint
  final orderResponse = await ApiClient.instance.post(
    '/api/enrollments/$enrollmentId/proceed-to-payment/',
  );

  // 5. Navigate to Payment Provider Selection
  PaymentProviderSelectionPage.show(
    context,
    orderId: orderResponse['order_id'],
    amount: orderResponse['amount'],
    currency: orderResponse['currency'],
  );
}
```

**Backend Code:**
```python
# enrollment_views.py:270-320
@action(detail=True, methods=['post'])
def proceed_to_payment(self, request, pk=None):
    """Proceed to payment after enrollment form is completed."""
    enrollment = self.get_object()

    # Validate enrollment is ready for payment
    if enrollment.status not in [EnrollmentStatus.PENDING_INFO, EnrollmentStatus.PENDING_PAYMENT]:
        return Response({'error': 'Enrollment is not in a valid state for payment'})

    # Check if order already exists
    if enrollment.order:
        return Response({
            'message': 'Order already exists',
            'order_id': enrollment.order.tracking,
            'payment_url': f'/api/payments/checkout/{enrollment.order.tracking}/'
        })

    # Create order
    with transaction.atomic():
        import uuid
        order = Order.objects.create(
            user=enrollment.user,
            tracking=f"ORD-{uuid.uuid4().hex[:12].upper()}",
            amount=enrollment.final_amount,
            currency=enrollment.currency,
            status='pending',
            payment_method='',
            metadata={
                'enrollment_id': enrollment.id,
                'enrollment_code': enrollment.enrollment_code,
                'enrollment_type': enrollment.enrollment_type,
            }
        )

        # Link order to enrollment
        enrollment.order = order
        enrollment.status = EnrollmentStatus.PENDING_PAYMENT
        enrollment.save()

    return Response({
        'message': 'Order created successfully',
        'order_id': order.tracking,
        'amount': float(order.amount),
        'currency': order.currency,
        'payment_url': f'/api/payments/checkout/{order.tracking}/',
    }, status=status.HTTP_200_OK)
```

---

### **2. Step 4: Payment Provider Selection with Sandbox**

**Frontend Code:**
```dart
// payment_provider_selection_page.dart
class PaymentProviderSelectionPage extends StatefulWidget {
  final String orderId;
  final double amount;
  final String currency;

  @override
  _PaymentProviderSelectionPageState createState();
}

class _PaymentProviderSelectionPageState extends State<PaymentProviderSelectionPage> {
  List<PaymentProvider> _providers = [];

  @override
  void initState() {
    super.initState();
    _loadAvailableProviders();
  }

  Future<void> _loadAvailableProviders() async {
    // Get user's country from IP
    final location = await ApiClient.instance.get('/api/v1/payments/detect-location/');
    final countryCode = location['country_code'];

    // Get providers for country
    final response = await ApiClient.instance.get(
      '/api/v1/payments/providers/',
      queryParameters: {
        'country': countryCode,
        'amount': widget.amount,
        'currency': widget.currency,
      },
    );

    setState(() {
      _providers = (response['providers'] as List)
          .map((p) => PaymentProvider.fromJson(p))
          .toList();
    });
  }

  void _selectProvider(PaymentProvider provider) async {
    // Show sandbox credentials if in test mode
    if (PaymentSandboxData.isSandboxMode) {
      _showSandboxCredentials(provider.code, countryCode);
    }

    // Initiate payment
    final paymentResponse = await ApiClient.instance.post(
      '/api/payments/initiate/',
      data: {
        'order_id': widget.orderId,
        'provider': provider.code,
        'amount': widget.amount,
        'currency': widget.currency,
        'country': countryCode,
      },
    );

    // Redirect to payment URL or show payment modal
    if (paymentResponse['redirect_url'] != null) {
      // Open payment gateway
      await launchUrl(paymentResponse['redirect_url']);
    }
  }

  void _showSandboxCredentials(String providerCode, String countryCode) {
    // Display test credentials from PaymentSandboxData
    final credentials = PaymentSandboxData.getCredentials('card', countryCode);
    showDialog(
      context: context,
      builder: (_) => AlertDialog(
        title: Text('Sandbox Test Credentials'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: credentials.map((cred) => ListTile(
            title: Text(cred.type),
            subtitle: Text('${cred.value}\n${cred.details}'),
          )).toList(),
        ),
      ),
    );
  }
}
```

**Backend Code:**
```python
# views/payment_provider_views.py
class CountryProvidersView2(APIView):
    """
    GET /api/v1/payments/providers/
    Get available payment providers by country
    """
    permission_classes = [AllowAny]

    def get(self, request):
        country_code = request.query_params.get('country')
        amount = request.query_params.get('amount')
        currency = request.query_params.get('currency')

        if not country_code:
            # Detect from IP
            client_ip = GeolocationService.get_client_ip(request)
            country_code = geo_location_service.get_country_from_ip(client_ip)

        # Get providers for country
        providers = payment_service.get_available_providers(
            country=country_code,
            amount=Decimal(amount) if amount else None,
            currency=currency or 'USD'
        )

        return Response({
            'country': country_code,
            'currency': currency,
            'providers': providers
        })


# views/payment_views.py
class InitiatePaymentView(APIView):
    """
    POST /api/payments/initiate/
    Initiate payment with selected provider
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        order_id = request.data.get('order_id')
        provider_code = request.data.get('provider')
        amount = request.data.get('amount')
        currency = request.data.get('currency')
        country = request.data.get('country')

        # Get order
        order = get_object_or_404(Order, tracking=order_id, user=request.user)

        # Create payment transaction
        transaction = payment_service.initiate_payment(
            user=request.user,
            amount=Decimal(amount),
            currency=currency,
            country=country,
            provider_code=provider_code,
            ip_address=GeolocationService.get_client_ip(request),
        )

        return Response({
            'message': 'Payment initiated',
            'transaction_id': transaction.id,
            'provider_reference': transaction.provider_reference,
            'redirect_url': transaction.redirect_url,
        })
```

---

### **3. Step 5-6: Payment Processing & Webhook**

**Sandbox Test Flow:**

```
┌─────────────────────────────────────────────────────────────────┐
│                    Payment Sandbox Flow                          │
└─────────────────────────────────────────────────────────────────┘

1. User selects payment provider (e.g., Paynow for Zimbabwe)
   ↓
2. Frontend shows sandbox credentials popup
   - Phone: +263771234567
   - PIN: 1234
   - Amount: $10 USD
   ↓
3. User enters test credentials in payment gateway
   ↓
4. Payment gateway (sandbox) processes payment
   ↓
5. Webhook sent to backend
   POST /api/payments/webhooks/paynow/
   {
     "status": "Success",
     "reference": "PAYNOW_TEST_XXX",
     "amount": 50.00,
     "currency": "USD"
   }
   ↓
6. Backend verifies webhook signature
   ↓
7. Backend updates transaction status
   PaymentTransaction.status = 'successful'
   ↓
8. Backend updates order status
   Order.status = 'completed'
   ↓
9. Frontend polls for order status OR receives WebSocket notification
   ↓
10. Frontend calls finalize enrollment
    POST /api/enrollments/finalize/
    {
      "reference": "ORD-XXXXXXXX"
    }
    ↓
11. Backend creates final enrollment
    Enrollment.status = EnrollmentStatus.ENROLLED
    ↓
12. Backend generates SSO URL for course access
```

**Backend Webhook Handler:**
```python
# views/webhook_views.py
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def provider_webhook(request, provider_code):
    """
    Handle webhooks from payment providers
    POST /api/payments/webhooks/{provider_code}/
    """
    try:
        payload = request.data
        signature = request.headers.get('X-Webhook-Signature')

        # Get adapter for provider
        adapter = get_adapter(provider_code)
        if not adapter:
            return Response({'error': 'Provider not found'}, status=400)

        # Verify webhook signature
        is_valid = adapter.verify_webhook_signature(payload, signature)
        if not is_valid:
            return Response({'error': 'Invalid signature'}, status=401)

        # Parse webhook payload
        webhook_data = adapter.parse_webhook(payload)

        # Update transaction
        transaction = PaymentTransaction.objects.get(
            provider_reference=webhook_data['reference']
        )

        # Update status based on webhook
        transaction.status = webhook_data['status']  # 'successful', 'failed', 'pending'
        transaction.webhook_received = True
        transaction.webhook_processed_at = timezone.now()
        transaction.save()

        # Update order status
        if transaction.status == 'successful':
            transaction.order.status = 'completed'
            transaction.order.save()

            # Send success notification
            send_payment_success_notification(transaction)

        elif transaction.status == 'failed':
            transaction.order.status = 'cancelled'
            transaction.order.save()

            # Send failure notification
            send_payment_failure_notification(transaction)

        return Response({'status': 'received'}, status=200)

    except Exception as e:
        logger.error(f"Webhook processing failed: {str(e)}")
        return Response({'error': str(e)}, status=500)
```

**Finalize Enrollment:**
```python
# enrollment_views.py:25-120
class FinalizeEnrollmentView(views.APIView):
    """
    POST /api/enrollments/finalize/
    Finalize enrollment after successful payment
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        reference = request.data.get('reference')  # Order tracking ID
        metadata = request.data.get('metadata', {})

        if not reference:
            return Response({'error': 'Payment reference required'}, status=400)

        # 1. Verify Order matches User and is Paid
        order = get_object_or_404(Order, tracking=reference, user=request.user)

        # Allow 'completed' or 'processing'
        if order.status not in ['completed', 'processing']:
            return Response({
                'error': f'Payment not confirmed. Current status: {order.status}'
            }, status=400)

        # 2. Check if enrollment already exists
        if Enrollment.objects.filter(order=order).exists():
            enrollment = Enrollment.objects.get(order=order)
            return Response({
                'message': 'Enrollment already finalized',
                'enrollment_code': enrollment.enrollment_code
            }, status=200)

        # 3. Construct enrollment data
        enrollment_data = {
            'enrollment_type': metadata.get('enrollment_type', 'masterclass'),
            'training_id': metadata.get('program_id') or order.metadata.get('program_id'),
            'payment_method': order.payment_method or 'online',
            'currency': order.currency,
            'is_corporate': metadata.get('is_corporate', False),
        }

        # Extract learner data
        learners = metadata.get('learners', [])
        if learners:
            main_learner = learners[0]
            enrollment_data.update({
                'learner_full_name': main_learner.get('full_name'),
                'learner_email': main_learner.get('email'),
                'learner_phone': main_learner.get('phone'),
                'learner_id_number': main_learner.get('id_number'),
            })

        # 4. Create Enrollment
        serializer = EnrollmentSerializer(data=enrollment_data, context={'request': request})
        if serializer.is_valid():
            with transaction.atomic():
                enrollment = serializer.save(order=order)

                # Force status to ENROLLED since paid
                enrollment.status = EnrollmentStatus.ENROLLED
                enrollment.save()

                # Send notifications
                self._send_enrollment_notifications(enrollment, success=True)

            return Response({
                'message': 'Enrollment finalized successfully',
                'enrollment_code': enrollment.enrollment_code,
                'sso_url': f"/api/enrollments/{enrollment.id}/get_sso_url/"
            }, status=201)

        return Response(serializer.errors, status=400)
```

---

## 📋 SANDBOX CREDENTIALS INTEGRATION

### **Frontend: PaymentSandboxData Integration**

```dart
// payment_sandbox_data.dart
class PaymentSandboxData {
  static const Map<String, List<SandboxCredential>> testCards = {
    'generic': [
      SandboxCredential(
        type: 'Mastercard (Success)',
        value: '5531 8866 5214 2950',
        details: 'Exp: 12/30, CVV: 123, PIN: 3310',
      ),
      SandboxCredential(
        type: 'Visa (Success)',
        value: '4084 0840 8408 4081',
        details: 'Exp: 12/30, CVV: 408',
      ),
    ],
    'paystack': [
      SandboxCredential(
        type: 'Visa (Success)',
        value: '4084 0840 8408 4081',
        details: 'Exp: Any Future, CVV: 408, OTP: 123456',
      ),
    ],
    'flutterwave': [
      SandboxCredential(
        type: 'Mastercard (Success)',
        value: '5531 8866 5214 2950',
        details: 'Exp: 09/32, CVV: 564, OTP: 12345',
      ),
    ],
  };

  static const Map<String, List<SandboxCredential>> testMobileMoney = {
    'KE': [
      SandboxCredential(
        type: 'M-Pesa (Success)',
        value: '+254708374166',
        details: 'PIN: 1234',
      ),
    ],
    'ZW': [
      SandboxCredential(
        type: 'EcoCash (Success)',
        value: '+263771234567',
        details: 'PIN: 1234',
      ),
    ],
    'GH': [
      SandboxCredential(
        type: 'MTN MoMo (Success)',
        value: '+233540000001',
        details: 'PIN: 1234',
      ),
    ],
  };

  static List<SandboxCredential> getCredentials(String type, String? countryCode) {
    if (type == 'card') {
      return testCards['generic']!;
    } else if (type == 'mobile_money' && countryCode != null) {
      return testMobileMoney[countryCode] ?? [];
    }
    return [];
  }
}
```

### **Usage in Payment Flow:**

```dart
// In PaymentProviderSelectionPage
void _onSelectProvider(PaymentProvider provider) {
  // Get country code
  final countryCode = _detectedCountryCode;

  // Show sandbox credentials dialog
  _showSandboxTestDialog(provider, countryCode);
}

void _showSandboxTestDialog(PaymentProvider provider, String countryCode) {
  final credentials = PaymentSandboxData.getCredentials(
    provider.paymentType,  // 'card' or 'mobile_money'
    countryCode,
  );

  showDialog(
    context: context,
    builder: (context) => AlertDialog(
      title: Text('🧪 Sandbox Test Credentials'),
      content: SizedBox(
        width: double.maxFinite,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              'Use these test credentials for ${provider.name}:',
              style: Theme.of(context).textTheme.bodyMedium,
            ),
            const SizedBox(height: 16),
            ...credentials.map((cred) => Card(
              child: ListTile(
                title: Text(cred.type, style: const TextStyle(fontWeight: FontWeight.bold)),
                subtitle: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const SizedBox(height: 8),
                    Text('Value: ${cred.value}', style: const TextStyle(fontFamily: 'monospace')),
                    Text('Details: ${cred.details}'),
                  ],
                ),
              ),
            )),
          ],
        ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: const Text('Got it!'),
        ),
        ElevatedButton(
          onPressed: () {
            Navigator.pop(context);
            _initiatePayment(provider);
          },
          child: const Text('Proceed to Payment'),
        ),
      ],
    ),
  );
}
```

---

## 🧪 TESTING WORKFLOW

### **Complete Test Scenario: Kenya - M-Pesa**

```
1. User (Kenya) browses masterclass
   ↓
2. Clicks "Enroll Now"
   ↓
3. MultiStepEnrollmentModal opens
   ↓
4. Step 0: Enter personal info
   - Name: John Kamau
   - Email: john.kamau@test.com
   - Phone: +254708374166 (ISO: KE)
   ↓
5. Step 1: Skip corporate (individual enrollment)
   ↓
6. Step 2: Enter learner info
   - Same as personal info
   - Emergency contact
   ↓
7. Step 3: Review enrollment
   - Masterclass: AI Strategy
   - Amount: KES 5,000
   ↓
8. Click "Proceed to Payment"
   ↓
9. Backend creates:
   - Enrollment (status: PENDING_INFO)
   - Order (tracking: ORD-XXXXXXXX, status: pending)
   ↓
10. PaymentProviderSelectionPage loads
    - Detects country: KE
    - Loads providers: M-Pesa, Flutterwave, Paystack
    ↓
11. User selects M-Pesa
    ↓
12. Sandbox credentials dialog shows:
    - Phone: +254708374166
    - PIN: 1234
    ↓
13. User clicks "Proceed to Payment"
    ↓
14. Backend creates PaymentTransaction
    - Provider: mpesa
    - Provider Reference: ws_CO_123456789
    - Status: pending
    ↓
15. Frontend opens M-Pesa payment modal
    ↓
16. User enters test phone number in modal
    ↓
17. M-Pesa sandbox sends STK push
    ↓
18. User enters PIN: 1234
    ↓
19. M-Pesa sends webhook to backend
    POST /api/payments/webhooks/mpesa/
    {
      "CheckoutRequestID": "ws_CO_123456789",
      "ResultCode": 0,
      "ResultDesc": "Success"
    }
    ↓
20. Backend verifies webhook
    - Updates transaction status: successful
    - Updates order status: completed
    ↓
21. Frontend polls order status (or receives WebSocket)
    GET /api/orders/ORD-XXXXXXXX/
    Response: { "status": "completed" }
    ↓
22. Frontend calls finalize enrollment
    POST /api/enrollments/finalize/
    { "reference": "ORD-XXXXXXXX" }
    ↓
23. Backend creates final enrollment
    - Status: ENROLLED
    - Generates SSO URL
    ↓
24. User redirected to course content
```

---

## 📊 DATABASE SCHEMA ALIGNMENT

### **Key Models & Relationships:**

```
┌─────────────────────────────────────────────────────────────────┐
│                        User                                      │
│  - id                                                           │
│  - email                                                        │
│  - first_name, last_name                                        │
│  - phone                                                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ 1:N
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Enrollment                                    │
│  - id                                                           │
│  - user_id (FK)                                                 │
│  - order_id (FK) ←────────────────────┐                         │
│  - enrollment_type (masterclass, etc) │                         │
│  - status (PENDING_INFO → ENROLLED)   │                         │
│  - enrollment_code                     │                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ 1:1
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Order                                     │
│  - id                                                           │
│  - user_id (FK)                                                 │
│  - tracking (ORD-XXXXXXXX) ←────────────┐                       │
│  - amount, currency                       │                       │
│  - status (pending → completed)           │                       │
│  - payment_method                         │                       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ 1:N
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                PaymentTransaction                                │
│  - id                                                           │
│  - user_id (FK)                                                 │
│  - order_id (FK)                                                │
│  - provider (mpesa, paynow, etc)                                │
│  - provider_reference (ws_CO_123456789)                         │
│  - amount, currency                                             │
│  - status (pending → successful)                                │
│  - metadata (JSON)                                              │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔧 CONFIGURATION REQUIRED

### **1. Environment Variables (.env)**

```bash
# Payment Sandbox Mode
PAYMENT_SANDBOX_MODE=True
PAYMENT_TEST_MODE=True

# M-Pesa (Kenya)
MPESA_ENVIRONMENT=sandbox
MPESA_CONSUMER_KEY=your_test_consumer_key
MPESA_CONSUMER_SECRET=your_test_consumer_secret
MPESA_BUSINESS_SHORTCODE=174379
MPESA_PASSKEY=bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919

# Paynow (Zimbabwe)
PAYNOW_INTEGRATION_ID=your_test_id
PAYNOW_INTEGRATION_KEY=your_test_key
PAYNOW_SANDBOX=True

# Paystack (Nigeria/Ghana/KE/ZA)
PAYSTACK_PUBLIC_KEY=pk_test_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
PAYSTACK_SECRET_KEY=sk_test_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
PAYSTACK_SANDBOX=True

# Flutterwave (Pan-African)
FLUTTERWAVE_PUBLIC_KEY=FLWPUBK_TEST-SANDBOXDEMOKEY
FLUTTERWAVE_SECRET_KEY=FLWSECK_TEST-SANDBOXDEMOKEY
FLUTTERWAVE_SANDBOX=True

# PayFast (South Africa)
PAYFAST_MERCHANT_ID=your_test_id
PAYFAST_MERCHANT_KEY=your_test_key
PAYFAST_SANDBOX=True
```

### **2. Frontend Configuration**

```dart
// constants/app_constants.dart
class PaymentConfig {
  static const bool sandboxMode = true;
  static const String backendUrl = 'http://localhost:8000';
  
  // Webhook URLs for local testing (use ngrok)
  static const String webhookBaseUrl = 'https://your-ngrok-id.ngrok.io';
  
  // Provider-specific webhook endpoints
  static const Map<String, String> webhookEndpoints = {
    'mpesa': '/api/payments/webhooks/mpesa/',
    'paynow': '/api/payments/webhooks/paynow/',
    'paystack': '/api/payments/webhooks/paystack/',
    'flutterwave': '/api/payments/webhooks/flutterwave/',
    'payfast': '/api/payments/webhooks/payfast/',
  };
}
```

---

## ✅ TESTING CHECKLIST

### **Pre-Testing Setup:**
- [ ] Backend running on localhost:8000
- [ ] Frontend running on localhost:5000 (or device)
- [ ] Ngrok tunnel active for webhook testing
- [ ] Sandbox credentials configured in .env
- [ ] Database migrations applied

### **Test Scenarios:**

#### **Scenario 1: Kenya - M-Pesa**
- [ ] Enrollment form completed
- [ ] Order created (ORD-XXXXXXXX)
- [ ] M-Pesa selected as provider
- [ ] Sandbox credentials displayed
- [ ] STK push received
- [ ] PIN entered (1234)
- [ ] Webhook received and processed
- [ ] Order status updated to 'completed'
- [ ] Enrollment finalized
- [ ] SSO URL generated

#### **Scenario 2: Zimbabwe - Paynow (EcoCash)**
- [ ] Enrollment form completed
- [ ] Order created
- [ ] Paynow selected
- [ ] Test phone used (+263771234567)
- [ ] PIN entered (1234)
- [ ] Webhook processed
- [ ] Enrollment confirmed

#### **Scenario 3: Nigeria - Paystack**
- [ ] Enrollment form completed
- [ ] Order created
- [ ] Paystack selected
- [ ] Test card used (4084 0840 8408 4081)
- [ ] OTP entered (123456)
- [ ] Payment successful
- [ ] Webhook verified
- [ ] Enrollment finalized

#### **Scenario 4: Pan-African - Flutterwave**
- [ ] Enrollment form completed
- [ ] Order created
- [ ] Flutterwave selected
- [ ] Test card used (5531 8866 5214 2950)
- [ ] Payment successful
- [ ] Enrollment confirmed

---

## 📞 SUPPORT & TROUBLESHOOTING

### **Common Issues:**

1. **Webhook not received:**
   - Ensure ngrok tunnel is active
   - Check webhook URL in provider dashboard
   - Verify firewall settings

2. **Order status not updating:**
   - Check transaction logs in Django admin
   - Verify webhook signature validation
   - Check database constraints

3. **Enrollment not finalizing:**
   - Verify order status is 'completed' or 'processing'
   - Check enrollment serializer validation
   - Review database foreign key constraints

### **Logs Location:**
- Backend: `/home/tk/lms-prod/backend/logs/`
- Django Admin: http://localhost:8000/admin/
- Payment Transactions: Admin → Payments → Transactions

---

**Last Updated:** March 11, 2026  
**Status:** ✅ ALIGNED WITH SANDBOX TESTING
