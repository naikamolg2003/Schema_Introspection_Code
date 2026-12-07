import json
from datetime import datetime
from db_connect import create_connection
from object_discovery import fetch_all_user_objects

config = {
    "host": "localhost",
    "port": "5432",
    "database": "telecom",
    "user": "postgres",
    "password": "amol@1234",
    "schema_version": None,
    "timestamp": None
}

def generate_metadata(config):
    now = datetime.now().astimezone()
    default_version = "v" + now.strftime("%Y%m%d")
    default_timestamp = now.isoformat()
    return {
        "schema_version": config.get("schema_version") or default_version,
        "timestamp": config.get("timestamp") or default_timestamp
    }

def sanitize_filename(timestamp):
    base = timestamp.split(".")[0]  # Remove fractional seconds
    return base.replace(":", "").replace("+", "_").replace("-", "")

def main():
    conn = create_connection(config)
    if conn:
        cursor = conn.cursor()
        all_objects = fetch_all_user_objects(cursor)
        conn.close()

        metadata = generate_metadata(config)
        snapshot = {
            "schema_version": metadata["schema_version"],
            "timestamp": metadata["timestamp"],
            "objects": all_objects
        }

        safe_timestamp = sanitize_filename(metadata["timestamp"])
        filename = f"schema_snapshot_{metadata['schema_version']}_{safe_timestamp}.json"

        with open(filename, "w") as f:
            json.dump(snapshot, f, indent=2, sort_keys=True)

        print(f"📁 Snapshot saved as: {filename}")

if __name__ == "__main__":
    main()
