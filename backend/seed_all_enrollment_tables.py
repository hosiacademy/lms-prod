"""
Seed ALL 4 enrollment tables for every student:
  1. Specific: LearnershipEnrollment / AICertsEnrollment (masterclass, custom_selection, industry)
  2. General:  payments.Enrollment  (enrollments table — groups all types)
  3. Students: StudentProfile        (already seeded)
  4. Users:    User                  (already exists)

Each student is assigned a realistic enrollment pathway:
  - Learnership students     → LearnershipEnrollment + payments.Enrollment(learnership)
  - AICerts/Custom students  → AICertsEnrollment + payments.Enrollment(custom_selection)
  - Masterclass students     → masterclasses_attendance + payments.Enrollment(masterclass)
  - Industry students        → AICertsEnrollment + payments.Enrollment(industry_training)
"""
import uuid, random
from datetime import date, datetime, timedelta
from decimal import Decimal
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.db import connection

from apps.learner_portal.models import StudentProfile
from apps.learnerships.models import LearnershipProgramme, LearnershipEnrollment
from apps.masterclasses.models import Masterclass
from apps.aicerts_courses.models import AiCertsCourse
from apps.aicerts_integration.models import AICertsEnrollment
from apps.enrollments.models import ProvisionalEnrollment
from apps.payments.models import (
    Enrollment as PayEnrollment, Order, PaymentTransaction
)
from apps.localization.models import Country, State, City

User = get_user_model()

# ── ContentType IDs ──────────────────────────────────────────
MC_CT   = ContentType.objects.get_for_model(Masterclass)
AC_CT   = ContentType.objects.get_for_model(AiCertsCourse)
LP_CT   = ContentType.objects.get_for_model(LearnershipProgramme)

# ── Programmes & courses ─────────────────────────────────────
PROG_1  = LearnershipProgramme.objects.get(id=1)   # AI Developer / ML Engineer
PROG_2  = LearnershipProgramme.objects.get(id=2)   # AI Engineer / Deep Learning
PROG_5  = LearnershipProgramme.objects.get(id=5)   # AI Security Engineer
PROG_9  = LearnershipProgramme.objects.get(id=9)   # Blockchain AI Developer
PROG_10 = LearnershipProgramme.objects.get(id=10)  # AI QA / Testing Engineer

MC_1    = Masterclass.objects.get(id=1)    # AI+ Finance™
MC_3    = Masterclass.objects.get(id=3)    # AI+ Developer™
MC_101  = Masterclass.objects.get(id=101)  # AI+ Digital Literacy

# AICerts courses
AC_64   = AiCertsCourse.objects.get(id=64)   # AI+ Data™
AC_62   = AiCertsCourse.objects.get(id=62)   # AI+ Finance™
AC_63   = AiCertsCourse.objects.get(id=63)   # AI+ Legal™
AC_65   = AiCertsCourse.objects.get(id=65)   # Bitcoin+ Security™
AC_66   = AiCertsCourse.objects.get(id=66)   # AI+ Robotics™
AC_67   = AiCertsCourse.objects.get(id=67)   # AI+ Architect™
AC_68   = AiCertsCourse.objects.get(id=68)   # AI+ Quantum™

# ── Location ─────────────────────────────────────────────────
SA = Country.objects.get(id=1)
ZW = Country.objects.get(id=2)
KE = Country.objects.get(id=11)
ZM = Country.objects.get(id=6)

GAUTENG = State.objects.get(id=1)
WCAPE   = State.objects.get(id=2)
KZN     = State.objects.get(id=3)
HARARE  = State.objects.get(id=10)
NAIROBI = State.objects.get(id=57)
LUSAKA  = State.objects.get(id=37)

JHB = City.objects.get(id=1)
CPT = City.objects.get(id=6)
DBN = City.objects.get(id=10)
BYO = City.objects.get(id=29)

# ────────────────────────────────────────────────────────────
# HELPERS
# ────────────────────────────────────────────────────────────
def make_reference():
    return f"REF-{uuid.uuid4().hex[:10].upper()}"

def make_enrollment_code():
    return f"ENR-{uuid.uuid4().hex[:8].upper()}"

def make_order(user, amount, currency, enrollment_type, metadata=None):
    """Create or get an Order for the user."""
    tracking = f"ORD-{uuid.uuid4().hex[:10].upper()}"
    order = Order.objects.create(
        user=user,
        tracking=tracking,
        amount=Decimal(str(amount)),
        currency=currency,
        status='completed',
        payment_method='card',
        metadata=metadata or {'enrollment_type': enrollment_type},
    )
    return order

def make_transaction(user, order, amount, currency, provider, country_code):
    """Create a completed PaymentTransaction."""
    ref = f"TXN-{uuid.uuid4().hex[:12].upper()}"
    txn = PaymentTransaction.objects.create(
        user=user,
        order=order,
        amount=Decimal(str(amount)),
        currency=currency,
        transaction_type='purchase',
        provider=provider,
        provider_reference=ref,
        provider_method='card',
        status='successful',
        country=country_code,
        webhook_received=True,
        webhook_processed_at=timezone.now(),
        reconciled=True,
    )
    return txn

def make_pay_enrollment(user, order, enrollment_type, content_type, object_id, sp, amount, currency,
                        specific_enrollment_id_field=None, specific_enrollment_id=None):
    """Insert into the general enrollments table."""
    # skip if already enrolled
    if PayEnrollment.objects.filter(user=user, enrollment_type=enrollment_type, object_id=object_id).exists():
        return PayEnrollment.objects.get(user=user, enrollment_type=enrollment_type, object_id=object_id)

    kwargs = dict(
        user=user,
        enrollment_type=enrollment_type,
        content_type=content_type,
        object_id=object_id,
        enrollment_code=make_enrollment_code(),
        status='enrolled',
        learner_full_name=f"{user.first_name} {user.last_name}".strip() or user.email,
        learner_email=user.email,
        learner_phone=sp.phone or '',
        learner_id_number=sp.id_number or '',
        learner_dob=sp.date_of_birth,
        learner_gender=sp.gender or '',
        learner_address=sp.address or '',
        learner_city=sp.city.name if sp.city else '',
        learner_country=(sp.country.name if sp.country else 'South Africa'),
        learner_postal_code=sp.postal_code or '',
        current_occupation=sp.job_title or '',
        education_level=sp.highest_qualification or '',
        institution=sp.qualification_institution or '',
        emergency_contact_name=sp.emergency_contact_name or '',
        emergency_contact_phone=sp.emergency_contact_phone or '',
        emergency_contact_relationship=sp.emergency_contact_relationship or '',
        dietary_requirements='None',
        accessibility_needs='None',
        additional_notes='N/A',
        enrollment_fee=Decimal(str(amount)),
        final_amount=Decimal(str(amount)),
        currency=currency,
        order=order,
        enrollment_data={'payment_provider': currency},
        terms_accepted=True,
        terms_accepted_at=timezone.now(),
        enrolled_at=timezone.now(),
    )
    # Link to specific sub-enrollment
    if specific_enrollment_id_field and specific_enrollment_id:
        kwargs[specific_enrollment_id_field] = specific_enrollment_id

    return PayEnrollment.objects.create(**kwargs)

def make_provisional(user, programme, txn, enrollment_type):
    """Insert into provisional_enrollments."""
    if ProvisionalEnrollment.objects.filter(user=user, programme=programme).exists():
        return ProvisionalEnrollment.objects.get(user=user, programme=programme)
    return ProvisionalEnrollment.objects.create(
        user=user,
        programme=programme,
        payment_transaction=txn,
        enrollment_type=enrollment_type,
        status='confirmed',
        expires_at=timezone.now() + timedelta(days=365),
        prerequisites_verified=True,
        metadata={'seeded': True},
    )

# ────────────────────────────────────────────────────────────
# STUDENT → PATHWAY ASSIGNMENT
# Each student gets a specific realistic pathway
# ────────────────────────────────────────────────────────────
ASSIGNMENTS = [
    # (email, pathway, programme/course/masterclass, currency, provider, country_code, amount)
    # ----- LEARNERSHIP pathway -----
    ('richard.masukume@hosiacademy.co.za',         'learnership',       PROG_1,   'USD', 'paystack',     'ZA', 2500),
    ('mulenga.phiri.zambia@learner.hosiacademy.co.za', 'learnership',   PROG_2,   'USD', 'flutterwave',  'ZM', 2500),
    ('chanda.mwanza.zambia@learner.hosiacademy.co.za', 'learnership',   PROG_5,   'USD', 'flutterwave',  'ZM', 2500),
    ('thabo.dlamini.southafrica@learner.hosiacademy.co.za','learnership',PROG_9,  'ZAR', 'payfast',      'ZA', 45000),
    ('tariro.moyo.zimbabwe@learner.hosiacademy.co.za', 'learnership',   PROG_10,  'USD', 'paynow',       'ZW', 2500),
    ('richardm@hosi.co.za',                        'learnership',       PROG_1,   'ZAR', 'payfast',      'ZA', 45000),
    ('richard@entailabs.com',                      'learnership',       PROG_2,   'ZAR', 'paystack',     'ZA', 45000),
    ('demo.customer@example.com',                  'learnership',       PROG_5,   'ZAR', 'payfast',      'ZA', 45000),
    # ----- MASTERCLASS pathway -----
    ('wanjiru.omondi.kenya@learner.hosiacademy.co.za', 'masterclass',   MC_1,     'USD', 'mpesa',        'KE', 250),
    ('student@hosiafrica.com',                     'masterclass',       MC_3,     'USD', 'mpesa',        'KE', 420),
    ('kenya.test@example.com',                     'masterclass',       MC_1,     'USD', 'mpesa',        'KE', 250),
    ('sam@hosi.co.za',                             'masterclass',       MC_3,     'USD', 'flutterwave',  'GH', 420),
    ('test@example.com',                           'masterclass',       MC_101,   'USD', 'paystack',     'ZA', 5),
    ('test@deployment.lms',                        'masterclass',       MC_1,     'USD', 'payfast',      'ZA', 250),
    ('demo.customer@example.com',                  'masterclass',       MC_3,     'USD', 'payfast',      'ZA', 420),
    # ----- CUSTOM SELECTION (AICerts) pathway -----
    ('mazandotakawira@gmail.com',                  'custom_selection',  AC_64,    'USD', 'paynow',       'ZW', 250),
    ('takawira.mazando@hosiacademy.co.za',         'custom_selection',  AC_65,    'USD', 'paynow',       'ZW', 420),
    ('zimbabwe.test@example.com',                  'custom_selection',  AC_62,    'USD', 'paynow',       'ZW', 250),
    ('sam@hosiafrica.com',                         'custom_selection',  AC_67,    'USD', 'paystack',     'ZA', 420),
    ('gfxfh@gmail.com',                            'custom_selection',  AC_63,    'USD', 'paystack',     'ZA', 250),
    ('test1@test.com',                             'custom_selection',  AC_68,    'USD', 'payfast',      'ZA', 420),
    ('test@test.com',                              'custom_selection',  AC_64,    'USD', 'paystack',     'ZA', 250),
    # ----- INDUSTRY TRAINING pathway -----
    ('edf@gmail.com',                              'industry_training', AC_66,    'USD', 'paystack',     'ZA', 420),
    ('bikitaone1@gmail.com',                       'industry_training', AC_67,    'USD', 'paystack',     'ZA', 420),
    ('enteraiafrica@gmail.com',                    'industry_training', AC_64,    'USD', 'paystack',     'ZA', 250),
    ('richard.masukume@gmail.com',                 'industry_training', AC_62,    'USD', 'paystack',     'ZA', 250),
]

print("=" * 70)
print("SEEDING ALL 4 ENROLLMENT TABLES")
print("=" * 70)

counts = {'learnership': 0, 'masterclass': 0, 'custom_selection': 0, 'industry_training': 0, 'skipped': 0}

for email, pathway, course_or_prog, currency, provider, country_code, amount in ASSIGNMENTS:
    try:
        user = User.objects.get(email__iexact=email)
    except User.DoesNotExist:
        print(f"  [SKIP] No user: {email}")
        counts['skipped'] += 1
        continue

    try:
        sp = user.student_profile
    except Exception:
        print(f"  [SKIP] No StudentProfile: {email}")
        counts['skipped'] += 1
        continue

    # ── Create Order ────────────────────────────────────────
    order = make_order(user, amount, currency, pathway)

    # ── Create Transaction ──────────────────────────────────
    txn = make_transaction(user, order, amount, currency, provider, country_code)

    # ── 1. Specific enrollment table ────────────────────────
    specific_id = None
    specific_field = None

    if pathway == 'learnership':
        programme = course_or_prog
        # Check if already exists
        existing_le = LearnershipEnrollment.objects.filter(user=user, programme=programme).first()
        if existing_le:
            le = existing_le
        else:
            # Use raw SQL because student_id (FK to StudentProfile) is NOT NULL in DB
            # but not exposed in the Django ORM model
            now_ts = timezone.now()
            with connection.cursor() as cur:
                cur.execute("""
                    INSERT INTO learnerships_learnershipenrollment (
                        enrolled_at, active,
                        programme_id, user_id, student_id,
                        status, enrollment_type,
                        payment_transaction_id, payment_status, amount_paid, currency,
                        total_amount, deposit_paid, installments_remaining,
                        payment_plan_type, payment_gateway,
                        debit_order_reference, debit_order_active,
                        cash_payment_reference, cash_payment_office,
                        prerequisites_verified, verification_notes, metadata,
                        highest_qualification, qualification_institution, qualification_year, education_level,
                        employer, job_title, employment_status, monthly_income, existing_skills,
                        race, disability, nationality,
                        next_of_kin_name, next_of_kin_phone, next_of_kin_relationship,
                        next_of_kin_email, next_of_kin_address,
                        medical_conditions, allergies, medications,
                        accessibility_needs, requires_learning_support, learning_support_details,
                        has_previous_learnership_experience, previous_learnership_details,
                        has_id_copy, has_qualification_certificates, has_proof_of_residence, has_cv, has_motivational_letter,
                        funding_source, company_vat_number, purchase_order_number,
                        requires_debit_order,
                        bank_name, bank_account_number, bank_branch_code, bank_account_type, bank_account_holder_name,
                        terms_accepted, data_protection_accepted, certification_declaration_accepted, seta_declaration_accepted,
                        referral_source,
                        company_name, company_registration_number, company_tax_number,
                        company_contact_person, company_email, company_phone, company_address,
                        confirmed_at
                    ) VALUES (
                        %s, TRUE,
                        %s, %s, %s,
                        'confirmed', 'individual',
                        %s, 'paid', %s, %s,
                        %s, 0.00, 0,
                        'full', '',
                        '', FALSE,
                        '', '',
                        TRUE, '', '{}',
                        %s, %s, %s, %s,
                        %s, %s, %s, '', 'AI, Machine Learning, Python',
                        %s, 'no', %s,
                        %s, %s, %s,
                        '', '',
                        '', '', '',
                        '', '', '',
                        '', '',
                        TRUE, TRUE, TRUE, TRUE, TRUE,
                        'self_funded', '', '',
                        'no',
                        %s, %s, %s, %s, %s,
                        TRUE, TRUE, TRUE, TRUE,
                        '',
                        '', '', '',
                        '', '', '', '',
                        %s
                    ) RETURNING id
                """, [
                    now_ts,
                    programme.id, user.id, sp.id,
                    txn.id, Decimal(str(amount)), currency,
                    Decimal(str(amount)),
                    sp.highest_qualification or '', sp.qualification_institution or '',
                    sp.qualification_year or '', sp.highest_qualification or '',
                    sp.employer or '', sp.job_title or '', sp.employment_status or 'employed',
                    sp.race or '', sp.nationality or '',
                    sp.emergency_contact_name or '', sp.emergency_contact_phone or '',
                    sp.emergency_contact_relationship or '',
                    sp.bank_name or '', sp.bank_account_number or '',
                    sp.bank_branch_code or '', sp.bank_account_type or 'savings',
                    sp.bank_account_holder_name or '',
                    now_ts,
                ])
                le_id = cur.fetchone()[0]
            le = LearnershipEnrollment.objects.get(id=le_id)
        specific_id = le.id
        specific_field = 'learnership_enrollment_id'

        # ── Provisional enrollment ──────────────────────────
        make_provisional(user, programme, txn, 'learnership')

        content_type = LP_CT
        object_id = programme.id

    elif pathway == 'masterclass':
        mc = course_or_prog
        # No separate Python model for masterclass attendance — the general
        # enrollments table is the enrollment record; masterclass_enrollment_id
        # will be set to the PayEnrollment PK after creation.
        specific_id = None
        specific_field = 'masterclass_enrollment_id'
        content_type = MC_CT
        object_id = mc.id

    elif pathway in ('custom_selection', 'industry_training'):
        course = course_or_prog
        # AICertsEnrollment as the specific table
        ae, ae_created = AICertsEnrollment.objects.get_or_create(
            user=user, course=course,
            defaults=dict(
                aicerts_enrollment_status='enrolled',
                aicerts_already_enrolled=False,
                synced_at=timezone.now(),
                sync_attempts=1,
                progress_percentage=Decimal('0.00'),
            )
        )
        specific_id = ae.id
        specific_field = 'aicerts_enrollment_id'
        content_type = AC_CT
        object_id = course.id

    # ── 2. General enrollments table ────────────────────────
    pay_enr = make_pay_enrollment(
        user=user,
        order=order,
        enrollment_type=pathway,
        content_type=content_type,
        object_id=object_id,
        sp=sp,
        amount=amount,
        currency=currency,
        specific_enrollment_id_field=specific_field,
        specific_enrollment_id=specific_id,
    )

    # For masterclass: self-link the masterclass_enrollment_id to the general enrollment PK
    if pathway == 'masterclass':
        pay_enr.masterclass_enrollment_id = pay_enr.enrollment_id
        pay_enr.save(update_fields=['masterclass_enrollment_id'])

    # ── Update student status ────────────────────────────────
    sp.student_status = 'active'
    sp.total_enrollments = PayEnrollment.objects.filter(user=user).count()
    sp.active_enrollments = PayEnrollment.objects.filter(user=user, status='enrolled').count()
    sp.save(update_fields=['student_status', 'total_enrollments', 'active_enrollments'])

    counts[pathway] += 1
    emoji = {'learnership':'🎓','masterclass':'🏛','custom_selection':'🤖','industry_training':'🏭'}[pathway]
    print(f"  {emoji} {email}")
    print(f"      → specific={specific_field}:{specific_id} | enr={pay_enr.enrollment_id} | order={order.id} | txn={txn.id}")

print()
print("=" * 70)
print(f"DONE: Learnership={counts['learnership']} | Masterclass={counts['masterclass']} | Custom={counts['custom_selection']} | Industry={counts['industry_training']} | Skipped={counts['skipped']}")
print("=" * 70)

# ── FINAL VERIFICATION ───────────────────────────────────────
print()
print("VERIFICATION — all 4 tables per student:")
print(f"{'EMAIL':<50} {'USER':>4} {'PROFILE':>7} {'SPECIFIC':>8} {'GENERAL':>7} {'PROV':>4}")
print("-" * 80)

from apps.enrollments.models import ProvisionalEnrollment

for u in User.objects.filter(is_staff=False, is_superuser=False).order_by('email')[:30]:
    has_profile = StudentProfile.objects.filter(user=u).exists()
    general_cnt = PayEnrollment.objects.filter(user=u).count()
    learn_cnt = LearnershipEnrollment.objects.filter(user=u).count()
    aicerts_cnt = AICertsEnrollment.objects.filter(user=u).count()
    prov_cnt = ProvisionalEnrollment.objects.filter(user=u).count()
    specific_cnt = learn_cnt + aicerts_cnt
    all_ok = has_profile and general_cnt > 0 and specific_cnt > 0
    mark = '✓' if all_ok else '~'
    print(f"  {mark} {u.email:<48} {'✓':>4} {'✓' if has_profile else '✗':>7} {specific_cnt:>8} {general_cnt:>7} {prov_cnt:>4}")
