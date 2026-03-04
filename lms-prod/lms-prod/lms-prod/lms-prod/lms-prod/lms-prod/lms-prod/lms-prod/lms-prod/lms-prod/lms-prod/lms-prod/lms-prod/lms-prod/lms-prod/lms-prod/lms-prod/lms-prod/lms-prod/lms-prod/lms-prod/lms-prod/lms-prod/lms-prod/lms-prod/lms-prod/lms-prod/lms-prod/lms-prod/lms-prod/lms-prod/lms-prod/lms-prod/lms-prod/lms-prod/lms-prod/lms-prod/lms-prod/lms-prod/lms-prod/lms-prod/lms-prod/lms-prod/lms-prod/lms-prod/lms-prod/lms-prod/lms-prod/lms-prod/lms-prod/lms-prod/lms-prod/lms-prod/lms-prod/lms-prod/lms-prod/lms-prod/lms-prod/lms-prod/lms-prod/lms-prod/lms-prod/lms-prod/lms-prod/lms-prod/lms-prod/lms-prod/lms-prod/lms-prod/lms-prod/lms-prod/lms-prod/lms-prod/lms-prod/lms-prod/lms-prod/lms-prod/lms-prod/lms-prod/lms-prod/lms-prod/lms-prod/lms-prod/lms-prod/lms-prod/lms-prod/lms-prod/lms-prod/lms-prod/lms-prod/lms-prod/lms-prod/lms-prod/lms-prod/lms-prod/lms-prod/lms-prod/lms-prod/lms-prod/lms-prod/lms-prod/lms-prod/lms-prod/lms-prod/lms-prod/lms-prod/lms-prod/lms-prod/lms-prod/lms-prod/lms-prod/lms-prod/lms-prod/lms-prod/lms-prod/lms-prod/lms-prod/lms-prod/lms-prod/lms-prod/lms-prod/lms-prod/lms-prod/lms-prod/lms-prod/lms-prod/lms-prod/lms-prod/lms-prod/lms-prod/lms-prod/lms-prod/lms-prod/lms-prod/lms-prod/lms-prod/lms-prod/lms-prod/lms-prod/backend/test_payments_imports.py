import os
import sys

print("=" * 60)
print("Testing Payments App Imports")
print("=" * 60)

# Add project to path
project_root = r'C:\Users\HosiTech\lms-monorepo\backend'
sys.path.append(project_root)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

try:
    # Initialize Django
    import django
    django.setup()
    print("✓ Django setup successful")
    
    # Test 1: Import the views package
    print("\n1. Testing views package import...")
    from apps.payments import views
    print("   ✓ Imported views package")
    print(f"   Contents: {[x for x in dir(views) if not x.startswith('_')]}")
    
    # Test 2: Import specific views needed by urls.py
    print("\n2. Testing specific imports for urls.py...")
    from apps.payments.views import (
        AvailableProvidersView,
        InitiatePaymentView,
        VerifyPaymentView,
        PaymentCallbackView,
        RefundPaymentView,
        provider_webhook,
        country_webhook
    )
    print("   ✓ All urls.py imports successful")
    
    # Test 3: Check webhook functions have correct signatures
    print("\n3. Checking webhook function signatures...")
    import inspect
    provider_sig = inspect.signature(provider_webhook)
    country_sig = inspect.signature(country_webhook)
    print(f"   provider_webhook signature: {provider_sig}")
    print(f"   country_webhook signature: {country_sig}")
    
    # Test 4: Check view classes
    print("\n4. Checking view classes...")
    views_to_check = [
        AvailableProvidersView,
        InitiatePaymentView,
        VerifyPaymentView,
        PaymentCallbackView,
        RefundPaymentView
    ]
    for view in views_to_check:
        print(f"   ✓ {view.__name__} is available")
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
    
except ImportError as e:
    print(f"\n❌ IMPORT ERROR: {e}")
    import traceback
    traceback.print_exc()
except Exception as e:
    print(f"\n❌ GENERAL ERROR: {e}")
    import traceback
    traceback.print_exc()
