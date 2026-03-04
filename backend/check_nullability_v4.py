import sqlite3
import os

print("Starting nullability check...")
db_path = os.path.join(os.getcwd(), 'db.sqlite3')
if not os.path.exists(db_path):
    print(f"ERROR: DB not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

def check_table(table_name):
    print(f"\n--- TABLE: {table_name} ---")
    cursor.execute(f"PRAGMA table_info('{table_name}')")
    columns = cursor.fetchall()
    if not columns:
        print("Empty or no columns.")
        return
    for col in columns:
        # col format: (id, name, type, notnull, dflt_value, pk)
        cid, name, dtype, notnull, dflt, pk = col
        is_nullable = "NULLABLE" if notnull == 0 else "NOT NULL"
        print(f"  {name:20} | {dtype:10} | {is_nullable}")

cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'django_%' AND name NOT LIKE 'auth_%';")
tables = [t[0] for t in cursor.fetchall()]
print(f"Found {len(tables)} application tables.")

for t in ['orders', 'provisional_enrollments', 'payment_transactions', 'payments_order', 'enrollments_provisionalenrollment', 'payments_paymenttransaction']:
    if t in tables:
        check_table(t)

conn.close()
print("\nCheck complete.")
