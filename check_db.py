import sqlite3

conn = sqlite3.connect('GeoBranchPerformance.db')
cursor = conn.cursor()

# Check all tables and views
cursor.execute("SELECT name, type FROM sqlite_master WHERE type IN ('table', 'view');")
tables = cursor.fetchall()
print("Tables and Views:")
for table in tables:
    print(f"  {table[1]}: {table[0]}")

# Check if branch_performance exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='view' AND name='branch_performance';")
if cursor.fetchone():
    print("\nbranch_performance view exists!")
    # Try to query it
    try:
        cursor.execute("SELECT * FROM branch_performance;")
        rows = cursor.fetchall()
        print(f"View has {len(rows)} rows")
        if rows:
            print("First row:", rows[0])
    except Exception as e:
        print(f"Error querying view: {e}")
else:
    print("\nbranch_performance view does NOT exist!")

conn.close()