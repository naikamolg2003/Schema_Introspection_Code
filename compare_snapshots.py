import json
import os
from deepdiff import DeepDiff
from datetime import datetime

# === CONFIG ===
SNAPSHOT_DIR = "./"
OLD_FILE = "schema_snapshot_v20251106_20251106T193844.json"
NEW_FILE = "schema_snapshot_v20251106_20251106T201044.json"

def load_json(path):
    with open(path, "r") as f:
        return json.load(f)

def normalize(obj):
    if isinstance(obj, dict):
        return {k: normalize(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [normalize(v) for v in obj]
    elif isinstance(obj, str):
        return obj.strip()
    else:
        return obj

def generate_filenames(old_meta, new_meta):
    base = f"schema_diff_{old_meta['schema_version']}_to_{new_meta['schema_version']}"
    return f"{base}.json", f"{base}.html"

def generate_html_report(diff_dict, json_filename):
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Schema Comparison Report</title>
  <style>
    body {{ font-family: Arial; padding: 20px; }}
    h2 {{ color: #2c3e50; }}
    .section {{ margin-bottom: 20px; }}
    pre {{ background: #f4f4f4; padding: 10px; border-radius: 5px; }}
    .toggle {{ cursor: pointer; color: #2980b9; }}
  </style>
</head>
<body>
  <h1>📊 Schema Comparison Report</h1>
  <p>Generated from <strong>{OLD_FILE}</strong> → <strong>{NEW_FILE}</strong></p>
  <p>JSON diff: <code>{json_filename}</code></p>
"""

    for section, changes in diff_dict.items():
        html += f"""
  <div class="section">
    <h2>{section}</h2>
    <pre>{json.dumps(changes, indent=2)}</pre>
  </div>
"""

    html += """
<script>
  document.querySelectorAll('.toggle').forEach(el => {
    el.addEventListener('click', () => {
      const next = el.nextElementSibling;
      next.style.display = next.style.display === 'none' ? 'block' : 'none';
    });
  });
</script>
</body>
</html>
"""
    return html

def main():
    old_path = os.path.join(SNAPSHOT_DIR, OLD_FILE)
    new_path = os.path.join(SNAPSHOT_DIR, NEW_FILE)

    old_data = normalize(load_json(old_path))
    new_data = normalize(load_json(new_path))

    old_meta = old_data.get("schema_version", "old"), old_data.get("timestamp", "")
    new_meta = new_data.get("schema_version", "new"), new_data.get("timestamp", "")

    json_filename, html_filename = generate_filenames(
        {"schema_version": old_meta[0]}, {"schema_version": new_meta[0]}
    )

    diff = DeepDiff(
        old_data["objects"],
        new_data["objects"],
        ignore_order=True,
        exclude_paths={"root['timestamp']", "root['schema_version']"},
        verbose_level=2
    )

    # Save JSON diff
    with open(json_filename, "w") as f:
        json.dump(diff.to_dict(), f, indent=2)

    # Save HTML report
    html = generate_html_report(diff.to_dict(), json_filename)
    with open(html_filename, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✅ Diff JSON saved as: {json_filename}")
    print(f"✅ HTML report saved as: {html_filename}")

if __name__ == "__main__":
    main()
