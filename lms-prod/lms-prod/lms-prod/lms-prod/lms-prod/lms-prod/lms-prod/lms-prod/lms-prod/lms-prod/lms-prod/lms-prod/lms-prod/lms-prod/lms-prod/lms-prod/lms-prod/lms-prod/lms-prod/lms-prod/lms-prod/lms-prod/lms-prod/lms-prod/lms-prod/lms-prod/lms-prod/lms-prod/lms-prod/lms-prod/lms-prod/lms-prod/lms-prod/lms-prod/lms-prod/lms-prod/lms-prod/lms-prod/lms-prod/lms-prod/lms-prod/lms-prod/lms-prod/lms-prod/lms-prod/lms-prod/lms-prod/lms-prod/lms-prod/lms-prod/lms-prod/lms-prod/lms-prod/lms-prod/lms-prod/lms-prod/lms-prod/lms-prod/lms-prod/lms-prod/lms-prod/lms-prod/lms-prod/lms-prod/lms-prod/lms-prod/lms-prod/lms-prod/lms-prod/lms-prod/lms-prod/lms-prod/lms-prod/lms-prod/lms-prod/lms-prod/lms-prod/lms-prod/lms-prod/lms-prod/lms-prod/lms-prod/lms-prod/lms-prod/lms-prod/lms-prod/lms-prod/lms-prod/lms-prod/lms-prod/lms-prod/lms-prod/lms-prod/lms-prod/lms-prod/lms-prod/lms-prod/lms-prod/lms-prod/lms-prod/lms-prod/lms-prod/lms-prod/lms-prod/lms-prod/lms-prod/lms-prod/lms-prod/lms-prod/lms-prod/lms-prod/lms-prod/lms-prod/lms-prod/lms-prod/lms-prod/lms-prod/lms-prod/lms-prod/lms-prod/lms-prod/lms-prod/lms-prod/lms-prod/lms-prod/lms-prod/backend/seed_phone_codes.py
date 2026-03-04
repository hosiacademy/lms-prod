from apps.localization.models import Country

african_phone_codes = {
    'DZ': '+213', 'AO': '+244', 'BJ': '+229', 'BW': '+267', 'BF': '+226',
    'BI': '+257', 'CM': '+237', 'CV': '+238', 'CF': '+236', 'TD': '+235',
    'KM': '+269', 'CG': '+242', 'CD': '+243', 'DJ': '+253', 'EG': '+20',
    'GQ': '+240', 'ER': '+291', 'SZ': '+268', 'ET': '+251', 'GA': '+241',
    'GM': '+220', 'GH': '+233', 'GN': '+224', 'GW': '+245', 'CI': '+225',
    'KE': '+254', 'LS': '+266', 'LR': '+231', 'LY': '+218', 'MG': '+261',
    'MW': '+265', 'ML': '+223', 'MR': '+222', 'MU': '+230', 'MA': '+212',
    'MZ': '+258', 'NA': '+264', 'NE': '+227', 'NG': '+234', 'RW': '+250',
    'ST': '+239', 'SN': '+221', 'SC': '+248', 'SL': '+232', 'SO': '+252',
    'ZA': '+27', 'SS': '+211', 'SD': '+249', 'TZ': '+255', 'TG': '+228',
    'TN': '+216', 'UG': '+256', 'ZM': '+260', 'ZW': '+263'
}

for code, phone_code in african_phone_codes.items():
    country = Country.objects.filter(code=code).first()
    if country:
        country.phone_code = phone_code
        country.save()
        print(f"Updated {country.name} with {phone_code}")
    else:
        print(f"Country {code} not found")
