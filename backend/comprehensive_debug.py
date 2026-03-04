import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    print("--- TABLES IN PUBLIC SCHEMA ---")
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_name NOT LIKE 'pg_%' AND table_name NOT LIKE 'sql_%' ORDER BY table_name;")
    tables = [row[0] for row in cursor.fetchall()]
    for table in tables:
        print(table)
    
    print("\n--- APPLIED MIGRATIONS ---")
    cursor.execute("SELECT app, name, applied FROM django_migrations ORDER BY applied DESC LIMIT 50;")
    for row in cursor.fetchall():
        print(f"{row[0]}: {row[1]} (Applied at: {row[2]})")
