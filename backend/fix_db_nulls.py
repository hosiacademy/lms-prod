import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.db import connection

columns_to_make_nullable = [
    "company_address", "company_email", "company_name", "company_phone",
    "enrollment_type", "individual_email", "individual_name", "individual_phone",
    "vat_number", "phone_number", "user_agent", "country"
]

with connection.cursor() as cursor:
    for col in columns_to_make_nullable:
        try:
            print(f"Making {col} nullable...")
            cursor.execute(f"ALTER TABLE payment_transactions ALTER COLUMN {col} DROP NOT NULL")
        except Exception as e:
            print(f"Error making {col} nullable: {e}")

print("Done.")
