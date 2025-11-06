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
        schema_objects = fetch_all_objects(conn)

        print("\n📦 Tables and Details:")
        for table, details in schema_objects["tables"].items():
            print(f"\n🔹 Table: {table}")
            print("  Columns:")
            for col_name, col_type, col_width in details["columns"]:
                print(f"    - {col_name} ({col_type}, width={col_width})")
            print("  Keys:")
            for col_name, constraint in details["keys"]:
                print(f"    - {col_name} [{constraint}]")
            print("  Indexes:")
            for idx_name, idx_def in details["indexes"]:
                print(f"    - {idx_name}: {idx_def}")
            print("  Triggers:")
            for trig in details["triggers"]:
                print(f"    - {trig}")

        print("\n📦 Views:")
        for view in schema_objects["views"]:
            print(f"  - {view}")

        print("\n📦 Sequences:")
        for seq in schema_objects["sequences"]:
            print(f"  - {seq}")

        print("\n📦 Functions:")
        for func_name, return_type in schema_objects["functions"]:
            print(f"  - {func_name}() → {return_type}")

        conn.close()

if __name__ == "__main__":
    main()
