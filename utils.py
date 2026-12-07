import json

def load_json(path):
    with open(path, "r") as f:
        return json.load(f)

def generate_filenames(old_meta, new_meta):
    old_ver = old_meta.get("schema_version", "old")
    new_ver = new_meta.get("schema_version", "new")
    base = f"schema_diff_{old_ver}_to_{new_ver}"
    return f"{base}.json", f"{base}.html"
