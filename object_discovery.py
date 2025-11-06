def fetch_table_details(cursor):
    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public' AND table_type = 'BASE TABLE';
    """)
    tables = [row[0] for row in cursor.fetchall()]
    table_info = {}

    for table in tables:
        cursor.execute("""
            SELECT column_name, data_type, character_maximum_length
            FROM information_schema.columns
            WHERE table_name = %s AND table_schema = 'public';
        """, (table,))
        columns = [
            {"name": col[0], "type": col[1], "width": col[2]}
            for col in cursor.fetchall()
        ]

        cursor.execute("""
            SELECT kcu.column_name, tc.constraint_type
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu
              ON tc.constraint_name = kcu.constraint_name
            WHERE tc.table_name = %s AND tc.table_schema = 'public';
        """, (table,))
        keys = [
            {"column": row[0], "type": row[1]}
            for row in cursor.fetchall()
        ]

        cursor.execute("""
            SELECT indexname, indexdef
            FROM pg_indexes
            WHERE tablename = %s AND schemaname = 'public';
        """, (table,))
        indexes = [
            {"name": row[0], "definition": row[1]}
            for row in cursor.fetchall()
        ]

        cursor.execute("""
            SELECT tgname
            FROM pg_trigger
            WHERE tgrelid = %s::regclass;
        """, (table,))
        triggers = [row[0] for row in cursor.fetchall()]

        table_info[table] = {
            "columns": columns,
            "keys": keys,
            "indexes": indexes,
            "triggers": triggers
        }

    return table_info

def fetch_views(cursor):
    cursor.execute("""
        SELECT table_name
        FROM information_schema.views
        WHERE table_schema = 'public';
    """)
    return [row[0] for row in cursor.fetchall()]

def fetch_sequences(cursor):
    cursor.execute("""
        SELECT sequence_name
        FROM information_schema.sequences
        WHERE sequence_schema = 'public';
    """)
    return [row[0] for row in cursor.fetchall()]

def fetch_functions(cursor):
    cursor.execute("""
        SELECT routine_name, data_type
        FROM information_schema.routines
        WHERE routine_schema = 'public' AND routine_type = 'FUNCTION';
    """)
    return [
        {"name": row[0], "return_type": row[1]}
        for row in cursor.fetchall()
    ]

def fetch_all_objects(connection):
    cursor = connection.cursor()
    return {
        "tables": fetch_table_details(cursor),
        "views": fetch_views(cursor),
        "sequences": fetch_sequences(cursor),
        "functions": fetch_functions(cursor)
    }
