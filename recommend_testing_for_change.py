import json
import re
import datetime
from pathlib import Path
import sys

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def find_previous_and_latest_snapshot(prefix: str = "schema_snapshot_"):
    cwd = Path(".")
    pattern_new = re.compile(rf"^{re.escape(prefix)}(\d{{8}})_(\d+)$")
    mapping = {}
    for child in cwd.iterdir():
        if not child.is_dir():
            continue
        name = child.name
        m_new = pattern_new.match(name)
        if not m_new:
            continue
        date_str = m_new.group(1)
        try:
            date_obj = datetime.datetime.strptime(date_str, "%d%m%Y").date()
        except Exception:
            continue
        try:
            n = int(m_new.group(2))
        except ValueError:
            continue
        existing = mapping.get(n)
        if existing is None or date_obj > existing[0]:
            mapping[n] = (date_obj, name)
    if not mapping:
        return None
    max_n = max(mapping.keys())
    prev_n = max_n - 1
    if prev_n < 1:
        return None
    if prev_n not in mapping or max_n not in mapping:
        return None
    prev_dir = mapping[prev_n][1]
    curr_dir = mapping[max_n][1]
    if not Path(prev_dir).is_dir() or not Path(curr_dir).is_dir():
        return None
    return prev_dir, curr_dir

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
            base_map = {col["column_name"]: col for col in base_obj if "column_name" in col}
            mod_map = {col["column_name"]: col for col in mod_obj if "column_name" in col}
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

def suggest_testing(change):
    obj = change.get("object", "")
    change_type = change.get("change", "")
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

def recommend_tests_for_snapshots(prev_dir, curr_dir, prev_n, curr_n):
    prev_path = Path(prev_dir)
    curr_path = Path(curr_dir)
    common_files = set(f.name for f in prev_path.glob("*.json")) & set(f.name for f in curr_path.glob("*.json"))
    recommendations = {}
    artifact_files = []

    print(f"\nComparing folders: '{prev_dir}' -> '{curr_dir}'")
    print(f"Artifacts compared: {', '.join(sorted(common_files))}\n")

    for file_name in sorted(common_files):
        artifact_files.append(file_name)
        base_data = load_json(prev_path / file_name)
        mod_data = load_json(curr_path / file_name)
        changes = compare_dicts(base_data, mod_data, file_name)
        recommendations[file_name] = []
        for change in changes:
            rec = suggest_testing(change)
            recommendations[file_name].append({
                "change": change,
                "recommendation": rec
            })
            print(f"File: {file_name}")
            print(f"Change: {change}")
            print(f"Recommendation: {rec}")
            print("-" * 60)

    output_json = {
        "reference": {
            "prev_snapshot": prev_dir,
            "curr_snapshot": curr_dir,
            "artifacts_compared": artifact_files,
            "source_compare_json": None
        },
        "recommendations": recommendations
    }

    out_name = f"test_recommendations_schema_compare_{prev_n}_{curr_n}.json"
    out_path = Path(out_name)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output_json, f, indent=2, ensure_ascii=False)
    print(f"\nWrote testing recommendations to: {out_path}")

if __name__ == "__main__":
    pair = find_previous_and_latest_snapshot()
    if pair is None:
        print("No suitable `schema_snapshot_ddmmyyyy_n` folders found.\n"
              "Need at least two (for example: schema_snapshot_29112025_1 and schema_snapshot_29112025_2).")
        sys.exit(1)
    prev_dir, curr_dir = pair
    m_prev = re.search(r"_(\d+)$", prev_dir)
    m_curr = re.search(r"_(\d+)$", curr_dir)
    if m_prev and m_curr:
        prev_n = m_prev.group(1)
        curr_n = m_curr.group(1)
    else:
        print("Could not extract running numbers from folder names.")
        sys.exit(1)
    recommend_tests_for_snapshots(prev_dir, curr_dir, prev_n, curr_n)
