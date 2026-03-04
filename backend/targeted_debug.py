import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    print("--- LOCALIZATION TABLES ---")
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_name LIKE 'localization_%';")
    for row in cursor.fetchall():
        print(row[0])

    print("\n--- LEARNERSHIPS TABLES ---")
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_name LIKE 'learnerships_%';")
    for row in cursor.fetchall():
        print(row[0])

    print("\n--- USERS TABLES ---")
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_name = 'users' OR table_name LIKE 'users_%';")
    for row in cursor.fetchall():
        print(row[0])
