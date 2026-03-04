
import os
import sys
import django
from django.db import connection

# Setup Django
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

def check_columns():
    with connection.cursor() as cursor:
        cursor.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'users';")
        columns = [row[0] for row in cursor.fetchall()]
        
        print(f"Columns in 'users' table: {columns}")
        
        fields_to_check = ['hourly_rate', 'aicerts_synced_at', 'aicerts_user_id', 'is_aicerts_instructor']
        for field in fields_to_check:
            if field in columns:
                print(f"Field '{field}' EXISTS.")
            else:
                print(f"Field '{field}' MISSING.")

if __name__ == "__main__":
    check_columns()
