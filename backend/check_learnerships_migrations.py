import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    print("--- LEARNERSHIPS MIGRATIONS ---")
    cursor.execute("SELECT name, applied FROM django_migrations WHERE app = 'learnerships' ORDER BY applied;")
    for row in cursor.fetchall():
        print(f"{row[0]} | {row[1]}")
