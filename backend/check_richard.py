import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from apps.users.models import User

with open('masukume_full_report.txt', 'w', encoding='utf-8') as f:
    u = User.objects.get(id=121)
    
    f.write(f"=== Richard/Rechard Masukume - Full Report ===\n\n")
    f.write(f"User ID:              {u.id}\n")
    f.write(f"Username:             {u.username}\n")
    f.write(f"Name field:           {u.name}\n")
    f.write(f"First name:           '{u.first_name}'\n")
    f.write(f"Last name:            '{u.last_name}'\n")
    f.write(f"Email:                {u.email}\n")
    f.write(f"Role ID:              {u.role_id} ({'Admin' if u.role_id==1 else 'Instructor' if u.role_id==2 else 'Student'})\n")
    f.write(f"Active:               {u.is_active}\n")
    f.write(f"Staff:                {u.is_staff}\n")
    f.write(f"Superuser:            {u.is_superuser}\n")
    f.write(f"Date joined:          {u.date_joined}\n")
    f.write(f"Country:              {u.country}\n")
    f.write(f"State:                {u.state}\n")
    f.write(f"Hourly rate:          {u.hourly_rate}\n")
    f.write(f"AICerts user ID:      {u.aicerts_user_id}\n")
    f.write(f"Is AICerts instructor:{u.is_aicerts_instructor}\n")
    f.write(f"AICerts synced at:    {u.aicerts_synced_at}\n")
    f.write(f"Source:               {u.source}\n")
    f.write(f"Partner ID:           {u.partner_id}\n")
    f.write(f"Has password:         {bool(u.password)}\n")
    f.write(f"\n")

    # ProvisionalEnrollment
    f.write(f"--- Provisional Enrollments ---\n")
    try:
        from apps.enrollments.models import ProvisionalEnrollment
        pe = ProvisionalEnrollment.objects.filter(user=u)
        f.write(f"Count: {pe.count()}\n")
        for e in pe:
            f.write(f"  - ID={e.id}, fields: {[(field.name, getattr(e, field.name)) for field in e._meta.fields]}\n")
    except Exception as ex:
        f.write(f"Error: {ex}\n")

    # AICertsEnrollment  
    f.write(f"\n--- AICerts Enrollments ---\n")
    try:
        from apps.aicerts_integration.models import AICertsEnrollment
        ae = AICertsEnrollment.objects.filter(user=u)
        f.write(f"Count: {ae.count()}\n")
        for e in ae:
            f.write(f"  - ID={e.id}, fields: {[(field.name, getattr(e, field.name)) for field in e._meta.fields]}\n")
    except Exception as ex:
        f.write(f"Error: {ex}\n")

    # AICertsInstructorDesignation
    f.write(f"\n--- AICerts Instructor Designations ---\n")
    try:
        from apps.aicerts_integration.models import AICertsInstructorDesignation
        aid = AICertsInstructorDesignation.objects.filter(instructor=u)
        f.write(f"Count: {aid.count()}\n")
        for e in aid:
            f.write(f"  - ID={e.id}, fields: {[(field.name, getattr(e, field.name)) for field in e._meta.fields]}\n")
    except Exception as ex:
        f.write(f"Error: {ex}\n")

    # PaymentTransaction
    f.write(f"\n--- Payment Transactions ---\n")
    try:
        from apps.payments.models import PaymentTransaction
        pt = PaymentTransaction.objects.filter(user=u)
        f.write(f"Count: {pt.count()}\n")
        for p in pt:
            f.write(f"  - ID={p.id}, fields: {[(field.name, getattr(p, field.name)) for field in p._meta.fields if field.name != 'metadata']}\n")
    except Exception as ex:
        f.write(f"Error: {ex}\n")

    # LearnershipEnrollment - using raw SQL to avoid column mismatch
    f.write(f"\n--- Learnership Enrollments (raw SQL) ---\n")
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'learnerships_learnershipenrollment' ORDER BY ordinal_position")
            cols = [r[0] for r in cursor.fetchall()]
            f.write(f"Columns: {cols}\n")
            cursor.execute(f"SELECT * FROM learnerships_learnershipenrollment WHERE user_id = %s", [u.id])
            rows = cursor.fetchall()
            f.write(f"Count: {len(rows)}\n")
            for row in rows:
                f.write(f"  - {dict(zip(cols, row))}\n")
    except Exception as ex:
        f.write(f"Error: {ex}\n")

print("Full report saved to masukume_full_report.txt")
