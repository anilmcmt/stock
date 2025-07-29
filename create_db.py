"""
Create PostgreSQL database
"""
import psycopg2
from psycopg2 import sql

# Connection parameters
conn_params = {
    "host": "localhost",
    "user": "postgres",
    "password": "tech"
}

try:
    # Connect to PostgreSQL server
    conn = psycopg2.connect(**conn_params)
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Check if database exists
    cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'indian_stocks_db'")
    exists = cursor.fetchone()
    
    if not exists:
        # Create database
        cursor.execute(sql.SQL("CREATE DATABASE indian_stocks_db"))
        print("Database 'indian_stocks_db' created successfully!")
    else:
        print("Database 'indian_stocks_db' already exists!")
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"Error: {e}")