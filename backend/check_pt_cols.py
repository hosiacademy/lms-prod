import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
import django
django.setup()
from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("""
        SELECT column_name, data_type, is_nullable, column_default
        FROM information_schema.columns 
        WHERE table_name = 'payment_transactions' 
        ORDER BY ordinal_position
    """)
    rows = cursor.fetchall()

with open('pt_columns.txt', 'w', encoding='utf-8') as f:
    f.write(f"payment_transactions columns ({len(rows)}):\n")
    for r in rows:
        f.write(f"  {r[0]:40s} {r[1]:20s} nullable={r[2]:5s} default={r[3]}\n")

print(f"Found {len(rows)} columns. Saved to pt_columns.txt")
