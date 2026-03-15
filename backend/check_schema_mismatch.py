#!/usr/bin/env python3
"""Check schema mismatch between Django model and PostgreSQL table"""

import os
import sys
import django

sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODEL', 'lms_project.settings')
django.setup()

from learner_portal.models import StudentProfile
from django.db import connection

print("=== Current PostgreSQL 'students' table columns ===")
with connection.cursor() as cursor:
    cursor.execute("""
        SELECT column_name, data_type, is_nullable 
        FROM information_schema.columns 
        WHERE table_name = 'students' 
        ORDER BY ordinal_position
    """)
    db_columns = {}
    for col in cursor.fetchall():
        db_columns[col[0]] = {'type': col[1], 'nullable': col[2]}
        print(f"  {col[0]:30} {col[1]:20} nullable={col[2]}")

print("\n=== Django StudentProfile model fields ===")
model_fields = {}
for field in StudentProfile._meta.get_fields():
    if hasattr(field, "column"):
        db_column = field.db_column if field.db_column else field.name
        model_fields[db_column] = {
            'name': field.name,
            'type': field.__class__.__name__,
            'nullable': field.null
        }
        print(f"  {field.name:30} {field.__class__.__name__:20} db_column={db_column} nullable={field.null}")

print("\n=== Schema Mismatch Analysis ===")
print("Missing in database but in Django model:")
for db_col in set(model_fields.keys()) - set(db_columns.keys()):
    field = model_fields[db_col]
    print(f"  {db_col:30} ({field['type']}, nullable={field['nullable']})")

print("\nMissing in Django model but in database:")
for db_col in set(db_columns.keys()) - set(model_fields.keys()):
    print(f"  {db_col:30} ({db_columns[db_col]['type']}, nullable={db_columns[db_col]['nullable']})")

print("\n=== Migration needed to add columns ===")
missing_cols = set(model_fields.keys()) - set(db_columns.keys())
if missing_cols:
    print("The following columns need to be added to the 'students' table:")
    for col in sorted(missing_cols):
        field_name = model_fields[col]['name']
        print(f"  - {col}")
else:
    print("No columns missing from database.")