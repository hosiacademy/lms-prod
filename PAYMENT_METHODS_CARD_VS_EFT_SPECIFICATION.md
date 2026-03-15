# Payment Methods: Card vs EFT/Bank Transfer - Technical Specification

**Date:** March 13, 2026  
**Status:** ✅ DOCUMENTED  
**Purpose:** Clarify architectural differences between payment methods for implementation consistency

---

## Executive Summary

**Card Payment** and **EFT/Bank Transfer** are fundamentally different payment flows requiring different:
- User experiences
- State management
- Backend processing
- Enrollment timing
- Security requirements

**Critical Distinction:**
- **Card Payment** = Synchronous (instant, real-time)
- **EFT/Bank Transfer** = Asynchronous (delayed, manual verification)

---

## 1. Payment Flow Architecture

### Card Payment Flow (Synchronous)
```
User enters card details
    ↓
Click "Pay Now"
    ↓
3D Secure authentication (OTP/PIN)
    ↓
Instant API authorization (< 5 seconds)
    ↓
Payment confirmed
    ↓
Enrollment activated IMMEDIATELY
    ↓
User gets course access
```

**Characteristics:**
- ✅ Instant confirmation - Payment verified in real-time
- ✅ Immediate enrollment - Student gets access right away
- ✅ Automated - No manual intervention
- 💰 Fees: 2.5% - 3.5% + fixed fee
- ⚡ Processing: Seconds

### EFT/Bank Transfer Flow (Asynchronous)

#### Traditional EFT:
```
User receives bank details
    ↓
User leaves app → Opens banking app
    ↓
Makes manual transfer (1-3 business days)
    ↓
Finance team manually verifies
    ↓
Enrollment confirmed after verification
    ↓
User gets course access (days later)
```

#### Instant EFT (Ozow, i-Pay):
```
User redirected to Instant EFT provider
    ↓
Logs into online banking
    ↓
Real-time payment confirmation
    ↓
Enrollment activated immediately
```

**Characteristics:**
- ✅ Lower fees - 0-2% (vs 2.5-3.5% for cards)
- ✅ Higher limits - No card transaction limits
- ⏳ Traditional: 1-3 days processing
- ⚡ Instant EFT: Real-time
- ⚠️ Traditional: Manual verification required

---

## 2. Data Collection Requirements

| Field | Card Payment | EFT/Bank Transfer |
|-------|--------------|-------------------|
| **Card Number** | ✅ Required | ❌ Not needed |
| **Expiry Date** | ✅ Required | ❌ Not needed |
| **CVV** | ✅ Required | ❌ Not needed |
| **Cardholder Name** | ✅ Required | ❌ Not needed |
| **Bank Name** | ❌ Not needed | ✅ Required |
| **Account Number** | ❌ Not needed | ✅ Required |
| **Account Holder** | ❌ Not needed | ✅ Required |
| **Branch Code** | ❌ Not needed | ✅ Required (SA) |
| **Reference Number** | Auto-generated | User must include |

---

## 3. Security Differences

| Security Feature | Card Payment | EFT/Bank Transfer |
|-----------------|--------------|-------------------|
| **PCI Compliance** | ✅ Required | ❌ Not required |
| **3D Secure** | ✅ Often required | ❌ Not applicable |
| **Tokenization** | ✅ Card tokens stored | ❌ No tokenization |
| **Fraud Risk** | Higher (chargebacks) | Lower (verified accounts) |
| **SSL Encryption** | ✅ Required | ✅ Required |
| **Bank-Level Security** | ❌ | ✅ (via banking app) |

---

## 4. Implementation Differences

### Card Payment Implementation (Synchronous)

```dart
// lib/src/presentation/widgets/payment/credit_card_payment_form.dart

Future<void> _processPayment() async {
  if (!_formKey.currentState!.validate()) return;
  
  setState(() => _isLoading = true);
  
  try {
    // IMMEDIATE API call - blocks until response
    final result = await ApiClient.initiatePayment(
      providerCode: 'flutterwave',
      amount: widget.amount,
      // ... other params
    );
    
    // INSTANT response handling
    if (result['checkout_url'] != null) {
      await launchUrl(Uri.parse(result['checkout_url']));
      _startPaymentPolling(); // Poll every 3 seconds
    }
  } catch (e) {
    widget.onPaymentError(e.toString()); // Immediate error
  } finally {
    if (mounted) setState(() => _isLoading = false);
  }
}

void _startPaymentPolling() {
  // Short polling window (max 60 seconds)
  Timer.periodic(const Duration(seconds: 3), (timer) async {
    if (attempts >= 20) {
      timer.cancel();
      widget.onPaymentError('Payment timeout');
      return;
    }
    
    final status = await ApiClient.verifyPaymentStatus(widget.reference);
    
    if (status['status'] == 'successful') {
      timer.cancel();
      widget.onPaymentSuccess(); // IMMEDIATE enrollment
    }
    
    attempts++;
  });
}
```

**Key Characteristics:**
- Short loading state (seconds)
- Immediate API response
- Real-time polling (3-second intervals)
- Instant enrollment activation
- User stays in app

### EFT/Bank Transfer Implementation (Asynchronous)

```dart
// lib/src/presentation/widgets/payment/eft_payment_widget.dart

Future<void> _copyBankDetails() async {
  await Clipboard.setData(ClipboardData(text: _bankDetails));
  
  // User LEAVES app to do transfer
  ScaffoldMessenger.of(context).showSnackBar(
    SnackBar(
      content: Text('Bank details copied! Complete transfer in your banking app.'),
      duration: Duration(seconds: 5),
    ),
  );
}

// LONG-RUNNING verification (hours/days)
Future<void> _checkPaymentStatus() async {
  // Poll every 30 seconds for up to 72 hours
  int attempts = 0;
  const maxAttempts = 8640; // 72 hours * 60 minutes * 2 polls/minute
  
  Timer.periodic(const Duration(seconds: 30), (timer) async {
    if (attempts >= maxAttempts) {
      timer.cancel();
      _showExpiredDialog();
      return;
    }
    
    final status = await ApiClient.verifyPaymentStatus(reference);
    
    if (status['status'] == 'completed') {
      timer.cancel();
      _onPaymentConfirmed(); // Enrollment after delay
    }
    
    attempts++;
  });
}
```

**Key Characteristics:**
- Long verification window (24-72 hours)
- User leaves app to complete payment
- Manual verification may be required
- Provisional enrollment status
- Reference number critical for tracking

---

## 5. UI/UX Differences

| UI Element | Card Payment | EFT/Bank Transfer |
|------------|--------------|-------------------|
| **Form Fields** | 4-5 fields (card details) | 4-5 fields (bank details) |
| **Loading States** | Spinner during processing (seconds) | "Waiting for payment" banner (days) |
| **Success Flow** | Instant redirect to course | Pending → Manual confirmation |
| **Error Handling** | Immediate validation | Delayed (hours/days) |
| **User Instructions** | "Enter card details" | "Use these bank details" |
| **Copy Buttons** | Not needed | ✅ Essential |
| **Countdown Timer** | 15 min (optional) | 24-72 hour countdown |

---

## 6. State Management Differences

| State | Card Payment | EFT/Bank Transfer |
|-------|--------------|-------------------|
| **Initial** | `isLoading = false` | `isLoading = false` |
| **Processing** | `isLoading = true` (seconds) | `isLoading = false` (user leaves) |
| **Pending** | N/A | `status = 'pending'` |
| **Success** | Immediate | After webhook/manual check |
| **Failure** | Immediate | After 72h or manual rejection |

---

## 7. Backend Database Differences

### Card Payment Record (Immediate)
```python
{
    'id': 12345,
    'status': 'completed',  # Instant
    'payment_method': 'card',
    'provider': 'flutterwave',
    'amount': 1170.40,
    'currency': 'ZAR',
    'verified_at': timestamp,  # Immediate
    'auto_enrolled': True,
    'enrollment_status': 'ENROLLED',
    'access_granted': True,
}
```

### EFT/Bank Transfer Record (Delayed)
```python
{
    'id': 12346,
    'status': 'pending',  # For 24-72 hours
    'payment_method': 'eft',
    'provider': 'ozow',
    'amount': 1170.40,
    'currency': 'ZAR',
    'bank_reference': 'PROV-123456',
    'verification_method': 'manual',  # or 'webhook'
    'expires_at': timestamp + 72h,
    'auto_enrolled': False,
    'enrollment_status': 'PENDING_PAYMENT',
    'access_granted': False,
}
```

---

## 8. Business Rules Summary

| Rule | Card Payment | EFT/Bank Transfer |
|------|--------------|-------------------|
| **Enrollment** | Immediate upon success | Provisional until verified |
| **Access to Course** | Granted instantly | Granted after verification |
| **Email Confirmation** | "Payment successful" | "Payment pending - use reference" |
| **Admin Action** | None needed | Manual verification or webhook |
| **Expiry** | 15 min for payment | 72h for reference validity |
| **Refund Process** | API refund | Manual bank transfer |
| **Reconciliation** | Automated | Manual or semi-automated |

---

## 9. Current Implementation Status

### ✅ Correctly Implemented

**Card Payment (`credit_card_payment_form.dart`):**
```dart
// ✅ Synchronous flow
Future<void> _processPayment() async {
  setState(() => _isLoading = true); // Short loading
  
  // ✅ Immediate API call
  final result = await ApiClient.initiatePayment(...);
  
  // ✅ Real-time polling (3s intervals, max 60s)
  _startPaymentPolling();
  
  // ✅ Instant enrollment on success
  if (success) widget.onPaymentSuccess();
}
```

**Mobile Money (`mobile_money_form.dart`):**
```dart
// ✅ Synchronous STK push flow
Future<void> _processMobileMoneyPayment() async {
  // ✅ Immediate STK push
  final result = await ApiClient.initiatePayment(...);
  
  // ✅ Show STK dialog
  _showStkPushDialog(result);
  
  // ✅ Real-time polling (3s intervals)
  _startPaymentPolling();
}
```

**QR Payment (`qr_payment_widget.dart`):**
```dart
// ✅ Synchronous QR flow
// ✅ Generate QR instantly
// ✅ Poll for payment (short window)
// ✅ Instant enrollment on confirmation
```

### ⚠️ To Be Implemented (EFT/Bank Transfer)

**Required Features:**
1. Bank details display with copy buttons
2. Reference number generation
3. Long-running payment verification (24-72h)
4. Provisional enrollment status
5. Manual verification workflow for finance team
6. "Pay Later" option
7. Payment pending dashboard for users

---

## 10. Enrollment Status Flow

### Card Payment
```
ENROLLMENT_CREATED
    ↓
PAYMENT_INITIATED (seconds)
    ↓
PAYMENT_COMPLETED (seconds)
    ↓
ENROLLED (instant access) ✅
```

### EFT/Bank Transfer (Traditional)
```
ENROLLMENT_CREATED
    ↓
PENDING_PAYMENT (24-72 hours)
    ↓
PAYMENT_VERIFIED (manual)
    ↓
ENROLLED (access granted) ⏳
```

### EFT/Bank Transfer (Instant EFT)
```
ENROLLMENT_CREATED
    ↓
PENDING_PAYMENT (minutes)
    ↓
PAYMENT_COMPLETED (webhook)
    ↓
ENROLLED (instant access) ⚡
```

---

## 11. Optimization Recommendations

### For Card Payments (Already Good)
```dart
// ✅ Add retry logic for timeouts
try {
  await paymentService.processCardPayment(data);
} on TimeoutException {
  _showRetryDialog(); // IMPLEMENT THIS
}

// ✅ Add better error messages
if (error.contains('insufficient_funds')) {
  _showSpecificError('Card has insufficient funds');
} else if (error.contains('3d_secure')) {
  _showSpecificError('3D Secure authentication failed');
}
```

### For EFT/Bank Transfer (To Implement)
```dart
// ✅ Add push notifications for status changes
if (status == 'completed') {
  await NotificationService.showLocalNotification(
    title: 'Payment Confirmed',
    body: 'Your enrollment is now active!',
  );
}

// ✅ Add SMS reminders for pending payments
if (hoursElapsed > 24 && status == 'pending') {
  await SmsService.sendReminder(
    phone: user.phone,
    message: 'Complete your payment to secure your seat',
  );
}
```

---

## 12. Testing Scenarios

### Card Payment Testing
```dart
test('Card payment completes instantly', () async {
  // Arrange
  final cardData = {
    'number': '5531886652142950',
    'expiry': '12/30',
    'cvv': '123',
  };
  
  // Act
  final result = await paymentService.processCardPayment(cardData);
  
  // Assert - INSTANT
  expect(result['success'], true);
  expect(result['status'], 'completed');
  expect(enrollment.status, 'ENROLLED');
  expect(enrollment.access_granted, true);
});
```

### EFT/Bank Transfer Testing
```dart
test('EFT payment requires manual verification', () async {
  // Arrange
  final eftData = {
    'bank': 'FNB',
    'account_number': '123456789',
    'branch_code': '250655',
  };
  
  // Act
  final result = await paymentService.initiateEFTPayment(eftData);
  
  // Assert - DELAYED
  expect(result['status'], 'pending');
  expect(result['reference'], isNotEmpty);
  expect(enrollment.status, 'PENDING_PAYMENT');
  expect(enrollment.access_granted, false);
  
  // Simulate manual verification after 24h
  await paymentService.verifyBankTransfer(result['reference']);
  
  // Assert - AFTER VERIFICATION
  expect(enrollment.status, 'ENROLLED');
  expect(enrollment.access_granted, true);
});
```

---

## 13. Admin Dashboard Requirements

### Card Payment Dashboard
- Real-time transaction monitoring
- Instant success/failure metrics
- Automated reconciliation
- Refund processing (API-based)

### EFT/Bank Transfer Dashboard
- Pending payment queue
- Manual verification interface
- Reference number search
- Bank statement matching
- Bulk verification tools
- Expiry tracking (72h window)

---

## 14. Summary Table

| Feature | Card | EFT Traditional | Instant EFT |
|---------|------|----------------|-------------|
| **Speed** | Instant | 1-3 days | Instant |
| **Fees** | 2.5-3.5% | Low/None | 1-2% |
| **Access** | Immediate | After verification | Immediate |
| **Manual Work** | None | Required | None |
| **PCI Required** | ✅ Yes | ❌ No | ❌ No |
| **User Leaves App** | ❌ No | ✅ Yes | ⚠️ Redirect |
| **Best For** | Individual students | Corporate bulk | Cost-conscious |

---

## 15. Implementation Checklist

### Card Payment ✅ (COMPLETE)
- [x] Card input form with validation
- [x] Real-time payment processing
- [x] 3D Secure support
- [x] Instant enrollment activation
- [x] Success/error dialogs
- [x] Provider integration (Flutterwave)

### Mobile Money ✅ (COMPLETE)
- [x] Phone number input
- [x] Provider selection by country
- [x] STK push dialog
- [x] Real-time polling
- [x] Instant enrollment activation

### QR Payment ✅ (COMPLETE)
- [x] QR generation
- [x] QR scanner
- [x] Provider selection
- [x] Real-time verification
- [x] Instant enrollment activation

### EFT/Bank Transfer ⏳ (TODO)
- [ ] Bank details display widget
- [ ] Reference number generation
- [ ] Copy to clipboard functionality
- [ ] Provisional enrollment creation
- [ ] Long-running verification (72h)
- [ ] Manual verification admin interface
- [ ] Payment pending dashboard
- [ ] SMS/email reminders
- [ ] Bank statement matching
- [ ] Bulk verification tools

---

**Document Created:** March 13, 2026  
**Status:** ✅ Card/Mobile/QR Complete | ⏳ EFT/Bank Transfer Pending  
**Next Steps:** Implement EFT/Bank Transfer asynchronous flow
