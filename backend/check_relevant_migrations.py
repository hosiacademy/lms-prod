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
    for m in migrations:
        print(f"{m[0]}: {m[1]} ({m[2]})")
