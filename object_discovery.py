def fetch_all_user_objects(cursor):
    objects = {}

    # Tables
    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public' AND table_type = 'BASE TABLE';
    """)
    tables = [row[0] for row in cursor.fetchall()]
    objects["tables"] = {}

    for table in tables:
        # Columns
        cursor.execute("""
            SELECT column_name, data_type, character_maximum_length
            FROM information_schema.columns
            WHERE table_name = %s AND table_schema = 'public';
        """, (table,))
        columns = [
            {"name": col[0], "type": col[1], "width": col[2]}
            for col in cursor.fetchall()
        ]

        # Keys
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

        # Indexes
        cursor.execute("""
            SELECT indexname, indexdef
            FROM pg_indexes
            WHERE tablename = %s AND schemaname = 'public';
        """, (table,))
        indexes = [
            {"name": row[0], "definition": row[1]}
            for row in cursor.fetchall()
        ]

        # Triggers
        cursor.execute("""
            SELECT tgname, pg_get_triggerdef(t.oid)
            FROM pg_trigger t
            WHERE tgrelid = %s::regclass AND NOT t.tgisinternal;
        """, (table,))
        triggers = [
            {"name": row[0], "definition": row[1]}
            for row in cursor.fetchall()
        ]

        objects["tables"][table] = {
            "columns": columns,
            "keys": keys,
            "indexes": indexes,
            "triggers": triggers
        }

    # Views
    cursor.execute("""
        SELECT table_name, view_definition
        FROM information_schema.views
        WHERE table_schema = 'public';
    """)
    objects["views"] = [
        {"name": row[0], "definition": row[1]}
        for row in cursor.fetchall()
    ]

    # Sequences
    cursor.execute("""
        SELECT c.relname AS sequence_name,
               pg_catalog.pg_get_userbyid(c.relowner) AS owner,
               n.nspname AS schema_name
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE c.relkind = 'S' AND n.nspname = 'public';
    """)
    sequences = cursor.fetchall()
    objects["sequences"] = []

    for seq_name, owner, schema in sequences:
        cursor.execute("""
            SELECT table_name, column_name, column_default
            FROM information_schema.columns
            WHERE column_default LIKE %s AND table_schema = 'public';
        """, (f"%{seq_name}%",))
        usage = cursor.fetchall()

        objects["sequences"].append({
            "name": seq_name,
            "owner": owner,
            "used_in": [
                {
                    "table": row[0],
                    "column": row[1],
                    "default": row[2]
                } for row in usage
            ]
        })

    # Functions
    cursor.execute("""
        SELECT p.proname, pg_get_functiondef(p.oid)
        FROM pg_proc p
        JOIN pg_namespace n ON p.pronamespace = n.oid
        WHERE n.nspname = 'public' AND p.prokind = 'f';
    """)
    objects["functions"] = [
        {"name": row[0], "definition": row[1]}
        for row in cursor.fetchall()
    ]

    # Procedures
    cursor.execute("""
        SELECT p.proname, pg_get_functiondef(p.oid)
        FROM pg_proc p
        JOIN pg_namespace n ON p.pronamespace = n.oid
        WHERE n.nspname = 'public' AND p.prokind = 'p';
    """)
    objects["procedures"] = [
        {"name": row[0], "definition": row[1]}
        for row in cursor.fetchall()
    ]

    return objects
