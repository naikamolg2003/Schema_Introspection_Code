# Schema Analyzer

Schema Analyzer is a PostgreSQL schema change analyzer for CI/CD database deployments. It captures database objects before and after code movement, compares the two schemas, and produces reports that help teams evaluate the impact of a database change before it reaches production.

The project's central purpose is to identify cascading effects—not merely list SQL or metadata differences. A database change can affect application queries, stored procedures, views, triggers, sequences, billing logic, report generation, data migration, or rollback behavior. Schema Analyzer turns a detected change into structured evidence that can be reviewed manually or sent to an LLM for testing recommendations.

## Why It Exists

Database changes are often deployed after application code, or as part of the same CI/CD release. Even a small column, constraint, index, function, procedure, view, or trigger change can have downstream effects across services and workflows.

Schema Analyzer is intended to reduce release surprises by answering:

- What database objects changed?
- Which objects were added, removed, or modified?
- Did a table structure, key, index, trigger, view, sequence, function, or procedure change?
- What application areas and test scenarios could be affected?
- What data, integration, migration, or rollback testing should be performed?

An LLM is the decision-making component in the intended workflow. It evaluates the normalized JSON diff and the context of the database change, then proposes a risk-focused testing plan and identifies likely cascading effects. The current repository provides deterministic schema discovery and diff generation; LLM integration is the next extension point.

## High-Level Workflow

1. **Discover** the live PostgreSQL schema.
2. **Capture** a timestamped JSON snapshot.
3. **Compare** an older snapshot with a newer snapshot.
4. **Normalize** the diff by ignoring metadata such as timestamps and object order.
5. **Report** all additions, removals, and value changes as JSON and HTML.
6. **Analyze** the diff with an LLM as part of CI/CD to recommend testing and release safeguards.

## Database Objects Covered

The introspection module reads user-defined objects from the PostgreSQL `public` schema:

- Base tables
- Columns and column types
- Primary, foreign, and unique-key metadata
- Indexes
- Triggers
- Views
- Sequences and their table-column usage
- Functions
- Procedures

The project is designed to expand to additional PostgreSQL objects, such as constraints, domains, composite types, and row-level security policies.

## Cascade and Testing Evaluation

Schema differences are passed to an LLM so that the model can reason across related database objects and application behavior. Example recommendations include:

- Regression tests for CRUD operations when a table or column changes
- Data migration and backfill validation
- Foreign-key, cascade-delete, and referential-integrity tests
- Index and query-performance validation
- Trigger execution and audit-log verification
- View query and reporting validation
- Sequence reset, allocation, and restart testing
- Function/procedure contract and return-value testing
- Payment, invoice, tax, discount, or billing calculation regression tests
- Rollback and recovery testing
- API, service, batch job, and integration tests

The LLM should treat the JSON diff as evidence, not as proof of all downstream effects. Findings should be ranked by risk and paired with explicit test targets so a human reviewer can validate or override the recommendations.

## Repository Layout

- `main.py` — connects to PostgreSQL and generates a schema snapshot
- `db_connect.py` — PostgreSQL connection handling
- `object_discovery.py` — discovers tables and related database objects
- `diff_engine.py` — computes normalized DeepDiff output
- `compare_snapshots.py` — loads two snapshots and produces JSON and HTML reports
- `compare_snapshots_advanced.py` — alternate comparison entry point using shared utilities
- `html_renderer.py` — renders the advanced diff as HTML
- `utils.py` — JSON loading and diff filename helpers
- `dummy_postgres_db/` — example before-and-after PostgreSQL schemas and billing changes

## Requirements

- Python 3
- PostgreSQL
- `psycopg2`
- `deepdiff`

Install the Python dependencies:

```bash
pip install psycopg2 deepdiff
```

## Configuration

Configure the PostgreSQL connection in `main.py`:

```python
config = {
    "host": "localhost",
    "port": "5432",
    "database": "telecom",
    "user": "postgres",
    "password": "change-me",
    "schema_version": None,
    "timestamp": None
}
```

Keep database credentials outside source control. In a CI/CD environment, use environment variables or a secret manager and map them into the configuration.

`schema_version` and `timestamp` may be explicitly supplied. When omitted, they are generated from the current date and time.

## Generate a Schema Snapshot

Run the snapshot generator after a database migration or schema deployment:

```bash
python main.py
```

Example output:

```text
schema_snapshot_v20251106_20251106T193844.json
```

Each snapshot contains:

```json
{
  "schema_version": "v20251106",
  "timestamp": "2025-11-06T19:38:44+05:30",
  "objects": {}
}
```

The `objects` section contains the discovered table, view, sequence, function, and procedure definitions.

## Compare Two Snapshots

Set the before and after snapshot filenames in `compare_snapshots.py`:

```python
OLD_FILE = "schema_snapshot_v20251106_20251106T193844.json"
NEW_FILE = "schema_snapshot_v20251106_20251106T201044.json"
```

Then run:

```bash
python compare_snapshots.py
```

The comparison produces:

```text
schema_diff_<old-version>_to_<new-version>.json
schema_diff_<old-version>_to_<new-version>.html
```

The alternate comparison entry point can be run with:

```bash
python compare_snapshots_advanced.py
```

## Diff Behavior

The comparison uses DeepDiff with ordered lists ignored and volatile snapshot metadata excluded. A typical JSON diff contains sections such as:

- `dictionary_item_added` — a new object or property
- `dictionary_item_removed` — a deleted object or property
- `iterable_item_added` — a new item in a collection
- `iterable_item_removed` — a removed item from a collection
- `values_changed` — an existing value that changed

For example:

```json
{
  "values_changed": {
    "root['tables']['payments']['columns'][5]": {
      "old_value": "null",
      "new_value": "pending"
    }
  }
}
```

The HTML report presents the same structured changes in a human-readable format.

## CI/CD Integration

A release pipeline can use the snapshots and diff in this sequence:

```text
Before migration snapshot
        |
        v
Apply database migration
        |
        v
After migration snapshot
        |
        v
Generate JSON and HTML diffs
        |
        v
Send normalized diff to an LLM
        |
        v
Generate risk-ranked test recommendations
        |
        v
Run required tests or require approval
        |
        v
Deploy application code or roll back
```

For a CI gate, fail or flag the build when:

- A release drops or renames a column or table
- A constraint or foreign key changes
- A function or view definition changes unexpectedly
- A trigger or procedure changes mutation behavior
- A migration modifies financial or billing calculations
- A diff indicates a high-risk backward-compatibility issue

## LLM Decision Interface

The diff JSON is suitable input for a future LLM integration. A prompt should include the old and new schema object data or the normalized diff, plus deployment context such as:

- Changed application services
- Database engine and migration tool
- Downtime or zero-downtime requirements
- Data volume
- Existing test suites
- Regulatory or financial sensitivity
- Rollback and backup strategy

The LLM response should be structured enough for automation, for example:

```text
Risk:
Affected objects:
Cascade effects:
Required tests:
Optional tests:
Regression risks:
Rollback concerns:
Confidence:
Human review required:
```

LLM output should be advisory. It should not replace schema validation, migration tests, database backups, or human approval.

## Example Migration Assets

The `dummy_postgres_db` directory contains sample PostgreSQL changes for a telecom billing scenario:

- `before/create_schema.sql` — baseline tables, billing functions, and a customer view
- `before/sample_data.sql` — baseline sample data
- `after/customer_schema_update.sql` — customer, audit, sequence, trigger, procedure, and email-validation changes
- `after/invoice_payments_patch.sql` — invoice line, payment, trigger, procedure, and payment-validation changes

These assets demonstrate schema changes that can affect billing calculations, customer data, audit behavior, invoices, payments, and stored database logic.

## Limitations

- Schema discovery targets the `public` schema.
- The snapshot and comparison scripts currently use local, hardcoded filenames in some entry points.
- The LLM recommendation module is not yet implemented.
- DeepDiff identifies structural differences; it does not automatically determine all application-side impact.
- Database objects not included in `object_discovery.py` are not currently captured.
- No test suite is included in the current repository.

## Security

- Do not commit database passwords or API credentials.
- Use least-privilege credentials for snapshot discovery.
- Restrict generated reports if they contain schema details considered sensitive.
- Keep LLM requests and prompts within your approved security and data-boundary requirements.
- A self-hosted model may be preferable when schema metadata contains regulated or confidential information.
