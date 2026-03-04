import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

try:
    import django
    django.setup()
    
    from apps.payments import models
    
    print("Checking PaymentRefund model fields:")
    print("=" * 50)
    if hasattr(models, 'PaymentRefund'):
        for field in models.PaymentRefund._meta.get_fields():
            print(f"  {field.name} ({field.__class__.__name__})")
    else:
        print("  PaymentRefund model not found")
    
    print("\nChecking PaymentWebhookLog model fields:")
    print("=" * 50)
    if hasattr(models, 'PaymentWebhookLog'):
        for field in models.PaymentWebhookLog._meta.get_fields():
            print(f"  {field.name} ({field.__class__.__name__})")
    else:
        print("  PaymentWebhookLog model not found")
        
except Exception as e:
    print(f"Error: {e}")
