import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'db.sqlite3')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

def check_table(table_name):
    print(f"\nTABLE: {table_name}")
    try:
        cursor.execute(f"PRAGMA table_info('{table_name}')")
        columns = cursor.fetchall()
        for col in columns:
            # col format: (id, name, type, notnull, dflt_value, pk)
            name = col[1]
            is_nullable = "NULLABLE" if col[3] == 0 else "NOT NULL"
            print(f"  Column: {name:25} | {is_nullable}")
    except Exception as e:
        print(f"Error checking {table_name}: {e}")

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
all_tables = [t[0] for t in cursor.fetchall()]

target_tables = ['orders', 'provisional_enrollments', 'payment_transactions']
for t in target_tables:
    if t in all_tables:
        check_table(t)
    else:
        # Try django-style names
        django_names = {
            'orders': 'payments_order',
            'provisional_enrollments': 'enrollments_provisionalenrollment',
            'payment_transactions': 'payments_paymenttransaction'
        }
        alt = django_names.get(t)
        if alt and alt in all_tables:
            check_table(alt)

conn.close()
