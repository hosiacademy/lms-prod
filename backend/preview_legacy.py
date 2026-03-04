import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("""
        SELECT c.name as country, ct.name as city 
        FROM african_cities ct
        JOIN african_countries c ON ct.country_id = c.id
        LIMIT 20;
    """)
    for row in cursor.fetchall():
        print(f"{row[0]}: {row[1]}")
