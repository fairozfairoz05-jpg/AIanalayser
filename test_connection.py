import pandas as pd
from sqlalchemy import create_engine

SQL_SERVER = "LAPTOP-0LP8OJ6O"
SQL_DB = "GeoBranchPerformance"

conn_str = f"mssql+pyodbc://{SQL_SERVER}/{SQL_DB}?trusted_connection=yes&driver=SQL Server"

engine = create_engine(conn_str)

try:
    df = pd.read_sql("SELECT TOP 1 * FROM branch_performance", engine)
    print("Connection successful!")
    print(df.head())
except Exception as e:
    print(f"Error: {e}")
    