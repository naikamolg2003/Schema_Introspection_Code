from sqlalchemy import create_engine, text
from pathlib import Path
import pandas as pd
import json
import re
import datetime

# 🔧 Connection config
DB_USER = "postgres"
DB_PASSWORD = "postgres"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "telecom"

# 📁 Output directory: automatically choose the next schema_snapshot_NN folder
def next_snapshot_dir(prefix: str = "schema_snapshot_") -> Path:
    """Find the next snapshot directory name using the new pattern

    New folder nomenclature: schema_snapshot_ddmmyyyy_n
      - ddmmyyyy = today's date (DDMMYYYY)
      - _n = global running number (no fixed padding)

    The function scans the current directory for both legacy folders
    (schema_snapshot_01, schema_snapshot_02, ...) and the new pattern
    (schema_snapshot_29112025_1, schema_snapshot_29112025_2, ...),
    extracts the running number, finds the maximum, increments by one,
    creates the new directory and returns the Path.

    If no matching folders are present, starts with running number 1.
    """
    cwd = Path(".")

    # legacy: schema_snapshot_01, schema_snapshot_02, etc. (digits only)
    pattern_legacy = re.compile(rf"^{re.escape(prefix)}(\d+)$")
    # new: schema_snapshot_ddmmyyyy_n where ddmmyyyy is 8 digits and n is running counter
    pattern_new = re.compile(rf"^{re.escape(prefix)}(\d{{8}})_(\d+)$")

    max_running = 0
    for child in cwd.iterdir():
        if not child.is_dir():
            continue
        name = child.name
        m_legacy = pattern_legacy.match(name)
        if m_legacy:
            try:
                n = int(m_legacy.group(1))
            except ValueError:
                continue
            if n > max_running:
                max_running = n
            continue

        m_new = pattern_new.match(name)
        if m_new:
            try:
                n = int(m_new.group(2))
            except ValueError:
                continue
            if n > max_running:
                max_running = n

    next_n = max_running + 1
    today = datetime.date.today().strftime("%d%m%Y")
    dir_name = f"{prefix}{today}_{next_n}"
    path = Path(dir_name)
    path.mkdir(exist_ok=True)
    print(f"📁 Using output directory: {path}")
    return path


# set output_dir to the next available snapshot folder
output_dir = next_snapshot_dir()

# 🔌 Create engine
engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# 📋 Queries
QUERIES = {
    "columns": """
        SELECT table_schema, table_name, column_name, ordinal_position,
               data_type, is_nullable, column_default
        FROM information_schema.columns
        WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
        ORDER BY table_schema, table_name, ordinal_position;
    """,
    "tables": """
        SELECT table_schema, table_name, table_type
        FROM information_schema.tables
        WHERE table_schema NOT IN ('pg_catalog', 'information_schema');
    """,
    "function_bodies": """
        SELECT n.nspname AS schema_name,
               p.proname AS function_name,
               l.lanname AS language,
               pg_get_functiondef(p.oid) AS definition
        FROM pg_proc p
        JOIN pg_namespace n ON p.pronamespace = n.oid
        JOIN pg_language l ON p.prolang = l.oid
        WHERE n.nspname NOT IN ('pg_catalog', 'information_schema');
    """,
    "sequences": """
        SELECT sequence_schema, sequence_name, start_value, increment AS increment_value
        FROM information_schema.sequences;
    """,
    "roles": """
        SELECT rolname, rolsuper, rolcreaterole, rolcreatedb, rolcanlogin
        FROM pg_roles;
    """,
    "functions": """
    SELECT n.nspname AS schema_name,
           p.proname AS function_name,
           pg_get_function_arguments(p.oid) AS arguments,
           pg_get_function_result(p.oid) AS return_type,
           l.lanname AS language,
           p.provolatile AS volatility
    FROM pg_proc p
    JOIN pg_namespace n ON p.pronamespace = n.oid
    JOIN pg_language l ON p.prolang = l.oid
    WHERE p.prokind = 'f' AND n.nspname NOT IN ('pg_catalog', 'information_schema');
    """,
    "triggers": """
        SELECT event_object_schema || '.' || event_object_table AS table_key,
            trigger_name,
            action_timing,
            event_manipulation,
            action_statement
        FROM information_schema.triggers
        WHERE trigger_schema NOT IN ('pg_catalog', 'information_schema');
    """,
    "views": """
        SELECT table_schema, table_name, view_definition
        FROM information_schema.views
        WHERE table_schema NOT IN ('pg_catalog', 'information_schema');
    """,
    "constraints": """
    SELECT
        tc.table_schema,
        tc.table_name,
        tc.constraint_name,
        tc.constraint_type,
        kcu.column_name,
        ccu.table_schema AS foreign_table_schema,
        ccu.table_name AS foreign_table_name,
        ccu.column_name AS foreign_column_name,
        rc.update_rule,
        rc.delete_rule,
        ch.check_clause
    FROM information_schema.table_constraints tc
    LEFT JOIN information_schema.key_column_usage kcu
        ON tc.constraint_name = kcu.constraint_name
        AND tc.table_schema = kcu.table_schema
        AND tc.table_name = kcu.table_name
    LEFT JOIN information_schema.referential_constraints rc
        ON tc.constraint_name = rc.constraint_name
        AND tc.constraint_type = 'FOREIGN KEY'
    LEFT JOIN information_schema.constraint_column_usage ccu
        ON rc.constraint_name = ccu.constraint_name
    LEFT JOIN information_schema.check_constraints ch
        ON tc.constraint_name = ch.constraint_name
    WHERE tc.table_schema NOT IN ('pg_catalog', 'information_schema')
    ORDER BY tc.table_schema, tc.table_name, tc.constraint_name, kcu.ordinal_position;
    """


}

# 🧠 Restructuring logic
def restructure_columns(rows):
    structured = {}
    for row in rows:
        key = f"{row['table_schema']}.{row['table_name']}"
        structured.setdefault(key, []).append({
            "column_name": row["column_name"],
            "ordinal_position": row["ordinal_position"],
            "data_type": row["data_type"],
            "is_nullable": row["is_nullable"],
            "column_default": row["column_default"]
        })
    return structured

def restructure_tables(rows):
    structured = {}
    for row in rows:
        schema = row["table_schema"]
        table = row["table_name"]
        structured.setdefault(schema, {})[table] = {
            "table_type": row["table_type"]
        }
    return structured

def restructure_functions(rows):
    structured = {}
    for row in rows:
        schema = row["schema_name"]
        func = row["function_name"]
        structured.setdefault(schema, {})[func] = {
            "language": row["language"],
            "definition": row["definition"]
        }
    return structured

def restructure_roles(rows):
    return {
        row["rolname"]: {
            "is_superuser": row["rolsuper"],
            "can_create_role": row["rolcreaterole"],
            "can_create_db": row["rolcreatedb"],
            "can_login": row["rolcanlogin"]
        }
        for row in rows
    }

def restructure_constraints(rows):
    structured = {}
    for row in rows:
        key = f"{row['table_schema']}.{row['table_name']}"
        constraint = row["constraint_name"]
        structured.setdefault(key, {}).setdefault(constraint, {
            "type": row["constraint_type"],
            "columns": [],
            "foreign_table": None,
            "foreign_columns": [],
            "update_rule": row["update_rule"],
            "delete_rule": row["delete_rule"],
            "check_clause": row["check_clause"]
        })

        if row["column_name"]:
            structured[key][constraint]["columns"].append(row["column_name"])
        if row["foreign_table_name"]:
            structured[key][constraint]["foreign_table"] = f"{row['foreign_table_schema']}.{row['foreign_table_name']}"
        if row["foreign_column_name"]:
            structured[key][constraint]["foreign_columns"].append(row["foreign_column_name"])

    return structured

def restructure_sequences(rows):
    structured = {}
    for row in rows:
        schema = row["sequence_schema"]
        seq = row["sequence_name"]
        structured.setdefault(schema, {})[seq] = {
            "start": row["start_value"],
            "increment": row["increment_value"]
        }
    return structured

def restructure_functions_metadata(rows):
    structured = {}
    for row in rows:
        schema = row["schema_name"]
        func = row["function_name"]
        structured.setdefault(schema, {})[func] = {
            "arguments": row["arguments"],
            "return_type": row["return_type"],
            "language": row["language"],
            "volatility": row["volatility"]
        }
    return structured

def restructure_triggers(rows):
    structured = {}
    for row in rows:
        table = row["table_key"]
        trigger = row["trigger_name"]
        structured.setdefault(table, {})[trigger] = {
            "timing": row["action_timing"],
            "event": row["event_manipulation"],
            "body": row["action_statement"]
        }
    return structured

def restructure_views(rows):
    structured = {}
    for row in rows:
        schema = row["table_schema"]
        view = row["table_name"]
        structured.setdefault(schema, {})[view] = {
            "definition": row["view_definition"]
        }
    return structured

RESTRUCTURE_MAP = {
    "columns": restructure_columns,
    "tables": restructure_tables,
    "function_bodies": restructure_functions,
    "roles": restructure_roles,
    "sequences": restructure_sequences,
    "functions": restructure_functions_metadata,
    "triggers": restructure_triggers,
    "views": restructure_views,
    "constraints": restructure_constraints,

}


# 🚀 Run and export
with engine.connect() as conn:
    for name, query in QUERIES.items():
        print(f"🔍 Extracting {name}...")
        result = conn.execute(text(query))
        rows = [dict(row._mapping) for row in result]
        structured = RESTRUCTURE_MAP[name](rows)
        with open(output_dir / f"{name}.json", "w", encoding="utf-8") as f:
            json.dump(structured, f, indent=2)
