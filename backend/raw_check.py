import sqlite3
import os

db_path = 'db.sqlite3'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

def dump_table_info(table_name):
    print(f"\nStructure of {table_name}:")
    cursor.execute(f"PRAGMA table_info({table_name})")
    rows = cursor.fetchall()
    if not rows:
        print("  Table not found.")
        return
    for row in rows:
        print(f"  {row}")

dump_table_info('orders')
dump_table_info('payment_transactions')
dump_table_info('provisional_enrollments')

conn.close()
