#!/usr/bin/env python
"""
Setup Company Bank Accounts for multi-country EFT payments
Creates default bank accounts for key African countries
"""
import os
import sys
import django

# Setup Django environment
sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.payments.models import CompanyBankAccount, AfricanCountry

# Bank account configuration per country
# Format: country_code -> [(bank_details_dict), ...]
COMPANY_ACCOUNTS = {
    "ZA": [  # South Africa - main account
        {
            "bank_name": "FNB Business",
            "branch_code": "250655",
            "account_number": "123456789",
            "account_name": "HosiTech LMS (Pty) Ltd",
            "account_type": "Current Account",
            "currency": "ZAR",
            "is_default": True,
            "is_active": True,
            "priority": 1,
            "notes": "Primary South African business account"
        },
    ],
    "KE": [  # Kenya - HOSI TECHNOLOGIES KENYA LIMITED
        {
            "bank_name": "Kenya Commercial Bank (KCB)",
            "branch_code": "01100",
            "account_number": "05808133206350",
            "account_name": "HOSI TECHNOLOGIES KENYA LIMITED",
            "account_type": "Current Account",
            "currency": "KES",
            "is_default": True,
            "is_active": True,
            "priority": 1,
            "notes": "Primary Kenyan business account - KES Account"
        },
        {
            "bank_name": "Kenya Commercial Bank (KCB)",
            "branch_code": "01100",
            "account_number": "05808133201250",
            "account_name": "HOSI TECHNOLOGIES KENYA LIMITED",
            "account_type": "Current Account",
            "currency": "USD",
            "is_default": False,
            "is_active": True,
            "priority": 2,
            "notes": "USD Account for international payments"
        },
        {
            "bank_name": "M-Pesa (Safaricom)",
            "branch_code": "542542",
            "account_number": "542542",
            "account_name": "HOSI TECHNOLOGIES KENYA LIMITED",
            "account_type": "Paybill",
            "currency": "KES",
            "is_default": False,
            "is_active": True,
            "priority": 3,
            "notes": "M-Pesa Paybill 542542 for mobile money payments"
        },
    ],
    "NG": [  # Nigeria
        {
            "bank_name": "Zenith Bank",
            "branch_code": "057",
            "account_number": "101112131",
            "account_name": "HosiTech West Africa Ltd",
            "account_type": "Current Account",
            "currency": "NGN",
            "is_default": True,
            "is_active": True,
            "priority": 1,
            "notes": "Primary Nigerian business account"
        },
    ],
    "GH": [  # Ghana
        {
            "bank_name": "Ghana Commercial Bank (GCB)",
            "branch_code": "041",
            "account_number": "141516171",
            "account_name": "HosiTech Ghana Ltd",
            "account_type": "Current Account",
            "currency": "GHS",
            "is_default": True,
            "is_active": True,
            "priority": 1,
            "notes": "Primary Ghanaian business account"
        },
    ],
    "BW": [  # Botswana
        {
            "bank_name": "First National Bank Botswana",
            "branch_code": "FIRNBWG1",
            "account_number": "181920212",
            "account_name": "HosiTech Botswana Ltd",
            "account_type": "Current Account",
            "currency": "BWP",
            "is_default": True,
            "is_active": True,
            "priority": 1,
            "notes": "Primary Botswana business account"
        },
    ],
    "TZ": [  # Tanzania
        {
            "bank_name": "CRDB Bank",
            "branch_code": "015",
            "account_number": "222324252",
            "account_name": "HosiTech Tanzania Ltd",
            "account_type": "Current Account",
            "currency": "TZS",
            "is_default": True,
            "is_active": True,
            "priority": 1,
            "notes": "Primary Tanzanian business account"
        },
    ],
    "ZW": [  # Zimbabwe
        {
            "bank_name": "CBZ Bank",
            "branch_code": "001",
            "account_number": "262728293",
            "account_name": "HosiTech Zimbabwe Ltd",
            "account_type": "Current Account",
            "currency": "USD",
            "is_default": True,
            "is_active": True,
            "priority": 1,
            "notes": "Primary Zimbabwe business account (USD)"
        },
    ],
    "MZ": [  # Mozambique
        {
            "bank_name": "Banco Comercial e de Investimentos",
            "branch_code": "001",
            "account_number": "303132333",
            "account_name": "HosiTech Mozambique Ltd",
            "account_type": "Current Account",
            "currency": "MZN",
            "is_default": True,
            "is_active": True,
            "priority": 1,
            "notes": "Primary Mozambique business account"
        },
    ],
    "NA": [  # Namibia
        {
            "bank_name": "First National Bank Namibia",
            "branch_code": "FIRNNAMX",
            "account_number": "343536373",
            "account_name": "HosiTech Namibia Ltd",
            "account_type": "Current Account",
            "currency": "NAD",
            "is_default": True,
            "is_active": True,
            "priority": 1,
            "notes": "Primary Namibian business account"
        },
    ],
}

def setup_company_bank_accounts():
    """Create company bank accounts for supported countries"""
    print("Setting up company bank accounts...")
    
    created_count = 0
    updated_count = 0
    
    for country_code, accounts in COMPANY_ACCOUNTS.items():
        try:
            country = AfricanCountry.objects.get(code=country_code)
        except AfricanCountry.DoesNotExist:
            print(f"  ⚠️  Skipping {country_code}: Country not found")
            continue
        
        for account_data in accounts:
            # Check if account already exists
            existing = CompanyBankAccount.objects.filter(
                country=country,
                account_number=account_data['account_number']
            ).first()
            
            if existing:
                # Update existing account
                for key, value in account_data.items():
                    setattr(existing, key, value)
                existing.save()
                updated_count += 1
                print(f"  ↗ Updated {country.name}: {account_data['bank_name']}")
            else:
                # Create new account
                CompanyBankAccount.objects.create(
                    country=country,
                    **account_data
                )
                created_count += 1
                print(f"  ✓ Created {country.name}: {account_data['bank_name']}")
    
    print(f"\n✅ Setup complete:")
    print(f"   Created: {created_count} accounts")
    print(f"   Updated: {updated_count} accounts")
    print(f"   Total active accounts: {CompanyBankAccount.objects.filter(is_active=True).count()}")
    
    # Set environment reminder
    print("\n📝 IMPORTANT: Update environment variables in backend/.env:")
    print("   # Delete these lines if using database-stored accounts:")
    print("   # COMPANY_BANK_NAME=FNB Business")
    print("   # COMPANY_ACCOUNT_NUMBER=123456789")
    print("   # COMPANY_ACCOUNT_NAME=HosiTech LMS (Pty) Ltd")
    print("   # COMPANY_BRANCH_CODE=250655")
    print("\n   The system will use country-specific accounts from the database.")

if __name__ == "__main__":
    setup_company_bank_accounts()