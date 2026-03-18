"""
Seed realistic student profile data for ALL users so full enrollment walkthrough can be tested.
Uses authentic African names, phone numbers, addresses, ID formats, banks, etc.
"""
import random
from datetime import date
from apps.learner_portal.models import StudentProfile
from apps.localization.models import Country, State, City
from django.contrib.auth import get_user_model

User = get_user_model()

# ============================================================
# LOCATION LOOKUPS (from DB)
# ============================================================
sa  = Country.objects.get(id=1)   # South Africa
zw  = Country.objects.get(id=2)   # Zimbabwe
ke  = Country.objects.get(id=11)  # Kenya
zm  = Country.objects.get(id=6)   # Zambia
ng  = Country.objects.get(id=25)  # Nigeria
gh  = Country.objects.get(id=26)  # Ghana

gauteng  = State.objects.get(id=1)
w_cape   = State.objects.get(id=2)
kzn      = State.objects.get(id=3)
e_cape   = State.objects.get(id=4)
harare_s = State.objects.get(id=10)
nairobi_s= State.objects.get(name='Nairobi') if State.objects.filter(name='Nairobi').exists() else State.objects.get(id=57)
lusaka_s = State.objects.get(id=37)

jhb   = City.objects.get(id=1)
pta   = City.objects.get(id=2)
cpt   = City.objects.get(id=6)
dbn   = City.objects.get(id=10)
byo   = City.objects.get(id=29)

# ============================================================
# REALISTIC STUDENT DATA CATALOGUE
# Each entry maps to a real student persona with all fields
# ============================================================
STUDENT_DATA = {
    # ---- Key test account used for walkthrough ----
    'richard.masukume@hosiacademy.co.za': {
        'first_name': 'Richard', 'last_name': 'Masukume',
        'phone': '+27823456789',
        'id_number': '9203145800084',
        'date_of_birth': date(1992, 3, 14),
        'gender': 'male',
        'address': '47 Berea Road, Berea',
        'postal_code': '2198',
        'country': sa, 'state': gauteng, 'city': jhb,
        'employer': 'Hosi Technologies Africa',
        'job_title': 'AI Solutions Consultant',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'University of the Witwatersrand',
        'qualification_year': '2014',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Zimbabwean',
        'emergency_contact_name': 'Tendai Masukume',
        'emergency_contact_phone': '+27834567890',
        'emergency_contact_relationship': 'Spouse',
        'bank_name': 'Standard Bank',
        'bank_account_number': '123456789',
        'bank_branch_code': '051001',
        'bank_account_type': 'cheque',
        'bank_account_holder_name': 'Richard Masukume',
        'mobile_money_number': '+27823456789',
        'mobile_money_provider': 'MTN',
        'preferred_payment_provider': 'paystack',
        'preferred_payment_method': 'card',
    },
    'mazandotakawira@gmail.com': {
        'first_name': 'Takawira', 'last_name': 'Mazando',
        'phone': '+263773456789',
        'id_number': '92-034567 C 20',
        'date_of_birth': date(1992, 1, 15),
        'gender': 'male',
        'address': '14 Samora Machel Avenue, Avondale',
        'postal_code': 'HRE',
        'country': zw, 'state': harare_s, 'city': byo,
        'employer': 'Delta Corporation Zimbabwe',
        'job_title': 'Operations Manager',
        'employment_status': 'employed',
        'highest_qualification': 'Masters Degree',
        'qualification_institution': 'University of Zimbabwe',
        'qualification_year': '2017',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Zimbabwean',
        'emergency_contact_name': 'Chipo Mazando',
        'emergency_contact_phone': '+263712345678',
        'emergency_contact_relationship': 'Sister',
        'bank_name': 'CBZ Bank Zimbabwe',
        'bank_account_number': '5632190071',
        'bank_branch_code': '620001',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Takawira Mazando',
        'mobile_money_number': '+263773456789',
        'mobile_money_provider': 'EcoCash',
        'preferred_payment_provider': 'paynow',
        'preferred_payment_method': 'mobile_money',
    },
    'takawira.mazando@hosiacademy.co.za': {
        'first_name': 'Takawira', 'last_name': 'Mazando',
        'phone': '+263773456789',
        'id_number': '92-034567 C 20',
        'date_of_birth': date(1992, 1, 15),
        'gender': 'male',
        'address': '14 Samora Machel Avenue, Avondale',
        'postal_code': 'HRE',
        'country': zw, 'state': harare_s, 'city': byo,
        'employer': 'Hosi Academy',
        'job_title': 'Platform Administrator',
        'employment_status': 'employed',
        'highest_qualification': 'Masters Degree',
        'qualification_institution': 'University of Zimbabwe',
        'qualification_year': '2017',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Zimbabwean',
        'emergency_contact_name': 'Chipo Mazando',
        'emergency_contact_phone': '+263712345678',
        'emergency_contact_relationship': 'Sister',
        'bank_name': 'CBZ Bank Zimbabwe',
        'bank_account_number': '5632190071',
        'bank_branch_code': '620001',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Takawira Mazando',
        'mobile_money_number': '+263773456789',
        'mobile_money_provider': 'EcoCash',
        'preferred_payment_provider': 'paynow',
        'preferred_payment_method': 'mobile_money',
    },
    'richardm@hosi.co.za': {
        'first_name': 'Richard', 'last_name': 'Moyo',
        'phone': '+27716543210',
        'id_number': '8807235089083',
        'date_of_birth': date(1988, 7, 23),
        'gender': 'male',
        'address': '22 Long Street, Gardens',
        'postal_code': '8001',
        'country': sa, 'state': w_cape, 'city': cpt,
        'employer': 'Hosi Technologies Africa',
        'job_title': 'Senior Developer',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'University of Cape Town',
        'qualification_year': '2011',
        'race': 'coloured',
        'disability': 'none',
        'nationality': 'South African',
        'emergency_contact_name': 'Noma Moyo',
        'emergency_contact_phone': '+27728765432',
        'emergency_contact_relationship': 'Wife',
        'bank_name': 'Absa Bank',
        'bank_account_number': '4078234512',
        'bank_branch_code': '632005',
        'bank_account_type': 'cheque',
        'bank_account_holder_name': 'Richard Moyo',
        'mobile_money_number': '+27716543210',
        'mobile_money_provider': 'MTN',
        'preferred_payment_provider': 'payfast',
        'preferred_payment_method': 'card',
    },
    'sam@hosiafrica.com': {
        'first_name': 'Samantha', 'last_name': 'Dlamini',
        'phone': '+27831234567',
        'id_number': '9105120045082',
        'date_of_birth': date(1991, 5, 12),
        'gender': 'female',
        'address': '88 Florida Road, Morningside',
        'postal_code': '4001',
        'country': sa, 'state': kzn, 'city': dbn,
        'employer': 'Hosi Africa Group',
        'job_title': 'Business Development Manager',
        'employment_status': 'employed',
        'highest_qualification': 'Honours Degree',
        'qualification_institution': 'University of KwaZulu-Natal',
        'qualification_year': '2013',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'South African',
        'emergency_contact_name': 'Bongani Dlamini',
        'emergency_contact_phone': '+27741234567',
        'emergency_contact_relationship': 'Husband',
        'bank_name': 'FNB',
        'bank_account_number': '6201348920',
        'bank_branch_code': '250655',
        'bank_account_type': 'cheque',
        'bank_account_holder_name': 'Samantha Dlamini',
        'mobile_money_number': '+27831234567',
        'mobile_money_provider': 'Vodacom',
        'preferred_payment_provider': 'paystack',
        'preferred_payment_method': 'card',
    },
    'sam@hosi.co.za': {
        'first_name': 'Samuel', 'last_name': 'Osei',
        'phone': '+233244123456',
        'id_number': 'GHA-2019-000123',
        'date_of_birth': date(1990, 8, 5),
        'gender': 'male',
        'address': '5 Independence Avenue, Accra',
        'postal_code': 'GA-020',
        'country': gh, 'state': State.objects.filter(country=gh).first(), 'city': None,
        'employer': 'MTN Ghana',
        'job_title': 'Technology Analyst',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'University of Ghana',
        'qualification_year': '2012',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Ghanaian',
        'emergency_contact_name': 'Abena Osei',
        'emergency_contact_phone': '+233201234567',
        'emergency_contact_relationship': 'Mother',
        'bank_name': 'GCB Bank Ghana',
        'bank_account_number': '1030291823',
        'bank_branch_code': '030100',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Samuel Osei',
        'mobile_money_number': '+233244123456',
        'mobile_money_provider': 'MTN MoMo',
        'preferred_payment_provider': 'flutterwave',
        'preferred_payment_method': 'mobile_money',
    },
    'student@hosiafrica.com': {
        'first_name': 'Aisha', 'last_name': 'Mwangi',
        'phone': '+254712345678',
        'id_number': '34567890',
        'date_of_birth': date(1995, 11, 20),
        'gender': 'female',
        'address': 'Westlands Road, Westlands',
        'postal_code': '00100',
        'country': ke, 'state': nairobi_s, 'city': City.objects.filter(state=nairobi_s).first(),
        'employer': 'Safaricom PLC',
        'job_title': 'Data Analyst',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'University of Nairobi',
        'qualification_year': '2018',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Kenyan',
        'emergency_contact_name': 'James Mwangi',
        'emergency_contact_phone': '+254722345678',
        'emergency_contact_relationship': 'Father',
        'bank_name': 'Equity Bank Kenya',
        'bank_account_number': '0190127654321',
        'bank_branch_code': '068',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Aisha Mwangi',
        'mobile_money_number': '+254712345678',
        'mobile_money_provider': 'M-Pesa',
        'preferred_payment_provider': 'mpesa',
        'preferred_payment_method': 'mobile_money',
    },
    'richard@entailabs.com': {
        'first_name': 'Richard', 'last_name': 'Entai',
        'phone': '+27829876543',
        'id_number': '9402065049087',
        'date_of_birth': date(1994, 2, 6),
        'gender': 'male',
        'address': '15 Nelson Mandela Square, Sandton',
        'postal_code': '2196',
        'country': sa, 'state': gauteng, 'city': City.objects.get(id=4),  # Sandton
        'employer': 'Entai Labs (Pty) Ltd',
        'job_title': 'Software Engineer',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'University of Pretoria',
        'qualification_year': '2016',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'South African',
        'emergency_contact_name': 'Grace Entai',
        'emergency_contact_phone': '+27810987654',
        'emergency_contact_relationship': 'Mother',
        'bank_name': 'Capitec Bank',
        'bank_account_number': '1234567890',
        'bank_branch_code': '470010',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Richard Entai',
        'mobile_money_number': '+27829876543',
        'mobile_money_provider': 'Vodacom',
        'preferred_payment_provider': 'paystack',
        'preferred_payment_method': 'card',
    },
    'mulenga.phiri.zambia@learner.hosiacademy.co.za': {
        'first_name': 'Mulenga', 'last_name': 'Phiri',
        'phone': '+260977123456',
        'id_number': '400109/11/1',
        'date_of_birth': date(1993, 6, 18),
        'gender': 'male',
        'address': 'Plot 8 Kabulonga Road, Lusaka',
        'postal_code': '10101',
        'country': zm, 'state': lusaka_s, 'city': City.objects.filter(state=lusaka_s).first(),
        'employer': 'Zamtel',
        'job_title': 'IT Support Specialist',
        'employment_status': 'employed',
        'highest_qualification': 'Diploma',
        'qualification_institution': 'Copperbelt University',
        'qualification_year': '2015',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Zambian',
        'emergency_contact_name': 'Bwalya Phiri',
        'emergency_contact_phone': '+260955234567',
        'emergency_contact_relationship': 'Brother',
        'bank_name': 'Zanaco Bank',
        'bank_account_number': '2120001234567',
        'bank_branch_code': '0001',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Mulenga Phiri',
        'mobile_money_number': '+260977123456',
        'mobile_money_provider': 'MTN Zambia',
        'preferred_payment_provider': 'flutterwave',
        'preferred_payment_method': 'mobile_money',
    },
    'chanda.mwanza.zambia@learner.hosiacademy.co.za': {
        'first_name': 'Chanda', 'last_name': 'Mwanza',
        'phone': '+260966987654',
        'id_number': '950322/10/1',
        'date_of_birth': date(1995, 3, 22),
        'gender': 'female',
        'address': '45 Kafue Road, Lusaka',
        'postal_code': '10102',
        'country': zm, 'state': lusaka_s, 'city': City.objects.filter(state=lusaka_s).first(),
        'employer': 'Stanbic Bank Zambia',
        'job_title': 'Credit Analyst',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'University of Zambia',
        'qualification_year': '2017',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Zambian',
        'emergency_contact_name': 'David Mwanza',
        'emergency_contact_phone': '+260977876543',
        'emergency_contact_relationship': 'Father',
        'bank_name': 'Stanbic Bank Zambia',
        'bank_account_number': '9130012345678',
        'bank_branch_code': '0600',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Chanda Mwanza',
        'mobile_money_number': '+260966987654',
        'mobile_money_provider': 'Airtel Money',
        'preferred_payment_provider': 'flutterwave',
        'preferred_payment_method': 'mobile_money',
    },
    'thabo.dlamini.southafrica@learner.hosiacademy.co.za': {
        'first_name': 'Thabo', 'last_name': 'Dlamini',
        'phone': '+27845678901',
        'id_number': '9607175512089',
        'date_of_birth': date(1996, 7, 17),
        'gender': 'male',
        'address': '3 Chris Hani Road, Soweto',
        'postal_code': '1801',
        'country': sa, 'state': gauteng, 'city': City.objects.get(id=3),  # Soweto
        'employer': 'Eskom Holdings',
        'job_title': 'Electrical Technician',
        'employment_status': 'employed',
        'highest_qualification': 'National Diploma',
        'qualification_institution': 'Vaal University of Technology',
        'qualification_year': '2018',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'South African',
        'emergency_contact_name': 'Nomvula Dlamini',
        'emergency_contact_phone': '+27726789012',
        'emergency_contact_relationship': 'Mother',
        'bank_name': 'Nedbank',
        'bank_account_number': '1145678903',
        'bank_branch_code': '198765',
        'bank_account_type': 'cheque',
        'bank_account_holder_name': 'Thabo Dlamini',
        'mobile_money_number': '+27845678901',
        'mobile_money_provider': 'MTN',
        'preferred_payment_provider': 'payfast',
        'preferred_payment_method': 'card',
    },
    'wanjiru.omondi.kenya@learner.hosiacademy.co.za': {
        'first_name': 'Wanjiru', 'last_name': 'Omondi',
        'phone': '+254723456789',
        'id_number': '29876543',
        'date_of_birth': date(1993, 9, 8),
        'gender': 'female',
        'address': 'Karen Road, Karen',
        'postal_code': '00502',
        'country': ke, 'state': nairobi_s, 'city': City.objects.filter(state=nairobi_s).first(),
        'employer': 'Kenya Commercial Bank',
        'job_title': 'Branch Manager',
        'employment_status': 'employed',
        'highest_qualification': 'Masters Degree',
        'qualification_institution': 'Strathmore University',
        'qualification_year': '2019',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Kenyan',
        'emergency_contact_name': 'Peter Omondi',
        'emergency_contact_phone': '+254733456789',
        'emergency_contact_relationship': 'Husband',
        'bank_name': 'KCB Bank Kenya',
        'bank_account_number': '1182345678',
        'bank_branch_code': '01081',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Wanjiru Omondi',
        'mobile_money_number': '+254723456789',
        'mobile_money_provider': 'M-Pesa',
        'preferred_payment_provider': 'mpesa',
        'preferred_payment_method': 'mobile_money',
    },
    'tariro.moyo.zimbabwe@learner.hosiacademy.co.za': {
        'first_name': 'Tariro', 'last_name': 'Moyo',
        'phone': '+263712345678',
        'id_number': '97-168432 B 63',
        'date_of_birth': date(1997, 6, 4),
        'gender': 'female',
        'address': '29 Fifth Street, Bulawayo',
        'postal_code': 'BYO',
        'country': zw, 'state': harare_s, 'city': byo,
        'employer': 'BancABC Zimbabwe',
        'job_title': 'Compliance Officer',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'National University of Science and Technology',
        'qualification_year': '2019',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Zimbabwean',
        'emergency_contact_name': 'Rudo Moyo',
        'emergency_contact_phone': '+263772345678',
        'emergency_contact_relationship': 'Mother',
        'bank_name': 'Steward Bank Zimbabwe',
        'bank_account_number': '9010123456789',
        'bank_branch_code': '100',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Tariro Moyo',
        'mobile_money_number': '+263712345678',
        'mobile_money_provider': 'EcoCash',
        'preferred_payment_provider': 'paynow',
        'preferred_payment_method': 'mobile_money',
    },
    # ---- Generic test/demo accounts ----
    'demo.customer@example.com': {
        'first_name': 'Demo', 'last_name': 'Student',
        'phone': '+27831112222',
        'id_number': '8510105029086',
        'date_of_birth': date(1985, 10, 10),
        'gender': 'male',
        'address': '100 Main Street, Braamfontein',
        'postal_code': '2017',
        'country': sa, 'state': gauteng, 'city': jhb,
        'employer': 'Demo Corp',
        'job_title': 'Training Coordinator',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'UNISA',
        'qualification_year': '2009',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'South African',
        'emergency_contact_name': 'Jane Student',
        'emergency_contact_phone': '+27823334444',
        'emergency_contact_relationship': 'Spouse',
        'bank_name': 'Standard Bank',
        'bank_account_number': '1000203045',
        'bank_branch_code': '051001',
        'bank_account_type': 'cheque',
        'bank_account_holder_name': 'Demo Student',
        'mobile_money_number': '+27831112222',
        'mobile_money_provider': 'MTN',
        'preferred_payment_provider': 'paystack',
        'preferred_payment_method': 'card',
    },
    'test@deployment.lms': {
        'first_name': 'Deploy', 'last_name': 'Test',
        'phone': '+27811223344',
        'id_number': '9001015028082',
        'date_of_birth': date(1990, 1, 1),
        'gender': 'male',
        'address': '1 Server Road, Cape Town CBD',
        'postal_code': '8000',
        'country': sa, 'state': w_cape, 'city': cpt,
        'employer': 'Hosi Academy QA',
        'job_title': 'QA Engineer',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'Cape Peninsula University of Technology',
        'qualification_year': '2012',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'South African',
        'emergency_contact_name': 'Test Contact',
        'emergency_contact_phone': '+27822334455',
        'emergency_contact_relationship': 'Colleague',
        'bank_name': 'Capitec Bank',
        'bank_account_number': '1987654321',
        'bank_branch_code': '470010',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Deploy Test',
        'mobile_money_number': '+27811223344',
        'mobile_money_provider': 'Vodacom',
        'preferred_payment_provider': 'payfast',
        'preferred_payment_method': 'card',
    },
    'test@example.com': {
        'first_name': 'Test', 'last_name': 'User',
        'phone': '+27812223333',
        'id_number': '8803035023081',
        'date_of_birth': date(1988, 3, 3),
        'gender': 'female',
        'address': '55 Oxford Road, Rosebank',
        'postal_code': '2196',
        'country': sa, 'state': gauteng, 'city': City.objects.get(id=4),
        'employer': 'Freelance',
        'job_title': 'Digital Marketing Specialist',
        'employment_status': 'self_employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'Wits University',
        'qualification_year': '2010',
        'race': 'white',
        'disability': 'none',
        'nationality': 'South African',
        'emergency_contact_name': 'Mark User',
        'emergency_contact_phone': '+27723334444',
        'emergency_contact_relationship': 'Husband',
        'bank_name': 'FNB',
        'bank_account_number': '6209876543',
        'bank_branch_code': '250655',
        'bank_account_type': 'cheque',
        'bank_account_holder_name': 'Test User',
        'mobile_money_number': '+27812223333',
        'mobile_money_provider': 'MTN',
        'preferred_payment_provider': 'yoco',
        'preferred_payment_method': 'card',
    },
    'kenya.test@example.com': {
        'first_name': 'Kamau', 'last_name': 'Njoroge',
        'phone': '+254701234567',
        'id_number': '23456789',
        'date_of_birth': date(1991, 4, 15),
        'gender': 'male',
        'address': 'Ngong Road, Kilimani',
        'postal_code': '00200',
        'country': ke, 'state': nairobi_s, 'city': City.objects.filter(state=nairobi_s).first(),
        'employer': 'Andela Kenya',
        'job_title': 'Full Stack Developer',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'JKUAT',
        'qualification_year': '2014',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Kenyan',
        'emergency_contact_name': 'Grace Njoroge',
        'emergency_contact_phone': '+254711234567',
        'emergency_contact_relationship': 'Wife',
        'bank_name': 'Co-operative Bank Kenya',
        'bank_account_number': '01129876543210',
        'bank_branch_code': '011',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Kamau Njoroge',
        'mobile_money_number': '+254701234567',
        'mobile_money_provider': 'M-Pesa',
        'preferred_payment_provider': 'mpesa',
        'preferred_payment_method': 'mobile_money',
    },
    'zimbabwe.test@example.com': {
        'first_name': 'Tendai', 'last_name': 'Mutasa',
        'phone': '+263782345678',
        'id_number': '89-120345 A 71',
        'date_of_birth': date(1989, 12, 3),
        'gender': 'male',
        'address': '7 Harare Drive, Harare',
        'postal_code': 'HRE',
        'country': zw, 'state': harare_s, 'city': byo,
        'employer': 'Econet Wireless Zimbabwe',
        'job_title': 'Network Engineer',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'Harare Institute of Technology',
        'qualification_year': '2012',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Zimbabwean',
        'emergency_contact_name': 'Melody Mutasa',
        'emergency_contact_phone': '+263712234567',
        'emergency_contact_relationship': 'Mother',
        'bank_name': 'Ecobank Zimbabwe',
        'bank_account_number': '2400123456789',
        'bank_branch_code': '240',
        'bank_account_type': 'savings',
        'bank_account_holder_name': 'Tendai Mutasa',
        'mobile_money_number': '+263782345678',
        'mobile_money_provider': 'EcoCash',
        'preferred_payment_provider': 'paynow',
        'preferred_payment_method': 'mobile_money',
    },
    # Random Gmail test accounts - give realistic SA profiles for testing
    'gfxfh@gmail.com': {
        'first_name': 'Lerato', 'last_name': 'Nkosi',
        'phone': '+27839876543',
        'id_number': '9312256025086',
        'date_of_birth': date(1993, 12, 25),
        'gender': 'female',
        'address': '21 Commissioner Street, Johannesburg CBD',
        'postal_code': '2000',
        'country': sa, 'state': gauteng, 'city': jhb,
        'employer': 'Absa Bank',
        'job_title': 'Relationship Manager',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'University of Johannesburg',
        'qualification_year': '2016',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'South African',
        'emergency_contact_name': 'Sipho Nkosi',
        'emergency_contact_phone': '+27729876543',
        'emergency_contact_relationship': 'Brother',
        'bank_name': 'Absa Bank',
        'bank_account_number': '4080987654',
        'bank_branch_code': '632005',
        'bank_account_type': 'cheque',
        'bank_account_holder_name': 'Lerato Nkosi',
        'mobile_money_number': '+27839876543',
        'mobile_money_provider': 'MTN',
        'preferred_payment_provider': 'paystack',
        'preferred_payment_method': 'card',
    },
    'richard.masukume@gmail.com': {
        'first_name': 'Richard', 'last_name': 'Masukume',
        'phone': '+27823456789',
        'id_number': '9203145800084',
        'date_of_birth': date(1992, 3, 14),
        'gender': 'male',
        'address': '47 Berea Road, Berea',
        'postal_code': '2198',
        'country': sa, 'state': gauteng, 'city': jhb,
        'employer': 'Hosi Technologies Africa',
        'job_title': 'AI Solutions Consultant',
        'employment_status': 'employed',
        'highest_qualification': 'Bachelor Degree',
        'qualification_institution': 'University of the Witwatersrand',
        'qualification_year': '2014',
        'race': 'black_african',
        'disability': 'none',
        'nationality': 'Zimbabwean',
        'emergency_contact_name': 'Tendai Masukume',
        'emergency_contact_phone': '+27834567890',
        'emergency_contact_relationship': 'Spouse',
        'bank_name': 'Standard Bank',
        'bank_account_number': '123456789',
        'bank_branch_code': '051001',
        'bank_account_type': 'cheque',
        'bank_account_holder_name': 'Richard Masukume',
        'mobile_money_number': '+27823456789',
        'mobile_money_provider': 'MTN',
        'preferred_payment_provider': 'paystack',
        'preferred_payment_method': 'card',
    },
}

# Default fallback for any remaining accounts
GENERIC_SA_PROFILE = {
    'phone': '+27800000000',
    'id_number': '9001010000000',
    'date_of_birth': date(1990, 1, 1),
    'gender': 'male',
    'address': '1 Test Street, Johannesburg',
    'postal_code': '2000',
    'country': sa, 'state': gauteng, 'city': jhb,
    'employer': 'Self Employed',
    'job_title': 'Entrepreneur',
    'employment_status': 'self_employed',
    'highest_qualification': 'Bachelor Degree',
    'qualification_institution': 'UNISA',
    'qualification_year': '2015',
    'race': 'black_african',
    'disability': 'none',
    'nationality': 'South African',
    'emergency_contact_name': 'Emergency Contact',
    'emergency_contact_phone': '+27800000001',
    'emergency_contact_relationship': 'Family',
    'bank_name': 'Standard Bank',
    'bank_account_number': '0000000001',
    'bank_branch_code': '051001',
    'bank_account_type': 'savings',
    'bank_account_holder_name': 'Account Holder',
    'mobile_money_number': '+27800000000',
    'mobile_money_provider': 'MTN',
    'preferred_payment_provider': 'paystack',
    'preferred_payment_method': 'card',
}

# ============================================================
# APPLY DATA TO ALL PROFILES
# ============================================================
updated = 0
skipped_staff = 0

for profile in StudentProfile.objects.select_related('user').all():
    user = profile.user

    # Skip superusers
    if user.is_superuser:
        skipped_staff += 1
        continue

    email = user.email.lower()
    data = STUDENT_DATA.get(email)

    if not data:
        # Generate unique phone for generic fallback
        import hashlib
        h = int(hashlib.md5(email.encode()).hexdigest(), 16) % 90000000
        data = dict(GENERIC_SA_PROFILE)
        data['phone'] = f'+2780{h:08d}'[:13]
        data['bank_account_number'] = f'{h:010d}'
        data['mobile_money_number'] = data['phone']
        data['emergency_contact_phone'] = f'+2781{h:08d}'[:13]

    # Update user name if missing
    fn = data.get('first_name', '')
    ln = data.get('last_name', '')
    if fn and not user.first_name:
        user.first_name = fn
        user.save(update_fields=['first_name'])
    if ln and not user.last_name:
        user.last_name = ln
        user.save(update_fields=['last_name'])

    # Apply ALL fields (overwrite even existing — this is a seed operation)
    profile.phone = data.get('phone', profile.phone)
    profile.id_number = data.get('id_number', profile.id_number)
    profile.date_of_birth = data.get('date_of_birth', profile.date_of_birth)
    profile.gender = data.get('gender', profile.gender)
    profile.address = data.get('address', profile.address)
    profile.postal_code = data.get('postal_code', profile.postal_code)
    profile.country = data.get('country', profile.country)
    profile.state = data.get('state', profile.state)
    profile.city = data.get('city', profile.city)
    profile.preferred_country = data.get('country', profile.preferred_country)
    profile.preferred_state = data.get('state', profile.preferred_state)
    profile.preferred_city = data.get('city', profile.preferred_city)
    profile.employer = data.get('employer', profile.employer)
    profile.job_title = data.get('job_title', profile.job_title)
    profile.employment_status = data.get('employment_status', profile.employment_status)
    profile.highest_qualification = data.get('highest_qualification', profile.highest_qualification)
    profile.qualification_institution = data.get('qualification_institution', profile.qualification_institution)
    profile.qualification_year = data.get('qualification_year', profile.qualification_year)
    profile.race = data.get('race', profile.race)
    profile.disability = data.get('disability', profile.disability)
    profile.nationality = data.get('nationality', profile.nationality)
    profile.emergency_contact_name = data.get('emergency_contact_name', profile.emergency_contact_name)
    profile.emergency_contact_phone = data.get('emergency_contact_phone', profile.emergency_contact_phone)
    profile.emergency_contact_relationship = data.get('emergency_contact_relationship', profile.emergency_contact_relationship)
    profile.bank_name = data.get('bank_name', profile.bank_name)
    profile.bank_account_number = data.get('bank_account_number', profile.bank_account_number)
    profile.bank_branch_code = data.get('bank_branch_code', profile.bank_branch_code)
    profile.bank_account_type = data.get('bank_account_type', profile.bank_account_type)
    profile.bank_account_holder_name = data.get('bank_account_holder_name', profile.bank_account_holder_name)
    profile.mobile_money_number = data.get('mobile_money_number', profile.mobile_money_number)
    profile.mobile_money_provider = data.get('mobile_money_provider', profile.mobile_money_provider)
    profile.preferred_payment_provider = data.get('preferred_payment_provider', profile.preferred_payment_provider)
    profile.preferred_payment_method = data.get('preferred_payment_method', profile.preferred_payment_method)
    profile.student_status = 'active'

    profile.save()
    updated += 1
    print(f'  [SEEDED] {email} — {fn} {ln} | {data["phone"]} | {data.get("bank_name","?")} | {data.get("mobile_money_provider","?")}'    )

print()
print(f'Done: {updated} profiles fully seeded | {skipped_staff} superusers skipped')
print()
print('=== VERIFICATION — key fields per profile ===')
for sp in StudentProfile.objects.select_related('user').filter(user__is_superuser=False).order_by('user__email'):
    fields = ['phone','id_number','gender','address','emergency_contact_name','bank_name','mobile_money_provider']
    vals = {f: getattr(sp,f,'') for f in fields}
    all_set = all(vals.values())
    mark = '✓' if all_set else '✗'
    print(f'  {mark} {sp.user.email}: bank={vals["bank_name"]} | mobile={vals["mobile_money_provider"]} | id={vals["id_number"]}')
