import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_name LIKE 'localization_%%' ORDER BY table_name;")
    tables = [row[0] for row in cursor.fetchall()]
    print("LOCALIZATION TABLES:")
    for t in tables:
        print(t)
