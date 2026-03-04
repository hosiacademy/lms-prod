import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    try:
        cursor.execute("SELECT COUNT(*) FROM african_countries;")
        print(f"african_countries count: {cursor.fetchone()[0]}")
    except Exception as e:
        print(f"Error checking african_countries: {e}")

    try:
        cursor.execute("SELECT COUNT(*) FROM african_cities;")
        print(f"african_cities count: {cursor.fetchone()[0]}")
    except Exception as e:
        print(f"Error checking african_cities: {e}")
