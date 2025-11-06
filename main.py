from db_connect import create_connection
from object_discovery import fetch_user_objects

# Connection configuration
config = {
    "host": "localhost",
    "port": "5432",
    "database": "telecom",
    "user": "postgres",
    "password": "amol@1234"
}

def main():
    conn = create_connection(config)
    if conn:
        user_objects = fetch_user_objects(conn)
        print("\n📦 User-defined Objects in 'public' schema:")
        for obj_type, names in user_objects.items():
            print(f"\n🔹 {obj_type.capitalize()}:")
            for name in names:
                print(f"   - {name}")
        conn.close()

if __name__ == "__main__":
    main()
