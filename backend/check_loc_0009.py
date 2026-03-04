import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SELECT name FROM django_migrations WHERE app = 'localization' AND name LIKE '0009%';")
    row = cursor.fetchone()
    print(f"Localization 0009 applied: {row}")
