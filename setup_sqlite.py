import sqlite3
import pandas as pd

# Connect to SQLite database (creates file if it doesn't exist)
conn = sqlite3.connect('GeoBranchPerformance.db')
cursor = conn.cursor()

# Create branch master table
cursor.execute('''
CREATE TABLE IF NOT EXISTS branch_master (
    branch_code TEXT PRIMARY KEY,
    branch_name TEXT,
    pincode TEXT,
    district TEXT,
    state TEXT,
    latitude REAL,
    longitude REAL
)
''')

# Create loan accounts table
cursor.execute('''
CREATE TABLE IF NOT EXISTS loan_accounts (
    account_id INTEGER PRIMARY KEY,
    branch_code TEXT,
    customer_id INTEGER,
    disbursed_amount REAL,
    overdue_amount REAL,
    repayment_status TEXT,
    disbursement_date TEXT,
    last_payment_date TEXT,
    FOREIGN KEY (branch_code) REFERENCES branch_master(branch_code)
)
''')

# Insert sample branches
branches = [
    ('BR001', 'Mumbai Central', '400001', 'Mumbai', 'Maharashtra', 18.953375, 72.825796),
    ('BR002', 'Bangalore Koramangala', '560034', 'Bengaluru', 'Karnataka', 12.935192, 77.624480),
    ('BR003', 'Delhi Connaught', '110001', 'New Delhi', 'Delhi', 28.631451, 77.216667),
    ('BR004', 'Chennai Anna Nagar', '600040', 'Chennai', 'Tamil Nadu', 13.080348, 80.263600)
]

cursor.executemany('INSERT OR IGNORE INTO branch_master VALUES (?, ?, ?, ?, ?, ?, ?)', branches)

# Insert loan entries
loans = [
    (1001, 'BR001', 1, 500000, 20000, 'Overdue', '2024-01-01', '2024-09-15'),
    (1002, 'BR001', 2, 300000, 0, 'Active', '2024-03-10', '2024-10-01'),
    (1003, 'BR002', 3, 700000, 50000, 'Overdue', '2024-02-15', '2024-09-21'),
    (1004, 'BR003', 4, 200000, 20000, 'Overdue', '2024-05-20', '2024-08-25'),
    (1005, 'BR004', 5, 450000, 0, 'Active', '2024-04-10', '2024-10-05')
]

cursor.executemany('INSERT OR IGNORE INTO loan_accounts VALUES (?, ?, ?, ?, ?, ?, ?, ?)', loans)

# Create the branch_performance view
cursor.execute('''
CREATE VIEW IF NOT EXISTS branch_performance AS
SELECT
    b.branch_code,
    b.branch_name,
    b.state,
    b.latitude,
    b.longitude,
    SUM(l.disbursed_amount) AS total_disbursal,
    SUM(l.overdue_amount) AS total_overdue,
    CASE
        WHEN SUM(l.disbursed_amount) = 0 THEN 0
        ELSE ROUND((SUM(l.overdue_amount) * 1.0 / SUM(l.disbursed_amount)) * 100, 2)
    END AS overdue_percentage
FROM branch_master b
LEFT JOIN loan_accounts l ON b.branch_code = l.branch_code
GROUP BY b.branch_code, b.branch_name, b.state, b.latitude, b.longitude
''')

# Create the branch_performance view as a query function
def get_branch_performance():
    query = '''
    SELECT
        b.branch_code,
        b.branch_name,
        b.state,
        b.latitude,
        b.longitude,
        SUM(l.disbursed_amount) AS total_disbursal,
        SUM(l.overdue_amount) AS total_overdue,
        CASE
            WHEN SUM(l.disbursed_amount) = 0 THEN 0
            ELSE ROUND((SUM(l.overdue_amount) * 1.0 / SUM(l.disbursed_amount)) * 100, 2)
        END AS overdue_percentage
    FROM branch_master b
    LEFT JOIN loan_accounts l ON b.branch_code = l.branch_code
    GROUP BY b.branch_code, b.branch_name, b.state, b.latitude, b.longitude
    '''
    return pd.read_sql_query(query, conn)

conn.commit()

# Test the data
df = get_branch_performance()
print("Branch Performance Data:")
print(df)

conn.close()
print("SQLite database setup complete!")