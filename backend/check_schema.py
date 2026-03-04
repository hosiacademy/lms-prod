import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SELECT column_name, is_nullable FROM information_schema.columns WHERE table_name = 'payment_transactions'")
    rows = cursor.fetchall()
    for row in rows:
        print(f"{row[0]}: {row[1]}")
