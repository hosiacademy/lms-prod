import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SELECT app, name, applied FROM django_migrations WHERE app IN ('learnerships', 'users', 'localization') ORDER BY app, applied;")
    migrations = cursor.fetchall()
    print("MIGRATION STATUS:")
    for m in migrations:
        print(f"[{m[0]}] {m[1]} applied at {m[2]}")
    
    # Also check if tables exist
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND (table_name LIKE 'learnerships_%' OR table_name LIKE 'users' OR table_name LIKE 'localization_%');")
    tables = cursor.fetchall()
    print("\nEXISTING TABLES:")
    for t in tables:
        print(f"Found table: {t[0]}")
