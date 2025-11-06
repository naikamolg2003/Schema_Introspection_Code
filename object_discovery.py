def fetch_user_objects(connection):
    object_types = {
        "tables": "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE';",
        "views": "SELECT table_name FROM information_schema.views WHERE table_schema = 'public';",
        "sequences": "SELECT sequence_name FROM information_schema.sequences WHERE sequence_schema = 'public';",
        "functions": """
            SELECT routine_name
            FROM information_schema.routines
            WHERE routine_schema = 'public' AND routine_type = 'FUNCTION';
        """,
        "indexes": """
            SELECT indexname
            FROM pg_indexes
            WHERE schemaname = 'public';
        """
    }

    results = {}
    cursor = connection.cursor()

    for obj_type, query in object_types.items():
        cursor.execute(query)
        rows = cursor.fetchall()
        results[obj_type] = [row[0] for row in rows]

    cursor.close()
    return results
