import sqlite3

conn = sqlite3.connect('data/bot_database.sqlite3')
cursor = conn.cursor()
cursor.execute('SELECT name FROM sqlite_master WHERE type="table"')
tables = [row[0] for row in cursor.fetchall()]
print("Tables:", tables)

# Check portfolio_categories
try:
    cursor.execute('SELECT COUNT(*) FROM portfolio_categories')
    count = cursor.fetchone()[0]
    print(f"portfolio_categories rows: {count}")
    cursor.execute('SELECT * FROM portfolio_categories')
    for row in cursor.fetchall():
        print(f"  {row}")
except Exception as e:
    print(f"Error checking portfolio_categories: {e}")

conn.close()
