from django.db import connection
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

with connection.cursor() as cursor:
    print("--- Provinces/States ---")
    cursor.execute("SELECT * FROM localization_states LIMIT 10")
    print(cursor.fetchall())
    
    print("\n--- Cities ---")
    cursor.execute("SELECT * FROM localization_cities LIMIT 10")
    print(cursor.fetchall())
    
    print("\n--- Zimbabwe Check ---")
    # Zimbabwe code is ZW
    cursor.execute("SELECT * FROM localization_states WHERE name LIKE '%Zimbabwe%' OR name = 'Zimbabwe'")
    print(f"ZW States: {cursor.fetchall()}")
