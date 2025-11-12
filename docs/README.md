Here’s your polished and syntactically corrected `README.md`, Amol — now fully consistent, clean, and ready for GitHub or internal documentation. I’ve fixed indentation, markdown formatting, and removed redundant lines while preserving your modular, developer-friendly tone.

---

## 📘 CI_CD DB Tool

A modular PostgreSQL schema analyzer and comparison utility designed for CI/CD pipelines, schema audits, and version tracking. It captures every user-defined object in the `public` schema and produces timestamped JSON snapshots and interactive HTML diffs.

---

### 🚀 Features

- 🔍 Full schema introspection:
  - Tables, columns, keys, indexes, triggers  
  - Views, sequences, functions, procedures
- 🧠 Smart comparison:
  - Ignores cosmetic changes and object order  
  - Skips volatile metadata (e.g., timestamps)  
  - Normalizes whitespace and formatting
- 📦 Outputs:
  - Machine-readable `.json` snapshot and diff  
  - Human-friendly `.html` report with collapsible sections
- 🧩 Extensible:
  - Modular design for CLI, Git hooks, or CI/CD integration

---

### 🛠️ Setup

1. **Clone the repository:**
   ```bash
   git clone https://your-repo-url
   cd schemaAnalyzer
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   ```

3. **Configure VS Code to use the virtual environment:**
   - Open the Command Palette (`Ctrl + Shift + P`)
   - Type and select: `Python: Select Interpreter`
   - Choose the interpreter from your `.venv` folder (e.g., `./venv/bin/python` or `.\venv\Scripts\python.exe`)

4. **Install dependencies:**
   ```bash
   pip install psycopg2 deepdiff
   pip install sqlalchemy psycopg2 pandas
   python.exe -m pip install --upgrade pip
   pip install sqlalchemy
   ```

---

### ⚙️ Configuration

Edit `main.py` with your PostgreSQL credentials:

```python
config = {
    "host": "localhost",
    "port": "5432",
    "database": "your_database",
    "user": "your_user",
    "password": "your_password",
    "schema_version": None,  # Optional override
    "timestamp": None        # Optional override
}
```

---

### 📸 Snapshot Generation

Run the schema capture:

```bash
python main.py
```

This creates a file like:

```
schema_snapshot_v20251106_20251106T193200_0530.json
```

---

### 🔍 Schema Comparison

Compare two snapshots:

```bash
python compare_snapshots.py
```

Edit `compare_snapshots.py` to specify:

```python
OLD_FILE = "schema_snapshot_v20251106_20251106T193200_0530.json"
NEW_FILE = "schema_snapshot_v20251107_20251107T101500_0530.json"
```

**Outputs:**

- `schema_diff_v20251106_to_v20251107.json`  
- `schema_diff_v20251106_to_v20251107.html`

---

### 📂 Output Format

#### Snapshot (`.json`)

```json
{
  "schema_version": "v20251106",
  "timestamp": "2025-11-06T19:32:00+05:30",
  "objects": {
    "tables": { ... },
    "views": [ ... ],
    "sequences": [ ... ],
    "functions": [ ... ],
    "procedures": [ ... ]
  }
}
```

#### Diff (`.json`)

```json
{
  "dictionary_item_added": {
    "root['tables']['new_table']": { ... }
  },
  "values_changed": {
    "root['functions']['calculate_tax']['definition']": {
      "old_value": "...",
      "new_value": "..."
    }
  }
}
```

#### Diff (`.html`)

- Interactive report with collapsible sections  
- Highlights added, removed, and changed objects  
- Includes metadata and links to JSON diff

---

### 🧩 Extensibility Ideas

- Add CLI arguments for dynamic file input  
- Integrate with Git pre-commit hooks  
- Trigger snapshot/diff in CI pipelines  
- Add support for domains, composite types, constraints

---

### 📄 License

MIT License — free to use, modify, and integrate.

---

Would you like me to generate a matching `requirements.txt`, `.gitignore`, or a CLI wrapper script next? I can also help modularize `main.py` and `compare_snapshots.py` for better testability.