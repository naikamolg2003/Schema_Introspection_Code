import json
from datetime import datetime
from db_connect import create_connection
from object_discovery import fetch_all_objects

# Connection + metadata config
config = {
    "host": "localhost",
    "port": "5432",
    "database": "telecom",
    "user": "postgres",
    "password": "amol@1234",
    # Optional metadata overrides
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
    # Remove all non-alphanumeric characters except underscore
    # Format: 20251106T192300_0530
    dt = timestamp.replace(":", "").replace("+", "_").replace("-", "").replace(".", "")
    return dt

def main():
    conn = create_connection(config)
    if conn:
        schema_data = fetch_all_objects(conn)
        conn.close()

        metadata = generate_metadata(config)
        schema_snapshot = {
            "schema_version": metadata["schema_version"],
            "timestamp": metadata["timestamp"],
            "objects": schema_data
        }

        # Construct filename with only one dot (for .json)
        safe_timestamp = sanitize_filename(metadata["timestamp"])
        filename = f"schema_snapshot_{metadata['schema_version']}_{safe_timestamp}.json"

        # Write JSON
        with open(filename, "w") as f:
            json.dump(schema_snapshot, f, indent=2, sort_keys=True)

        print(f"📁 Snapshot saved as: {filename}")

if __name__ == "__main__":
    main()
