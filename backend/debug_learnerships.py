import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    print("LEARNERSHIPS MIGRATIONS:")
    cursor.execute("SELECT name, applied FROM django_migrations WHERE app = 'learnerships' ORDER BY applied;")
    for m in cursor.fetchall():
        print(f"Migration: {m[0]} (Applied: {m[1]})")

    print("\nLEARNERSHIPS TABLES:")
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_name LIKE 'learnerships%';")
    for t in cursor.fetchall():
        print(f"Table: {t[0]}")
