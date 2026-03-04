# Error Fixes Summary

## Issues Fixed

### 1. AICERTS Images - Double-Proxying (403 Forbidden) ✅

**Problem**: Images were being proxied twice:
1. Backend proxied: `/api/v1/courses/masterclasses/proxy/image/?url=https://www.aicerts.ai/...`
2. Frontend proxied again: `/api/v1/courses/masterclasses/proxy/image/?url=http://154.66.211.3:7000/api/v1/courses/masterclasses/proxy/image/?url=...`

**Fixes Applied**:

#### Backend Fix (`backend/apps/aicerts_courses/views.py`)
```python
def proxy_url(url):
    """Returns RELATIVE paths (starting with /) to avoid double-proxying."""
    if not url:
        return None
    if 'aicerts.ai' in url:
        proxy_path = "/api/v1/courses/masterclasses/proxy/image/"
        encoded_url = urllib.parse.quote(url)
        # Return RELATIVE URL (not absolute)
        final_url = f"{proxy_path}?url={encoded_url}"
        if url.lower().endswith('.svg'):
            final_url += "&format=svg"
        return final_url
    return url
```

**Changed**: Removed `settings.SITE_URL` prefix - now returns `/api/v1/...` instead of `http://154.66.211.3:7000/api/v1/...`

#### Frontend Fix (`frontend/lib/src/core/services/aicerts_image_service.dart`)
```dart
static String? proxyImageUrl(String? url, {bool forceSvg = false}) {
  if (url == null || url.isEmpty) return null;

  // Already proxied - return as is (prevent double-proxying)
  if (url.contains('/proxy/image/')) {
    return url;
  }
  // ... rest of logic
}
```

**Changed**: Added check for already-proxied URLs at the top of the function.

---

### 2. Payment Logos - External CDN Failures (ERR_NAME_NOT_RESOLVED) ✅

**Problem**: Payment logos were loading from external CDNs:
- `logo.clearbit.com/*` - DNS resolution failures
- `upload.wikimedia.org/*` - 404 errors for some logos

**Fix Applied** (`frontend/lib/src/presentation/pages/onboarding/widgets/sections/payment_methods_marquee.dart`):

**Changed**: From external URLs to local assets:
```dart
// OLD (external URLs - failing)
static const _logoUrls = [
  'https://logo.clearbit.com/payfast.io',
  'https://upload.wikimedia.org/...',
  // ...
];

// NEW (local assets - reliable)
static const _logoAssets = [
  'assets/images/payments/stripe.png',
  'assets/images/payments/paypal.png',
  'assets/images/payments/paystack.png',
  'assets/images/payments/visa_mastercard.png',
  'assets/images/payments/mpesa.png',
  'assets/images/payments/mtn.png',
  'assets/images/payments/vodacom.png',
  'assets/images/payments/payfast.png',
  'assets/images/payments/pesapal.png',
  'assets/images/payments/remita.png',
  'assets/images/payments/fawry.png',
  'assets/images/payments/flutterwave.png',
  'assets/images/payments/chipper.png',
  'assets/images/payments/airtel.png',
  'assets/images/payments/orange.png',
  'assets/images/payments/interswitch.png',
  'assets/images/payments/paymob.png',
  'assets/images/payments/snapscan.png',
];
```

**Also Changed**: 
- `Image.network()` → `Image.asset()`
- Removed stateful error handling (assets are guaranteed to exist)

---

### 3. index.css 404 Error ⚠️

**Problem**: Browser requesting `index.css` which doesn't exist.

**Cause**: This is from an **old cached build**. The current `web/index.html` doesn't reference `index.css`.

**Solution**: 
1. Clear browser cache (Ctrl+Shift+Delete)
2. Hard refresh (Ctrl+F5 or Cmd+Shift+R)
3. Or deploy new build which will have correct HTML

---

## Deployment Steps

### 1. Restart Backend (Django)
```bash
cd /home/tk/lms-prod/backend
# Restart Django server
sudo systemctl restart lms-backend
# OR if running manually:
pkill -f "python manage.py runserver"
python manage.py runserver 0.0.0.0:7000
```

### 2. Rebuild Frontend (Flutter Web)
```bash
cd /home/tk/lms-prod/frontend
flutter clean
flutter build web --release
```

### 3. Clear Browser Cache
- **Chrome/Edge**: Ctrl+Shift+Delete → Clear cached images
- **Firefox**: Ctrl+Shift+Delete → Clear cached web content
- **Hard Refresh**: Ctrl+F5 (Windows) or Cmd+Shift+R (Mac)

---

## Files Modified

| File | Change | Status |
|------|--------|--------|
| `backend/apps/aicerts_courses/views.py` | Return relative proxy URLs | ✅ Fixed |
| `frontend/lib/src/core/services/aicerts_image_service.dart` | Detect already-proxied URLs | ✅ Fixed |
| `frontend/lib/src/presentation/pages/onboarding/widgets/sections/payment_methods_marquee.dart` | Use local assets | ✅ Fixed |

---

## Expected Results After Fix

### ✅ Working
- AICERTS course images display in all pathways
- Payment logos load from local assets (no CDN failures)
- No more 403 Forbidden errors on image proxy
- No more ERR_NAME_NOT_RESOLVED for payment logos

### ⚠️ May Still Appear (Old Cache)
- `index.css` 404 - clear browser cache
- Old Wikimedia/Clearbit logo errors - clear browser cache

---

## Testing Checklist

After deployment, verify:

- [ ] Featured AICERTS Courses section shows images
- [ ] Custom Selection pathway shows course images
- [ ] Industry Training pathway shows course images  
- [ ] Masterclasses pathway shows course images
- [ ] Payment logos marquee displays all 18 payment methods
- [ ] No 403 errors in browser console
- [ ] No ERR_NAME_NOT_RESOLVED errors
- [ ] No double-proxy URLs in network tab

---

## Network Tab - What to Look For

### ✅ Correct (After Fix)
```
GET /api/v1/courses/masterclasses/proxy/image/?url=https%3A%2F%2Fwww.aicerts.ai%2Fwp-content%2Fuploads%2F2024%2F02%2FAIC_AI-Architect.svg&format=svg
Status: 200 OK
```

### ❌ Wrong (Before Fix - Double-Proxy)
```
GET /api/v1/courses/masterclasses/proxy/image/?url=http%3A%2F%2F154.66.211.3%3A7000%2Fapi%2Fv1%2Fcourses%2Fmasterclasses%2Fproxy%2Fimage%2F%3Furl%3Dhttps%253A%2F%2Fwww.aicerts.ai%2F...
Status: 403 Forbidden
```

---

## Related Documentation

- [AICERTS Image Implementation](./AICERTS_IMAGE_IMPLEMENTATION.md)
- [AICERTS Images All Pathways](./AICERTS_IMAGES_ALL_PATHWAYS.md)
