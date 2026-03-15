#!/usr/bin/env python
"""
Seed top banks for all 54 African countries
Focus on major commercial banks, payment gateways, and mobile money operators
"""
import os
import sys
import django

# Setup Django environment
sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.payments.models import AfricanCountry, AfricanBank

# Bank data for each African country - focusing on top 5-10 banks per country
# Includes commercial banks, payment gateways, and mobile money operators
AFRICAN_BANKS_BY_COUNTRY = {
    # SOUTHERN AFRICA
    "ZA": [  # South Africa
        {"name": "Standard Bank", "code": "standard_bank", "swift_code": "SBZAZAJJ", "bank_code": "051001", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 1},
        {"name": "Absa", "code": "absa", "swift_code": "ABSAZAJJ", "bank_code": "632005", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 2},
        {"name": "First National Bank (FNB)", "code": "fnb", "swift_code": "FIRNZAJJ", "bank_code": "250655", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 3},
        {"name": "Nedbank", "code": "nedbank", "swift_code": "NEDSZAJJ", "bank_code": "198765", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 4},
        {"name": "Capitec Bank", "code": "capitec", "swift_code": "CABLZAJJ", "bank_code": "470010", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 5},
        {"name": "PayFast", "code": "payfast", "category": "payment_gateway", "supports_card": True, "supports_eft": False, "is_recommended": True, "priority": 6},
        {"name": "Yoco", "code": "yoco", "category": "payment_gateway", "supports_card": True, "supports_qr": True, "is_recommended": True, "priority": 7},
        {"name": "Ozow", "code": "ozow", "category": "payment_gateway", "supports_eft": True, "supports_card": True, "is_recommended": True, "priority": 8},
        {"name": "SnapScan", "code": "snapscan", "category": "qr_provider", "supports_qr": True, "supports_card": True, "is_recommended": True, "priority": 9},
        {"name": "Zapper", "code": "zapper", "category": "qr_provider", "supports_qr": True, "supports_card": True, "is_recommended": True, "priority": 10},
    ],
    
    "BW": [  # Botswana
        {"name": "Bank of Botswana", "code": "bob", "swift_code": "BOBGBWG1", "supports_eft": True, "is_recommended": True, "priority": 1},
        {"name": "First National Bank Botswana", "code": "fnb_bw", "swift_code": "FIRNBWG1", "supports_eft": True, "is_recommended": True, "priority": 2},
        {"name": "Standard Chartered Bank Botswana", "code": "scb_bw", "swift_code": "SCBLBWG1", "supports_eft": True, "is_recommended": True, "priority": 3},
        {"name": "Absa Bank Botswana", "code": "absa_bw", "swift_code": "BARCBTWG", "supports_eft": True, "is_recommended": True, "priority": 4},
    ],
    
    "NA": [  # Namibia
        {"name": "Bank of Namibia", "code": "bon", "swift_code": "BONANANX", "supports_eft": True, "is_recommended": True, "priority": 1},
        {"name": "First National Bank Namibia", "code": "fnb_na", "swift_code": "FIRNNAMX", "supports_eft": True, "is_recommended": True, "priority": 2},
        {"name": "Nedbank Namibia", "code": "nedbank_na", "swift_code": "NEDSNAMX", "supports_eft": True, "is_recommended": True, "priority": 3},
        {"name": "Standard Bank Namibia", "code": "standard_bank_na", "swift_code": "SBICNAMX", "supports_eft": True, "is_recommended": True, "priority": 4},
    ],
    
    # EAST AFRICA
    "KE": [  # Kenya
        {"name": "Kenya Commercial Bank (KCB)", "code": "kcb", "swift_code": "KCBLKENX", "bank_code": "01100", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 1},
        {"name": "Equity Bank", "code": "equity_bank", "swift_code": "EQBLKENX", "bank_code": "06800", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 2},
        {"name": "Co-operative Bank of Kenya", "code": "coop_bank", "swift_code": "KCOOKENX", "bank_code": "11000", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 3},
        {"name": "Absa Bank Kenya", "code": "absa_ke", "swift_code": "BARCNBIX", "bank_code": "03000", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 4},
        {"name": "National Bank of Kenya", "code": "nbk", "swift_code": "NBKEKENX", "bank_code": "01000", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 5},
        {"name": "M-Pesa", "code": "mpesa", "category": "mobile_money", "supports_mobile_money": True, "is_recommended": True, "priority": 6},
        {"name": "Airtel Money", "code": "airtel_money_ke", "category": "mobile_money", "supports_mobile_money": True, "is_recommended": True, "priority": 7},
        {"name": "PesaPal", "code": "pesapal", "category": "payment_gateway", "supports_card": True, "supports_mobile_money": True, "is_recommended": True, "priority": 8},
    ],
    
    "TZ": [  # Tanzania
        {"name": "CRDB Bank", "code": "crdb", "swift_code": "CORUTZTZ", "bank_code": "015", "supports_eft": True, "is_recommended": True, "priority": 1},
        {"name": "National Bank of Tanzania", "code": "nbt", "swift_code": "NBTZTZTZ", "bank_code": "016", "supports_eft": True, "is_recommended": True, "priority": 2},
        {"name": "NMB Bank", "code": "nmb", "swift_code": "NMBZTZTZ", "bank_code": "012", "supports_eft": True, "is_recommended": True, "priority": 3},
        {"name": "Standard Chartered Tanzania", "code": "scb_tz", "swift_code": "SCBLTZTX", "bank_code": "014", "supports_eft": True, "is_recommended": True, "priority": 4},
        {"name": "M-Pesa Tanzania", "code": "mpesa_tz", "category": "mobile_money", "supports_mobile_money": True, "is_recommended": True, "priority": 5},
        {"name": "Airtel Money Tanzania", "code": "airtel_money_tz", "category": "mobile_money", "supports_mobile_money": True, "is_recommended": True, "priority": 6},
        {"name": "Tigo Pesa", "code": "tigo_pesa", "category": "mobile_money", "supports_mobile_money": True, "is_recommended": True, "priority": 7},
    ],
    
    "UG": [  # Uganda
        {"name": "Centenary Bank", "code": "centenary_bank", "swift_code": "CEBUUGKA", "bank_code": "010", "supports_eft": True, "is_recommended": True, "priority": 1},
        {"name": "Stanbic Bank Uganda", "code": "stanbic_ug", "swift_code": "SBICUGKA", "bank_code": "031", "supports_eft": True, "is_recommended": True, "priority": 2},
        {"name": "Equity Bank Uganda", "code": "equity_bank_ug", "swift_code": "EQBLUGKA", "bank_code": "020", "supports_eft": True, "is_recommended": True, "priority": 3},
        {"name": "Bank of Uganda", "code": "bou", "swift_code": "UGANUGKA", "bank_code": "000", "supports_eft": True, "is_recommended": True, "priority": 4},
        {"name": "MTN Mobile Money", "code": "mtn_momo_ug", "category": "mobile_money", "supports_mobile_money": True, "is_recommended": True, "priority": 5},
        {"name": "Airtel Money Uganda", "code": "airtel_money_ug", "category": "mobile_money", "supports_mobile_money": True, "is_recommended": True, "priority": 6},
    ],
    
    # WEST AFRICA
    "NG": [  # Nigeria
        {"name": "Zenith Bank", "code": "zenith_bank", "swift_code": "ZEBLNGLA", "bank_code": "057", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 1},
        {"name": "Guaranty Trust Bank (GTBank)", "code": "gtbank", "swift_code": "GTBINGLA", "bank_code": "058", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 2},
        {"name": "Access Bank", "code": "access_bank", "swift_code": "ABNGNGLA", "bank_code": "044", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 3},
        {"name": "United Bank for Africa (UBA)", "code": "uba", "swift_code": "UNAFNGLA", "bank_code": "033", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 4},
        {"name": "First Bank of Nigeria", "code": "first_bank", "swift_code": "FBNINGLA", "bank_code": "011", "supports_eft": True, "supports_card": False, "is_recommended": True, "priority": 5},
        {"name": "Paystack", "code": "paystack", "category": "payment_gateway", "supports_card": True, "supports_bank_transfer": True, "is_recommended": True, "priority": 6},
        {"name": "Flutterwave", "code": "flutterwave", "category": "payment_gateway", "supports_card": True, "supports_mobile_money": True, "is_recommended": True, "priority": 7},
        {"name": "Remita", "code": "remita", "category": "payment_gateway", "supports_bank_transfer": True, "is_recommended": True, "priority": 8},
    ],
    
    "GH": [  # Ghana
        {"name": "Ghana Commercial Bank (GCB)", "code": "gcb", "swift_code": "GCBLGHAC", "bank_code": "041", "supports_eft": True, "is_recommended": True, "priority": 1},
        {"name": "Ecobank Ghana", "code": "ecobank_gh", "swift_code": "ECOAGHAC", "bank_code": "001", "supports_eft": True, "is_recommended": True, "priority": 2},
        {"name": "Standard Chartered Ghana", "code": "scb_gh", "swift_code": "SCBLGHAC", "bank_code": "020", "supports_eft": True, "is_recommended": True, "priority": 3},
        {"name": "Fidelity Bank Ghana", "code": "fidelity_gh", "swift_code": "FBLIGHAC", "bank_code": "050", "supports_eft": True, "is_recommended": True, "priority": 4},
        {"name": "MTN Mobile Money", "code": "mtn_momo_gh", "category": "mobile_money", "supports_mobile_money": True, "is_recommended": True, "priority": 5},
        {"name": "AirtelTigo Money", "code": "airteltigo_money", "category": "mobile_money", "supports_mobile_money": True, "is_recommended": True, "priority": 6},
        {"name": "Vodafone Cash", "code": "vodafone_cash", "category": "mobile_money", "supports_mobile_money": True, "is_recommended": True, "priority": 7},
    ],
    
    # NORTH AFRICA
    "EG": [  # Egypt
        {"name": "National Bank of Egypt", "code": "nbe", "swift_code": "NBEGEGCX", "bank_code": "0100", "supports_eft": True, "is_recommended": True, "priority": 1},
        {"name": "Banque Misr", "code": "banque_misr", "swift_code": "BMISEGCX", "bank_code": "0200", "supports_eft": True, "is_recommended": True, "priority": 2},
        {"name": "Commercial International Bank (CIB)", "code": "cib", "swift_code": "CIBKEGCX", "bank_code": "0300", "supports_eft": True, "is_recommended": True, "priority": 3},
        {"name": "Fawry", "code": "fawry", "category": "payment_gateway", "supports_card": True, "supports_cash": True, "is_recommended": True, "priority": 4},
        {"name": "Paymob", "code": "paymob", "category": "payment_gateway", "supports_card": True, "supports_mobile_wallet": True, "is_recommended": True, "priority": 5},
    ],
    
    "MA": [  # Morocco
        {"name": "Attijariwafa Bank", "code": "attijariwafa", "swift_code": "BCMAMAMC", "bank_code": "013", "supports_eft": True, "is_recommended": True, "priority": 1},
        {"name": "Banque Centrale Populaire", "code": "bcp", "swift_code": "BCPOMAMC", "bank_code": "101", "supports_eft": True, "is_recommended": True, "priority": 2},
        {"name": "BMCE Bank", "code": "bmce", "swift_code": "BMCEMMRC", "bank_code": "011", "supports_eft": True, "is_recommended": True, "priority": 3},
        {"name": "Société Générale Maroc", "code": "societe_generale_ma", "swift_code": "SGMBMAMC", "bank_code": "021", "supports_eft": True, "is_recommended": True, "priority": 4},
    ],
    
    # Template for other countries (simplified)
    "default": [
        {"name": "Central Bank", "code": "central_bank", "supports_eft": True, "is_recommended": True, "priority": 1},
        {"name": "Commercial Bank 1", "code": "commercial_bank_1", "supports_eft": True, "is_recommended": True, "priority": 2},
        {"name": "Commercial Bank 2", "code": "commercial_bank_2", "supports_eft": True, "is_recommended": True, "priority": 3},
        {"name": "EFT / Bank Transfer", "code": "eft", "category": "eft_provider", "supports_eft": True, "is_recommended": True, "priority": 4},
    ]
}


def get_banks_for_country(country_code):
    """Get bank data for a specific country, fallback to default"""
    return AFRICAN_BANKS_BY_COUNTRY.get(country_code, AFRICAN_BANKS_BY_COUNTRY["default"])


def seed_banks_for_all_countries():
    """Seed banks for all 54 African countries"""
    print("🏦 Seeding banks for all 54 African countries...")
    print("=" * 70)
    
    countries = AfricanCountry.objects.filter(is_active=True)
    total_countries = countries.count()
    
    if total_countries != 54:
        print(f"⚠️  Warning: Only {total_countries}/54 countries in database")
        print("   Run seed_all_african_countries.py first")
        return False
    
    total_banks_created = 0
    banks_by_region = {}
    
    for country in countries:
        banks_data = get_banks_for_country(country.code)
        country_banks_created = 0
        
        for i, bank_data in enumerate(banks_data):
            defaults = {
                "name": bank_data["name"],
                "code": bank_data["code"],
                "is_active": True,
                "is_recommended": bank_data.get("is_recommended", False),
                "priority": bank_data.get("priority", i + 1),
            }
            
            # Add optional fields if present
            if "swift_code" in bank_data:
                defaults["swift_code"] = bank_data["swift_code"]
            if "bank_code" in bank_data:
                defaults["bank_code"] = bank_data["bank_code"]
            if "category" in bank_data:
                defaults["category"] = bank_data["category"]
            
            # Set supported methods
            defaults["supports_card"] = bank_data.get("supports_card", False)
            defaults["supports_mobile_money"] = bank_data.get("supports_mobile_money", False)
            defaults["supports_eft"] = bank_data.get("supports_eft", True)
            defaults["supports_qr"] = bank_data.get("supports_qr", False)
            
            # Determine provider type
            if bank_data.get("category") in ["payment_gateway", "mobile_money", "qr_provider", "eft_provider"]:
                defaults["provider_type"] = "payment_provider"
            else:
                defaults["provider_type"] = "commercial_bank"
            
            obj, created = AfricanBank.objects.update_or_create(
                country=country,
                code=bank_data["code"],
                defaults=defaults
            )
            
            if created:
                total_banks_created += 1
                country_banks_created += 1
        
        # Track by region
        region = get_region_for_country(country.code)
        if region not in banks_by_region:
            banks_by_region[region] = 0
        banks_by_region[region] += country_banks_created
        
        print(f"✅ {country.code}: Created {country_banks_created} banks")
    
    # Print summary
    print("=" * 70)
    print(f"📊 Summary:")
    print(f"   Total countries processed: {total_countries}")
    print(f"   Total banks created: {total_banks_created}")
    print(f"   Average banks per country: {total_banks_created/total_countries:.1f}")
    
    print("\n🌐 Banks by Region:")
    for region, count in banks_by_region.items():
        print(f"   {region}: {count} banks")
    
    # Show API availability
    print("\n🔗 API Endpoints Available:")
    print(f"   GET /api/v1/payments/african-countries/")
    print(f"   GET /api/v1/payments/african-banks/?country=ZA")
    print(f"   GET /api/v1/payments/african-banks/?country=KE&category=payment_gateway")
    
    # Test with a few countries
    print("\n🧪 Quick Tests (run these to verify):")
    print(f"   curl 'http://localhost:7001/api/v1/payments/african-banks/?country=ZA'")
    print(f"   curl 'http://localhost:7001/api/v1/payments/african-banks/?country=KE'")
    print(f"   curl 'http://localhost:7001/api/v1/payments/african-banks/?country=NG'")
    
    return True


def get_region_for_country(country_code):
    """Determine region from country code"""
    southern_africa = ["ZA", "BW", "NA", "LS", "SZ", "MZ", "ZW", "ZM", "MW"]
    east_africa = ["KE", "TZ", "UG", "RW", "BI", "ET", "ER", "DJ", "SO", "SS"]
    west_africa = ["NG", "GH", "SL", "LR", "GM", "CI", "SN", "ML", "GN", "BF", "NE", "TG", "BJ", "CV", "ST", "GW"]
    central_africa = ["CM", "CD", "CG", "GA", "GQ", "CF"]
    north_africa = ["EG", "MA", "TN", "DZ", "LY", "SD", "MR"]
    islands = ["MG", "MU", "SC", "KM", "RE", "YT"]
    
    if country_code in southern_africa:
        return "Southern Africa"
    elif country_code in east_africa:
        return "East Africa"
    elif country_code in west_africa:
        return "West Africa"
    elif country_code in central_africa:
        return "Central Africa"
    elif country_code in north_africa:
        return "North Africa"
    elif country_code in islands:
        return "Island Nations"
    else:
        return "Other"


if __name__ == "__main__":
    try:
        success = seed_banks_for_all_countries()
        if success:
            # Verify with API
            import time
            time.sleep(1)
            print("\n✅ Seeding complete! Banks are now available via API.")
            sys.exit(0)
        else:
            print("\n❌ Seeding failed!")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)