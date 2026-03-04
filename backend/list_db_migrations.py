import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SELECT name FROM django_migrations WHERE app = 'learnerships' ORDER BY name;")
    names = [row[0] for row in cursor.fetchall()]
    print("LEARNERSHIPS MIGRATIONS IN DB:")
    for name in names:
        print(name)
