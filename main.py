import json
from db_connect import create_connection
from object_discovery import fetch_all_objects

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
        schema_snapshot = fetch_all_objects(conn)
        conn.close()

        # Serialize to JSON with sorted keys for stable comparison
        with open("schema_snapshot.json", "w") as f:
            json.dump(schema_snapshot, f, indent=2, sort_keys=True)
        print("📁 Schema snapshot saved to schema_snapshot.json")

if __name__ == "__main__":
    main()
