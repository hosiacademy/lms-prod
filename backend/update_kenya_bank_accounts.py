#!/usr/bin/env python
"""
Update Kenya Bank Account Details
Updates the Kenya company bank account with the correct details:
- Account Name: HOSI TECHNOLOGIES KENYA LIMITED
- KES Account: 05808133206350
- USD Account: 05808133201250
- Paybill: 542542
"""
import os
import sys
import django

# Setup Django environment
sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.payments.models import CompanyBankAccount, AfricanCountry

def update_kenya_accounts():
    """Update Kenya company bank accounts"""
    print("=" * 60)
    print("UPDATING KENYA BANK ACCOUNT DETAILS")
    print("=" * 60)
    
    # Get Kenya country object
    try:
        kenya = AfricanCountry.objects.get(code='KE')
        print(f"✓ Found Kenya country record")
    except AfricanCountry.DoesNotExist:
        print("✗ Kenya country record not found!")
        return False
    
    # Account 1: KES Account
    print("\n1. Updating KES Account...")
    kes_account, created = CompanyBankAccount.objects.update_or_create(
        country=kenya,
        bank_name="Kenya Commercial Bank (KCB)",
        account_number="05808133206350",
        defaults={
            "branch_code": "01100",
            "account_name": "HOSI TECHNOLOGIES KENYA LIMITED",
            "account_type": "Current Account",
            "currency": "KES",
            "is_default": True,
            "is_active": True,
            "priority": 1,
            "notes": "Primary Kenyan business account - KES Account"
        }
    )
    if created:
        print("   ✓ Created KES account")
    else:
        print("   ✓ Updated KES account")
    
    # Account 2: USD Account
    print("\n2. Updating USD Account...")
    usd_account, created = CompanyBankAccount.objects.update_or_create(
        country=kenya,
        bank_name="Kenya Commercial Bank (KCB)",
        account_number="05808133201250",
        defaults={
            "branch_code": "01100",
            "account_name": "HOSI TECHNOLOGIES KENYA LIMITED",
            "account_type": "Current Account",
            "currency": "USD",
            "is_default": False,
            "is_active": True,
            "priority": 2,
            "notes": "USD Account for international payments"
        }
    )
    if created:
        print("   ✓ Created USD account")
    else:
        print("   ✓ Updated USD account")
    
    # Account 3: M-Pesa Paybill
    print("\n3. Updating M-Pesa Paybill...")
    mpesa_account, created = CompanyBankAccount.objects.update_or_create(
        country=kenya,
        bank_name="M-Pesa (Safaricom)",
        account_number="542542",
        defaults={
            "branch_code": "542542",
            "account_name": "HOSI TECHNOLOGIES KENYA LIMITED",
            "account_type": "Paybill",
            "currency": "KES",
            "is_default": False,
            "is_active": True,
            "priority": 3,
            "notes": "M-Pesa Paybill 542542 for mobile money payments"
        }
    )
    if created:
        print("   ✓ Created M-Pesa Paybill account")
    else:
        print("   ✓ Updated M-Pesa Paybill account")
    
    # Display summary
    print("\n" + "=" * 60)
    print("KENYA BANK ACCOUNTS SUMMARY")
    print("=" * 60)
    
    accounts = CompanyBankAccount.objects.filter(country=kenya, is_active=True)
    print(f"\nTotal active accounts: {accounts.count()}")
    
    for acc in accounts:
        print(f"\n{acc.bank_name}")
        print(f"  Account Name: {acc.account_name}")
        print(f"  Account Number: {acc.account_number}")
        print(f"  Branch Code: {acc.branch_code}")
        print(f"  Currency: {acc.currency}")
        print(f"  Type: {acc.account_type}")
        print(f"  Default: {acc.is_default}")
        print(f"  Priority: {acc.priority}")
    
    print("\n" + "=" * 60)
    print("✓ KENYA BANK ACCOUNTS UPDATED SUCCESSFULLY")
    print("=" * 60)
    
    return True

if __name__ == '__main__':
    success = update_kenya_accounts()
    sys.exit(0 if success else 1)
