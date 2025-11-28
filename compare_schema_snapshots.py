import json
import re
import datetime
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

def find_previous_and_latest_snapshot(prefix: str = "schema_snapshot_"):
    """Find the highest snapshot running-number and return a tuple of
    (previous_snapshot_dir_name, latest_snapshot_dir_name).

    This function only supports the new folder naming convention:
      schema_snapshot_ddmmyyyy_n
    where ddmmyyyy is an 8-digit date and n is the running counter.

    The comparison key is the trailing running-number `n`. If multiple
    folders exist for the same `n` (different dates), the folder with the
    newest date is preferred.

    Returns None if there aren't at least two sequential snapshot
    directories to compare.
    """
    cwd = Path(".")

    pattern_new = re.compile(rf"^{re.escape(prefix)}(\d{{8}})_(\d+)$")

    # Map running-number (int) -> (date_obj, directory name)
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
            # skip directories with invalid date portion
            continue

        try:
            n = int(m_new.group(2))
        except ValueError:
            continue

        existing = mapping.get(n)
        # prefer the folder with the newest date for the same running number
        if existing is None or date_obj > existing[0]:
            mapping[n] = (date_obj, name)

    if not mapping:
        return None

    max_n = max(mapping.keys())
    prev_n = max_n - 1
    if prev_n < 1:
        return None

    if prev_n not in mapping or max_n not in mapping:
        # Need both sequential snapshot directories present
        return None

    prev_dir = mapping[prev_n][1]
    curr_dir = mapping[max_n][1]

    # Final defensive check that directories exist
    if not Path(prev_dir).is_dir() or not Path(curr_dir).is_dir():
        return None

    return prev_dir, curr_dir


def build_compare_result(prev_dir, curr_dir):
    """Build a structured dict representing the comparison between two
    snapshot directories. The structure is suitable for writing to JSON.
    """
    prev = Path(prev_dir)
    curr = Path(curr_dir)

    common_files = set(f.name for f in prev.glob("*.json")) & set(f.name for f in curr.glob("*.json"))

    result = {
        # Use local/system time with timezone offset so generated_at matches system clock
        "generated_at": datetime.datetime.now().astimezone().replace(microsecond=0).isoformat(),
        "prev_snapshot": prev_dir,
        "curr_snapshot": curr_dir,
        "summary": {},
        "files": {}
    }

    counts = {}
    total = 0

    for filename in sorted(common_files):
        base_path = prev / filename
        mod_path = curr / filename
        base_data = load_json(base_path)
        mod_data = load_json(mod_path)

        changes = compare_dicts(base_data, mod_data, filename)
        # store the raw change objects per file (without modification)
        result["files"][filename] = changes

        for ch in changes:
            total += 1
            key = ch.get("change", "unknown")
            counts[key] = counts.get(key, 0) + 1

    result["summary"] = {"total_changes": total, **counts}

    return result


if __name__ == "__main__":
    pair = find_previous_and_latest_snapshot()
    if pair is None:
        print("No suitable `schema_snapshot_ddmmyyyy_n` folders found.\n"
              "Need at least two (for example: schema_snapshot_29112025_1 and schema_snapshot_29112025_2).")
    else:
        prev_dir, curr_dir = pair
        print(f"Comparing snapshots: '{prev_dir}' -> '{curr_dir}'")
        # Print human-readable comparison to stdout
        compare_snapshots(prev_dir, curr_dir)

        # Build structured result and write JSON file
        result = build_compare_result(prev_dir, curr_dir)

        # extract trailing running numbers for filename (expects new-format)
        m_prev = re.search(r"_(\d+)$", prev_dir)
        m_curr = re.search(r"_(\d+)$", curr_dir)
        if m_prev and m_curr:
            out_name = f"schema_compare_{m_prev.group(1)}_{m_curr.group(1)}.json"
        else:
            # fallback to safe filename
            safe_prev = prev_dir.replace('/', '_').replace('\\', '_')
            safe_curr = curr_dir.replace('/', '_').replace('\\', '_')
            out_name = f"schema_compare_{safe_prev}_{safe_curr}.json"

        out_path = Path(out_name)
        with open(out_path, 'w', encoding='utf-8') as fh:
            json.dump(result, fh, indent=2, ensure_ascii=False)

        print(f"\nWrote comparison JSON to: {out_path}")
