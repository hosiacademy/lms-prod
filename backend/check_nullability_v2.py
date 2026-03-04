import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'db.sqlite3')
print(f"Connecting to: {db_path}")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

def check_table(table_name):
    print(f"\nChecking table: {table_name}")
    try:
        cursor.execute(f"PRAGMA table_info('{table_name}')")
        columns = cursor.fetchall()
        if not columns:
            print(f"Table '{table_name}' not found or has no columns info.")
            return
        for col in columns:
            # col format: (id, name, type, notnull, dflt_value, pk)
            print(f"Column: {col[1]}, Type: {col[2]}, NotNull: {col[3]}")
    except Exception as e:
        print(f"Error checking {table_name}: {e}")

# Get all table names to be sure
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
all_tables = [t[0] for t in cursor.fetchall()]
print(f"Total tables found: {len(all_tables)}")

target_tables = ['orders', 'provisional_enrollments', 'payment_transactions']
for t in target_tables:
    if t in all_tables:
        check_table(t)
    else:
        # Try django-style names if not found
        alt_name = None
        if t == 'orders': alt_name = 'payments_order'
        elif t == 'provisional_enrollments': alt_name = 'enrollments_provisionalenrollment'
        elif t == 'payment_transactions': alt_name = 'payments_paymenttransaction'
        
        if alt_name and alt_name in all_tables:
            check_table(alt_name)
        else:
            print(f"Could not find table {t} or its variant.")

conn.close()
