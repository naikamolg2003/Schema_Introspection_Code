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

### 📸 Snapshot generation

Run the schema capture:

```powershell
# Windows PowerShell (from workspace root)
.venv\Scripts\Activate.ps1      # activate virtual env
python main.py
```

This project now creates snapshot folders using the new naming convention:

```
schema_snapshot_ddmmyyyy_n
```

Where:
- `ddmmyyyy` is the date when the snapshot was taken (e.g. `29112025` for 29 Nov 2025)
- `n` is a global running counter (1, 2, 3, ...)

Examples:
- `schema_snapshot_29112025_1`
- `schema_snapshot_29112025_2`

The running counter continues globally across days (so counters are not reset each day).

---

### 🔍 Schema comparison

Run the comparison tool from the workspace root. The script automatically detects the two most-recent snapshots and compares them (it looks for the highest running-number `n` and compares `n-1` → `n`):

```powershell
python compare_schema_snapshots.py
```

Behavior:
- The script only supports the `schema_snapshot_ddmmyyyy_n` folder format.
- It finds the snapshot pair `(prev, curr)` by taking the maximum `n` present and using `(n-1, n)`.
- If no suitable pair exists it prints a helpful message:

```
No suitable `schema_snapshot_ddmmyyyy_n` folders found.
Need at least two (for example: schema_snapshot_29112025_1 and schema_snapshot_29112025_2).
```

Outputs:

- Human-readable stdout summary (printed to the console).
- A machine-readable JSON file with the comparison result. Filename format:

```
schema_compare_{prev_n}_{curr_n}.json
```

Example: comparing `schema_snapshot_29112025_1` → `schema_snapshot_29112025_2` produces `schema_compare_1_2.json`.

---

### 📂 Output format

The comparison produces a single JSON file (and prints a readable summary). The JSON is structured, human- and machine-friendly. Example structure produced by `compare_schema_snapshots.py`:

```json
{
  "generated_at": "2025-11-29T13:45:00+05:30",
  "prev_snapshot": "schema_snapshot_29112025_1",
  "curr_snapshot": "schema_snapshot_29112025_2",
  "summary": {
    "total_changes": 9,
    "added": 2,
    "column_added": 1,
    "modified": 6
  },
  "files": {
    "columns.json": [ { "change": "added", "object": "billing.invoice_archive" }, ... ],
    "functions.json": [ { "change": "modified", "object": "billing.generate_invoice", "before": null, "after": { ... } } ],
    "roles.json": [],
    ...
  }
}
```

Notes:
- `generated_at` uses the system/local timestamp (ISO-8601 with timezone) so it matches your machine clock.
- The `files` object maps each JSON source filename to an array of change objects. Change objects follow the pattern: `{ "file": "...", "object": "...", "change": "added|removed|modified|column_added|column_removed|column_modified", "before": ..., "after": ... }`.
- The produced filename follows: `schema_compare_{prev_n}_{curr_n}.json` (e.g. `schema_compare_1_2.json`).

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