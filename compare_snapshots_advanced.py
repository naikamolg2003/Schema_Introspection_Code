from diff_engine import compute_diff
from html_renderer import render_html
from utils import load_json, generate_filenames

OLD_FILE = "schema_snapshot_v20251106_20251106T193844.json"
NEW_FILE = "schema_snapshot_v20251106_20251106T201044.json"

def main():
    old_data = load_json(OLD_FILE)
    new_data = load_json(NEW_FILE)

    diff = compute_diff(old_data["objects"], new_data["objects"])
    json_file, html_file = generate_filenames(old_data, new_data)

    # Save JSON
    with open(json_file, "w") as f:
        f.write(diff.to_json(indent=2))

    # Save HTML
    html = render_html(diff, json_file, OLD_FILE, NEW_FILE)
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✅ JSON diff saved: {json_file}")
    print(f"✅ HTML report saved: {html_file}")

if __name__ == "__main__":
    main()
