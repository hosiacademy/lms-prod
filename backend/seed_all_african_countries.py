#!/usr/bin/env python
"""
Seed complete African countries data - All 54 countries
"""
import os
import sys
import django


# Setup Django environment
sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.payments.models import AfricanCountry

# Complete list of all 54 African countries with currency data
ALL_AFRICAN_COUNTRIES = [
    # Southern Africa
    {"code": "ZA", "name": "South Africa", "currency_code": "ZAR", "currency_symbol": "R", "priority": 1},
    {"code": "BW", "name": "Botswana", "currency_code": "BWP", "currency_symbol": "P", "priority": 2},
    {"code": "NA", "name": "Namibia", "currency_code": "NAD", "currency_symbol": "N$", "priority": 3},
    {"code": "LS", "name": "Lesotho", "currency_code": "LSL", "currency_symbol": "L", "priority": 4},
    {"code": "SZ", "name": "Eswatini", "currency_code": "SZL", "currency_symbol": "L", "priority": 5},
    {"code": "MZ", "name": "Mozambique", "currency_code": "MZN", "currency_symbol": "MT", "priority": 6},
    {"code": "ZW", "name": "Zimbabwe", "currency_code": "USD", "currency_symbol": "$", "priority": 7},
    {"code": "ZM", "name": "Zambia", "currency_code": "ZMW", "currency_symbol": "ZK", "priority": 8},
    {"code": "MW", "name": "Malawi", "currency_code": "MWK", "currency_symbol": "MK", "priority": 9},
    
    # East Africa
    {"code": "KE", "name": "Kenya", "currency_code": "KES", "currency_symbol": "KSh", "priority": 10},
    {"code": "TZ", "name": "Tanzania", "currency_code": "TZS", "currency_symbol": "TSh", "priority": 11},
    {"code": "UG", "name": "Uganda", "currency_code": "UGX", "currency_symbol": "USh", "priority": 12},
    {"code": "RW", "name": "Rwanda", "currency_code": "RWF", "currency_symbol": "FRw", "priority": 13},
    {"code": "BI", "name": "Burundi", "currency_code": "BIF", "currency_symbol": "FBu", "priority": 14},
    {"code": "ET", "name": "Ethiopia", "currency_code": "ETB", "currency_symbol": "Br", "priority": 15},
    {"code": "ER", "name": "Eritrea", "currency_code": "ERN", "currency_symbol": "Nfk", "priority": 16},
    {"code": "DJ", "name": "Djibouti", "currency_code": "DJF", "currency_symbol": "Fdj", "priority": 17},
    {"code": "SO", "name": "Somalia", "currency_code": "SOS", "currency_symbol": "Sh", "priority": 18},
    {"code": "SS", "name": "South Sudan", "currency_code": "SSP", "currency_symbol": "£", "priority": 19},
    
    # West Africa - English Speaking
    {"code": "NG", "name": "Nigeria", "currency_code": "NGN", "currency_symbol": "₦", "priority": 20},
    {"code": "GH", "name": "Ghana", "currency_code": "GHS", "currency_symbol": "₵", "priority": 21},
    {"code": "SL", "name": "Sierra Leone", "currency_code": "SLL", "currency_symbol": "Le", "priority": 22},
    {"code": "LR", "name": "Liberia", "currency_code": "LRD", "currency_symbol": "$", "priority": 23},
    {"code": "GM", "name": "Gambia", "currency_code": "GMD", "currency_symbol": "D", "priority": 24},
    
    # West Africa - French Speaking
    {"code": "CI", "name": "Côte d'Ivoire", "currency_code": "XOF", "currency_symbol": "CFA", "priority": 25},
    {"code": "SN", "name": "Senegal", "currency_code": "XOF", "currency_symbol": "CFA", "priority": 26},
    {"code": "ML", "name": "Mali", "currency_code": "XOF", "currency_symbol": "CFA", "priority": 27},
    {"code": "GN", "name": "Guinea", "currency_code": "GNF", "currency_symbol": "FG", "priority": 28},
    {"code": "BF", "name": "Burkina Faso", "currency_code": "XOF", "currency_symbol": "CFA", "priority": 29},
    {"code": "NE", "name": "Niger", "currency_code": "XOF", "currency_symbol": "CFA", "priority": 30},
    {"code": "TG", "name": "Togo", "currency_code": "XOF", "currency_symbol": "CFA", "priority": 31},
    {"code": "BJ", "name": "Benin", "currency_code": "XOF", "currency_symbol": "CFA", "priority": 32},
    
    # West Africa - Others
    {"code": "CV", "name": "Cape Verde", "currency_code": "CVE", "currency_symbol": "$", "priority": 33},
    {"code": "ST", "name": "São Tomé and Príncipe", "currency_code": "STN", "currency_symbol": "Db", "priority": 34},
    {"code": "GW", "name": "Guinea-Bissau", "currency_code": "XOF", "currency_symbol": "CFA", "priority": 35},
    
    # Central Africa
    {"code": "CM", "name": "Cameroon", "currency_code": "XAF", "currency_symbol": "FCFA", "priority": 36},
    {"code": "CD", "name": "DR Congo", "currency_code": "CDF", "currency_symbol": "FC", "priority": 37},
    {"code": "CG", "name": "Republic of the Congo", "currency_code": "XAF", "currency_symbol": "FCFA", "priority": 38},
    {"code": "GA", "name": "Gabon", "currency_code": "XAF", "currency_symbol": "FCFA", "priority": 39},
    {"code": "GQ", "name": "Equatorial Guinea", "currency_code": "XAF", "currency_symbol": "FCFA", "priority": 40},
    {"code": "CF", "name": "Central African Republic", "currency_code": "XAF", "currency_symbol": "FCFA", "priority": 41},
    
    # North Africa
    {"code": "EG", "name": "Egypt", "currency_code": "EGP", "currency_symbol": "£", "priority": 42},
    {"code": "MA", "name": "Morocco", "currency_code": "MAD", "currency_symbol": "DH", "priority": 43},
    {"code": "TN", "name": "Tunisia", "currency_code": "TND", "currency_symbol": "د.ت", "priority": 44},
    {"code": "DZ", "name": "Algeria", "currency_code": "DZD", "currency_symbol": "د.ج", "priority": 45},
    {"code": "LY", "name": "Libya", "currency_code": "LYD", "currency_symbol": "ل.د", "priority": 46},
    {"code": "SD", "name": "Sudan", "currency_code": "SDG", "currency_symbol": "ج.س.", "priority": 47},
    {"code": "MR", "name": "Mauritania", "currency_code": "MRU", "currency_symbol": "UM", "priority": 48},
    
    # Island Nations
    {"code": "MG", "name": "Madagascar", "currency_code": "MGA", "currency_symbol": "Ar", "priority": 49},
    {"code": "MU", "name": "Mauritius", "currency_code": "MUR", "currency_symbol": "₨", "priority": 50},
    {"code": "SC", "name": "Seychelles", "currency_code": "SCR", "currency_symbol": "₨", "priority": 51},
    {"code": "KM", "name": "Comoros", "currency_code": "KMF", "currency_symbol": "CF", "priority": 52},
    {"code": "RE", "name": "Réunion", "currency_code": "EUR", "currency_symbol": "€", "priority": 53},
    {"code": "YT", "name": "Mayotte", "currency_code": "EUR", "currency_symbol": "€", "priority": 54},
]


def seed_all_countries():
    """Seed all 54 African countries into the database"""
    print("🌍 Seeding all 54 African countries...")
    print("=" * 60)
    
    created = 0
    updated = 0
    
    for country_data in ALL_AFRICAN_COUNTRIES:
        obj, created_flag = AfricanCountry.objects.update_or_create(
            code=country_data["code"],
            defaults={
                "name": country_data["name"],
                "currency_code": country_data["currency_code"],
                "currency_symbol": country_data["currency_symbol"],
                "is_active": True,
                "priority": country_data["priority"]
            }
        )
        
        if created_flag:
            created += 1
            print(f"✅ Created: {country_data['code']} - {country_data['name']}")
        else:
            updated += 1
            print(f"↻ Updated: {country_data['code']} - {country_data['name']}")
    
    total_count = AfricanCountry.objects.count()
    print("=" * 60)
    print(f"📊 Summary:")
    print(f"   Total countries in database: {total_count}")
    print(f"   Newly created: {created}")
    print(f"   Updated: {updated}")
    print(f"   Target: 54 African countries")
    
    if total_count == 54:
        print("🎉 SUCCESS: All 54 African countries are now in the database!")
    else:
        print(f"⚠️  WARNING: Only {total_count}/54 countries in database")
    
    # Display grouped by region
    print("\n🌐 Countries by Region:")
    regions = {
        "Southern Africa": ["ZA", "BW", "NA", "LS", "SZ", "MZ", "ZW", "ZM", "MW"],
        "East Africa": ["KE", "TZ", "UG", "RW", "BI", "ET", "ER", "DJ", "SO", "SS"],
        "West Africa (English)": ["NG", "GH", "SL", "LR", "GM"],
        "West Africa (French)": ["CI", "SN", "ML", "GN", "BF", "NE", "TG", "BJ", "CV", "ST", "GW"],
        "Central Africa": ["CM", "CD", "CG", "GA", "GQ", "CF"],
        "North Africa": ["EG", "MA", "TN", "DZ", "LY", "SD", "MR"],
        "Island Nations": ["MG", "MU", "SC", "KM", "RE", "YT"],
    }
    
    for region, codes in regions.items():
        existing = AfricanCountry.objects.filter(code__in=codes)
        print(f"   {region}: {existing.count()}/{len(codes)} countries")
    
    return True


if __name__ == "__main__":
    try:
        success = seed_all_countries()
        if success:
            sys.exit(0)
        else:
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)