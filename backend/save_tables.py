import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_name LIKE 'learnerships_%%' ORDER BY table_name;")
    tables = [row[0] for row in cursor.fetchall()]
    with open('tables_list_v2.txt', 'w') as f:
        for t in tables:
            f.write(t + '\n')
    print(f"Stored {len(tables)} tables in tables_list_v2.txt")
