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
        else:
            print(f"\n📁 {filename} — ✅ No changes detected.")

# 🔧 Example usage
compare_snapshots("schema_snapshot_01", "schema_snapshot_02")
