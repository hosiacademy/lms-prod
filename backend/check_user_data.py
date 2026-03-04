import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SELECT city, country FROM users WHERE city IS NOT NULL OR country IS NOT NULL;")
    rows = cursor.fetchall()
    print(f"Users with city/country data: {len(rows)}")
    for row in rows[:5]:
        print(f"City: {row[0]}, Country: {row[1]}")
