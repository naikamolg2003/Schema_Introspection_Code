import json

def render_html(diff, json_filename, old_file, new_file):
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Schema Diff Report</title>
  <style>
    body {{ font-family: monospace; background: #f9f9f9; padding: 20px; }}
    .added {{ background-color: #e6ffed; color: #22863a; }}
    .removed {{ background-color: #ffeef0; color: #b31d28; }}
    .changed {{ background-color: #fff5b1; color: #735c0f; }}
    pre {{ padding: 10px; border-radius: 5px; }}
  </style>
</head>
<body>
  <h1>📊 Schema Diff Report</h1>
  <p><strong>Old:</strong> {old_file}</p>
  <p><strong>New:</strong> {new_file}</p>
  <p><strong>JSON diff:</strong> {json_filename}</p>
"""

    diff_dict = diff.to_dict()
    for section, changes in diff_dict.items():
        html += f"<h2>{section}</h2><pre>"
        for path, detail in changes.items():
            if isinstance(detail, dict):
                old = detail.get("old_value", "")
                new = detail.get("new_value", "")
                html += f"<div class='changed'>~ {path}\n- {old}\n+ {new}</div>\n"
            else:
                html += f"<div class='added'>+ {path}: {detail}</div>\n"
        html += "</pre>"

    html += "</body></html>"
    return html
