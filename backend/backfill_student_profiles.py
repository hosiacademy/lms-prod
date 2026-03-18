"""
Backfill StudentProfile from all existing enrollment data sources:
1. PaymentTransaction.metadata['learners'] array (full personal data)
2. PaymentTransaction.metadata['individual_details'] (basic name/phone)
3. LearnershipEnrollment fields (banking, employment, demographics)

Run: python manage.py shell < backfill_student_profiles.py
"""
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

from apps.payments.models import PaymentTransaction
from apps.learnerships.models import LearnershipEnrollment
from apps.learner_portal.models import StudentProfile
from django.contrib.auth import get_user_model
User = get_user_model()

updated = 0
skipped = 0
created = 0

def get_or_create_profile(user):
    global created
    try:
        profile = StudentProfile.objects.get(user=user)
        return profile
    except StudentProfile.DoesNotExist:
        import uuid
        # Generate a unique student_id
        student_id = f"ST-{str(uuid.uuid4())[:8].upper()}"
        while StudentProfile.objects.filter(student_id=student_id).exists():
            student_id = f"ST-{str(uuid.uuid4())[:8].upper()}"
        profile = StudentProfile.objects.create(user=user, student_id=student_id)
        created += 1
        return profile

def fill_if_empty(profile, field, value):
    """Only fill if field is currently empty and value is non-empty"""
    if not value:
        return False
    current = getattr(profile, field, None)
    if current:
        return False  # Already has data - don't overwrite
    setattr(profile, field, value)
    return True

def name_to_parts(full_name):
    parts = (full_name or '').strip().split(' ', 1)
    return parts[0], parts[1] if len(parts) > 1 else ''

print("=" * 60)
print("BACKFILL: StudentProfile from PaymentTransaction metadata")
print("=" * 60)

# ============================================================
# SOURCE 1: PaymentTransaction with 'learners' array
# These have the richest data: id_number, dob, gender, address,
# postal_code, emergency_contact_*, education_level, occupation
# ============================================================
for txn in PaymentTransaction.objects.exclude(metadata={}).exclude(metadata=None):
    meta = txn.metadata or {}
    learners = meta.get('learners', [])
    if not learners:
        continue

    for learner_data in learners:
        if not isinstance(learner_data, dict):
            continue

        email = (learner_data.get('email') or '').strip().lower()
        if not email:
            continue

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            print(f"  [SKIP] No user for email: {email}")
            skipped += 1
            continue

        profile = get_or_create_profile(user)
        changed = False

        mappings = [
            ('phone',                         learner_data.get('phone')),
            ('id_number',                     learner_data.get('id_number')),
            ('date_of_birth',                 learner_data.get('dob') or learner_data.get('date_of_birth')),
            ('gender',                        learner_data.get('gender')),
            ('address',                       learner_data.get('address')),
            ('postal_code',                   learner_data.get('postal_code')),
            ('emergency_contact_name',        learner_data.get('emergency_contact_name') or learner_data.get('emergency_name')),
            ('emergency_contact_phone',       learner_data.get('emergency_contact_phone') or learner_data.get('emergency_phone')),
            ('emergency_contact_relationship',learner_data.get('emergency_contact_relationship') or learner_data.get('emergency_relationship')),
            ('employer',                      learner_data.get('occupation') or learner_data.get('employer')),
            ('job_title',                     learner_data.get('job_title') or learner_data.get('occupation')),
            ('highest_qualification',         learner_data.get('education_level') or learner_data.get('highest_qualification')),
            ('qualification_institution',     learner_data.get('institution')),
            ('bank_name',                     learner_data.get('bank_name')),
            ('bank_account_number',           learner_data.get('bank_account_number')),
            ('bank_branch_code',              learner_data.get('bank_branch_code')),
            ('bank_account_type',             learner_data.get('bank_account_type')),
            ('bank_account_holder_name',      learner_data.get('bank_account_holder_name')),
            ('mobile_money_number',           learner_data.get('mobile_money_number')),
            ('mobile_money_provider',         learner_data.get('mobile_money_provider')),
        ]

        for field, value in mappings:
            if fill_if_empty(profile, field, value):
                changed = True

        # User name — update Django user if empty
        full_name = (learner_data.get('full_name') or '').strip()
        first = (learner_data.get('first_name') or '').strip()
        last = (learner_data.get('last_name') or '').strip()
        if not first and full_name:
            first, last = name_to_parts(full_name)
        if not user.first_name and first:
            user.first_name = first
            user.save(update_fields=['first_name'])
        if not user.last_name and last:
            user.last_name = last
            user.save(update_fields=['last_name'])

        if changed:
            profile.save()
            updated += 1
            print(f"  [UPDATED] {email} from TXN#{txn.id} learners array")

# ============================================================
# SOURCE 2: PaymentTransaction with 'individual_details'
# Basic: email, phone, full_name
# ============================================================
for txn in PaymentTransaction.objects.filter(user__isnull=False).exclude(metadata={}).exclude(metadata=None):
    meta = txn.metadata or {}
    ind = meta.get('individual_details', {})
    if not ind or not isinstance(ind, dict):
        continue

    user = txn.user
    profile = get_or_create_profile(user)
    changed = False

    for field, value in [
        ('phone', ind.get('phone')),
    ]:
        if fill_if_empty(profile, field, value):
            changed = True

    # Name from individual_details
    full_name = (ind.get('full_name') or '').strip()
    first = (ind.get('first_name') or '').strip()
    last = (ind.get('last_name') or '').strip()
    if not first and full_name:
        first, last = name_to_parts(full_name)
    if not user.first_name and first:
        user.first_name = first
        user.save(update_fields=['first_name'])
    if not user.last_name and last:
        user.last_name = last
        user.save(update_fields=['last_name'])

    if changed:
        profile.save()
        updated += 1
        print(f"  [UPDATED] {user.email} from TXN#{txn.id} individual_details")

# ============================================================
# SOURCE 3: LearnershipEnrollment fields
# Rich: employment, education, banking, demographics, next_of_kin
# ============================================================
print()
print("=" * 60)
print("BACKFILL: StudentProfile from LearnershipEnrollment")
print("=" * 60)

for le in LearnershipEnrollment.objects.select_related('user').filter(user__isnull=False):
    user = le.user
    profile = get_or_create_profile(user)
    changed = False

    mappings = [
        ('employer',                      le.employer),
        ('job_title',                     le.job_title),
        ('employment_status',             le.employment_status),
        ('highest_qualification',         le.highest_qualification or le.education_level),
        ('qualification_institution',     le.qualification_institution),
        ('qualification_year',            le.qualification_year),
        ('race',                          le.race),
        ('disability',                    le.disability),
        ('nationality',                   le.nationality),
        ('bank_name',                     le.bank_name),
        ('bank_account_number',           le.bank_account_number),
        ('bank_branch_code',              le.bank_branch_code),
        ('bank_account_type',             le.bank_account_type),
        ('bank_account_holder_name',      le.bank_account_holder_name),
        ('emergency_contact_name',        le.next_of_kin_name),
        ('emergency_contact_phone',       le.next_of_kin_phone),
        ('emergency_contact_relationship',le.next_of_kin_relationship),
    ]

    for field, value in mappings:
        if fill_if_empty(profile, field, value):
            changed = True

    if changed:
        profile.save()
        updated += 1
        print(f"  [UPDATED] {user.email} from LearnershipEnrollment#{le.id}")

# ============================================================
# SOURCE 4: User.first_name / last_name → ensure all profiles exist
# ============================================================
print()
print("=" * 60)
print("BACKFILL: Ensure StudentProfile exists for all users with transactions")
print("=" * 60)

for txn in PaymentTransaction.objects.filter(user__isnull=False).distinct():
    user = txn.user
    if not hasattr(user, 'student_profile'):
        profile = get_or_create_profile(user)
        print(f"  [CREATED] profile for {user.email}")

print()
print("=" * 60)
print(f"DONE: {updated} profiles updated, {created} profiles created, {skipped} emails skipped (no matching user)")
print("=" * 60)

# Show final state
print()
print("FINAL PROFILE STATE:")
for sp in StudentProfile.objects.select_related('user').all():
    fields_filled = sum(1 for f in ['phone','id_number','date_of_birth','gender','address','emergency_contact_name','bank_name'] if getattr(sp, f, None))
    print(f"  {sp.user.email}: {fields_filled}/7 key fields populated")
