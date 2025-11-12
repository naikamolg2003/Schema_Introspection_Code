import json
from pathlib import Path

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def compare_dicts(base, modified, file_label):
    changes = []

    base_keys = set(base.keys())
    mod_keys = set(modified.keys())

    added_keys = mod_keys - base_keys
    removed_keys = base_keys - mod_keys
    common_keys = base_keys & mod_keys

    for key in sorted(added_keys):
        changes.append({
            "file": file_label,
            "object": key,
            "change": "added",
            "details": modified[key]
        })

    for key in sorted(removed_keys):
        changes.append({
            "file": file_label,
            "object": key,
            "change": "removed",
            "details": base[key]
        })

    for key in sorted(common_keys):
        base_obj = base[key]
        mod_obj = modified[key]

        if isinstance(base_obj, dict) and isinstance(mod_obj, dict):
            for subkey in sorted(set(base_obj.keys()) | set(mod_obj.keys())):
                b_val = base_obj.get(subkey)
                m_val = mod_obj.get(subkey)
                if b_val != m_val:
                    changes.append({
                        "file": file_label,
                        "object": key,
                        "field": subkey,
                        "change": "modified",
                        "before": b_val,
                        "after": m_val
                    })
        elif isinstance(base_obj, list) and isinstance(mod_obj, list):
            # For column lists, compare by column_name
            base_map = {col["column_name"]: col for col in base_obj}
            mod_map = {col["column_name"]: col for col in mod_obj}

            added_cols = mod_map.keys() - base_map.keys()
            removed_cols = base_map.keys() - mod_map.keys()
            common_cols = base_map.keys() & mod_map.keys()

            for col in sorted(added_cols):
                changes.append({
                    "file": file_label,
                    "object": f"{key}.{col}",
                    "change": "column_added",
                    "details": mod_map[col]
                })

            for col in sorted(removed_cols):
                changes.append({
                    "file": file_label,
                    "object": f"{key}.{col}",
                    "change": "column_removed",
                    "details": base_map[col]
                })

            for col in sorted(common_cols):
                for field in sorted(set(base_map[col].keys()) | set(mod_map[col].keys())):
                    b_val = base_map[col].get(field)
                    m_val = mod_map[col].get(field)
                    if b_val != m_val:
                        changes.append({
                            "file": file_label,
                            "object": f"{key}.{col}",
                            "field": field,
                            "change": "column_modified",
                            "before": b_val,
                            "after": m_val
                        })

    return changes

def compare_snapshots(base_dir, mod_dir):
    base_dir = Path(base_dir)
    mod_dir = Path(mod_dir)

    common_files = set(f.name for f in base_dir.glob("*.json")) & set(f.name for f in mod_dir.glob("*.json"))

    for filename in sorted(common_files):
        base_path = base_dir / filename
        mod_path = mod_dir / filename

        base_data = load_json(base_path)
        mod_data = load_json(mod_path)

        changes = compare_dicts(base_data, mod_data, filename)

        if changes:
            print(f"\n📁 {filename} — 🔍 Differences found:")
            for change in changes:
                obj = change["object"]
                if change["change"] == "added":
                    print(f"  ➕ Added: {obj}")
                elif change["change"] == "removed":
                    print(f"  ➖ Removed: {obj}")
                elif change["change"] == "modified":
                    print(f"  🔧 Modified: {obj}.{change['field']}")
                    print(f"     Before: {change['before']}")
                    print(f"     After : {change['after']}")
                elif change["change"] == "column_added":
                    print(f"  ➕ Column added: {obj}")
                elif change["change"] == "column_removed":
                    print(f"  ➖ Column removed: {obj}")
                elif change["change"] == "column_modified":
                    print(f"  🔧 Column modified: {obj}.{change['field']}")
                    print(f"     Before: {change['before']}")
                    print(f"     After : {change['after']}")

                # 🧠 AI-generated testing recommendation
                print()
                print("     " + suggest_testing(change))   
                print()
                print()
        else:
            print(f"\n📁 {filename} — ✅ No changes detected.")

def suggest_testing(change):
    obj = change["object"]
    change_type = change["change"]
    field = change.get("field", "")
    before = change.get("before")
    after = change.get("after")

    if change_type in {"added", "table_added"}:
        return f"🧪 Test new object `{obj}`: Validate creation, constraints, and integration with existing logic."

    elif change_type in {"removed", "table_removed"}:
        return f"🧪 Test removal of `{obj}`: Ensure no dependent code, views, or procedures break."

    elif change_type == "modified":
        if "definition" in field or "body" in field:
            return f"🧪 Test `{obj}` logic change: Run unit tests and validate side effects.\n- Before: `{before}`\n- After : `{after}`"
        else:
            return f"🧪 Test `{obj}.{field}` change:\n- Before: `{before}`\n- After : `{after}`\n- Validate behavior and compatibility."

    elif change_type == "column_added":
        return f"🧪 Test new column `{obj}`: Check default value, insert behavior, and backward compatibility."

    elif change_type == "column_removed":
        return f"🧪 Test removed column `{obj}`: Ensure no queries or code rely on this column."

    elif change_type == "column_modified":
        if field == "ordinal_position":
            return f"🧪 Test column order change for `{obj}`:\n- Before: `{before}`\n- After : `{after}`\n- Validate SELECT * queries and data loaders."
        else:
            return f"🧪 Test column `{obj}.{field}` change:\n- Before: `{before}`\n- After : `{after}`\n- Validate inserts, updates, and query behavior."

    elif change_type == "trigger_added":
        return f"🧪 Test new trigger `{obj}`: Simulate triggering events and validate side effects."

    elif change_type == "trigger_removed":
        return f"🧪 Test removal of trigger `{obj}`: Ensure expected behavior still occurs without it."

    elif change_type == "trigger_modified":
        return f"🧪 Test modified trigger `{obj}`: Validate timing, event type, and logic execution."

    elif change_type == "view_added":
        return f"🧪 Test new view `{obj}`: Validate query logic, joins, and permissions."

    elif change_type == "view_removed":
        return f"🧪 Test removed view `{obj}`: Ensure no dependent queries or dashboards fail."

    elif change_type == "view_modified":
        return f"🧪 Test modified view `{obj}`: Compare result sets before and after, and validate downstream usage."

    elif change_type == "sequence_added":
        return f"🧪 Test new sequence `{obj}`: Validate increment, start value, and ownership linkage."

    elif change_type == "sequence_removed":
        return f"🧪 Test removed sequence `{obj}`: Ensure no inserts or ID generation logic fails."

    elif change_type == "sequence_modified":
        return f"🧪 Test sequence `{obj}` change:\n- Before: `{before}`\n- After : `{after}`\n- Validate ID generation and uniqueness."

    elif change_type == "role_added":
        return f"🧪 Test new role `{obj}`: Validate login, privileges, and access control."

    elif change_type == "role_removed":
        return f"🧪 Test removed role `{obj}`: Ensure no users or services depend on it."

    elif change_type == "role_modified":
        return f"🧪 Test role `{obj}` privilege change:\n- Before: `{before}`\n- After : `{after}`\n- Validate access and security boundaries."

    else:
        return f"🧪 Review `{obj}`: Unclassified change type `{change_type}` — manual inspection recommended."


# 🔧 Example usage
compare_snapshots("schema_snapshot_01", "schema_snapshot_02")
