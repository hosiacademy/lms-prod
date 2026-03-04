# inspect_tables.py

import os
from pathlib import Path

# Set up Django environment (required to use settings)
BASE_DIR = Path(__file__).resolve().parent
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
import django
django.setup()

from django.db import connection

def list_all_tables_columns():
    with connection.cursor() as cursor:
        # Get all tables in public schema owned by takawira (or any in public)
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
              AND table_type = 'BASE TABLE'
            ORDER BY table_name;
        """)
        tables = [row[0] for row in cursor.fetchall()]

        print(f"Found {len(tables)} tables in public schema.\n")
        
        # Filter for 'users' table only
        if 'users' in tables:
            tables = ['users']
        else:
            print("Users table not found.")
            return

        for table_name in tables:
            print(f"Table: {table_name}")
            print("-" * (len(table_name) + 7))
            
            cursor.execute("""
                SELECT 
                    column_name,
                    data_type,
                    character_maximum_length,
                    is_nullable,
                    column_default
                FROM information_schema.columns
                WHERE table_schema = 'public'
                  AND table_name = %s
                ORDER BY ordinal_position;
            """, [table_name])
            
            print(f"{'Column':<30} {'Type':<25} {'Nullable':<10} {'Default'}")
            print(f"{'-'*30} {'-'*25} {'-'*10} {'-'*20}")
            
            for row in cursor.fetchall():
                col_name = row[0]
                data_type = row[1]
                max_len = row[2]
                if max_len is not None:
                    data_type = f"{data_type}({max_len})"
                nullable = 'YES' if row[3] == 'YES' else 'NO'
                default = row[4] if row[4] is not None else ''
                
                print(f"{col_name:<30} {data_type:<25} {nullable:<10} {default}")
            
            print("\n")  # Blank line between tables

if __name__ == '__main__':
    list_all_tables_columns()