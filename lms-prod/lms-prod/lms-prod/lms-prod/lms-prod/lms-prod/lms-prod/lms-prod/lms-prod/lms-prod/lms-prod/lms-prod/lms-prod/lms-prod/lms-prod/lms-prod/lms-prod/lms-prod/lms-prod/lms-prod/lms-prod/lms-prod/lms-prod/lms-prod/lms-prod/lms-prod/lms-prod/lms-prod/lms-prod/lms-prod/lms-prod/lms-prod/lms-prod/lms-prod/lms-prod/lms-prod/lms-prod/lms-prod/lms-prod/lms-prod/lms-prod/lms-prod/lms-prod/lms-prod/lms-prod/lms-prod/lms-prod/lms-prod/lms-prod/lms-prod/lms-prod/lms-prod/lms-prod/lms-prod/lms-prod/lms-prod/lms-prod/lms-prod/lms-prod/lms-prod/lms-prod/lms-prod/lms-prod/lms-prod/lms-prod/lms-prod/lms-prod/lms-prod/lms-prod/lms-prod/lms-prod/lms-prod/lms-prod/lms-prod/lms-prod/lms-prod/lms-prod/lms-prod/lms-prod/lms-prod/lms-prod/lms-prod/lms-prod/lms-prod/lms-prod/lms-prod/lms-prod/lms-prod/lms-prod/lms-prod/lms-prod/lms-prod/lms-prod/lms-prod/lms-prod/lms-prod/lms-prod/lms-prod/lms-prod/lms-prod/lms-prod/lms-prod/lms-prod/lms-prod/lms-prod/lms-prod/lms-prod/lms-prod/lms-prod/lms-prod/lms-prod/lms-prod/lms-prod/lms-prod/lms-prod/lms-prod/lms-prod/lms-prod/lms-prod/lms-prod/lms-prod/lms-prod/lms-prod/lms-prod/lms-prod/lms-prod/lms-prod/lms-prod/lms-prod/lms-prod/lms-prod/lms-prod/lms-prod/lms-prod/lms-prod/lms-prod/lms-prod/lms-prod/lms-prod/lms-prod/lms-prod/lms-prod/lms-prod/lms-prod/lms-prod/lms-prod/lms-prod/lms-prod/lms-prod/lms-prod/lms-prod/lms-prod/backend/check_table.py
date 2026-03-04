import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODEL', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'carts');")
    exists = cursor.fetchone()[0]
    print(f"carts table exists: {exists}")
    
    if exists:
        cursor.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'carts' AND column_name = 'id';")
        columns = cursor.fetchall()
        print(f"carts.id column: {columns}")
