import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_name LIKE 'learnerships_%';")
    tables = sorted([row[0] for row in cursor.fetchall()])
    print("LEARNERSHIPS TABLES:")
    for table in tables:
        print(table)
