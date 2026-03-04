import sqlite3

conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()

def check_table(table_name):
    print(f"\nChecking table: {table_name}")
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    for col in columns:
        # col format: (id, name, type, notnull, dflt_value, pk)
        print(f"Column: {col[1]}, Type: {col[2]}, NotNull: {col[3]}")

try:
    check_table('orders')
    check_table('provisional_enrollments')
    check_table('payment_transactions')
except Exception as e:
    print(f"Error: {e}")

conn.close()
