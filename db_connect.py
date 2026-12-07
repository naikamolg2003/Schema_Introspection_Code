import psycopg2
from psycopg2 import OperationalError

def create_connection(config):
    try:
        conn = psycopg2.connect(**config)
        print("✅ Connected to PostgreSQL")
        return conn
    except OperationalError as e:
        print("❌ Connection failed:", e)
        return None
