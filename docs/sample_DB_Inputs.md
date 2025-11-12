Let’s build a modular PostgreSQL database model for a telecom domain — ideal for billing, customer management, and service provisioning. I’ll break it into logical parts with table structures and sample data.

---

## 📦 Part 1: Core Entities — Customers, Plans, and Services

### 🧱 Table: `customers`

```sql
CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone_number VARCHAR(15) UNIQUE NOT NULL,
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Sample Data

```sql
INSERT INTO customers (full_name, email, phone_number, address) VALUES
('Amol Deshmukh', 'amol@example.com', '+919876543210', 'Mulshi, Pune'),
('Riya Sharma', 'riya@example.com', '+919812345678', 'Baner, Pune');
```

---

### 🧱 Table: `plans`

```sql
CREATE TABLE plans (
    plan_id SERIAL PRIMARY KEY,
    plan_name VARCHAR(50) NOT NULL,
    monthly_fee NUMERIC(10,2) NOT NULL,
    data_limit_gb INTEGER,
    voice_minutes INTEGER,
    sms_limit INTEGER,
    is_postpaid BOOLEAN DEFAULT TRUE
);
```

#### Sample Data

```sql
INSERT INTO plans (plan_name, monthly_fee, data_limit_gb, voice_minutes, sms_limit, is_postpaid) VALUES
('Silver Plan', 299.00, 10, 500, 100, FALSE),
('Gold Plan', 499.00, 50, 1000, 500, TRUE);
```

---

### 🧱 Table: `services`

```sql
CREATE TABLE services (
    service_id SERIAL PRIMARY KEY,
    service_name VARCHAR(50) NOT NULL,
    description TEXT
);
```

#### Sample Data

```sql
INSERT INTO services (service_name, description) VALUES
('Caller Tune', 'Custom caller tune service'),
('International Roaming', 'Global roaming for calls and data');
```

---

### 🧱 Table: `customer_plan`

```sql
CREATE TABLE customer_plan (
    customer_id INTEGER REFERENCES customers(customer_id),
    plan_id INTEGER REFERENCES plans(plan_id),
    start_date DATE NOT NULL,
    end_date DATE,
    is_active BOOLEAN DEFAULT TRUE,
    PRIMARY KEY (customer_id, plan_id, start_date)
);
```

#### Sample Data

```sql
INSERT INTO customer_plan (customer_id, plan_id, start_date) VALUES
(1, 2, '2025-11-01'),
(2, 1, '2025-10-15');
```

---

Would you like Part 2 next — covering billing, usage tracking, and service subscriptions? I can also provide ER diagrams or SQL views for reporting.

Absolutely — the relationships are already embedded via foreign keys and composite keys. Here's a quick breakdown of how the entities are connected, forming a normalized and relational PostgreSQL schema:

---

## 🔗 Entity Relationships Overview

| Table           | Relationship Type         | Connected To       | Description |
|----------------|---------------------------|--------------------|-------------|
| `customer_plan` | Many-to-One               | `customers`        | Each customer can have multiple plans over time |
| `customer_plan` | Many-to-One               | `plans`            | Each plan can be subscribed to by many customers |
| `customer_plan` | Composite Primary Key     | (`customer_id`, `plan_id`, `start_date`) | Ensures uniqueness of plan per customer per start date |
| `services`      | Independent               | —                  | Can be linked later via a `customer_service` table |
| `plans`         | Independent               | —                  | Can be extended with service bundles or pricing tiers |

---

## 🧩 Optional Extension: Service Subscription Mapping

To model which customers use which services, you can add:

### Table: `customer_service`

```sql
CREATE TABLE customer_service (
    customer_id INTEGER REFERENCES customers(customer_id),
    service_id INTEGER REFERENCES services(service_id),
    subscribed_on DATE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    PRIMARY KEY (customer_id, service_id)
);
```

#### Sample Data

```sql
INSERT INTO customer_service (customer_id, service_id, subscribed_on) VALUES
(1, 1, '2025-11-01'),
(2, 2, '2025-10-20');
```

---

Would you like me to continue with Part 2 — billing, usage tracking, and invoice generation? I can also generate an ER diagram or SQL views for reporting if you’re planning analytics or audit trails.

**PostgreSQL supports a rich set of database objects similar to Oracle, but with some key differences in terminology and structure.** Here's a mapped overview to help you relate Oracle PL/SQL concepts to PostgreSQL:

---

## 🧭 Oracle vs PostgreSQL Object Mapping

| Oracle Object        | PostgreSQL Equivalent         | Notes |
|----------------------|-------------------------------|-------|
| **User**             | Role                          | PostgreSQL uses `CREATE ROLE`; roles can own objects and log in if granted `LOGIN` |
| **Function**         | Function                      | Defined using `CREATE FUNCTION`; supports PL/pgSQL, SQL, Python (via extensions) |
| **Procedure**        | Procedure                     | Introduced in PostgreSQL 11; use `CALL` instead of `SELECT` |
| **Package**          | Schema                        | PostgreSQL lacks packages; schemas are used to group related functions |
| **Trigger**          | Trigger                       | Similar in both; PostgreSQL supports `BEFORE`, `AFTER`, `INSTEAD OF` |
| **Sequence**         | Sequence                      | Used for auto-incrementing values; same concept |
| **Type (Object Type)**| Composite Type / Domain / Enum| PostgreSQL supports custom types via `CREATE TYPE` |
| **Cursor**           | Cursor                        | Explicit cursors supported in PL/pgSQL; similar control flow |
| **View**             | View                          | Same concept; PostgreSQL also supports `MATERIALIZED VIEW` |
| **Synonym**          | Not supported                 | PostgreSQL does not have synonyms; use search_path or aliases |
| **Exception**        | Exception block in PL/pgSQL   | Similar error handling with `BEGIN ... EXCEPTION ... END` |
| **Job Scheduler (DBMS_SCHEDULER)** | `pg_cron`, `pgAgent`, or external tools | Not built-in; use extensions or OS-level schedulers |

---

## 🧠 Procedural Logic: PL/pgSQL vs PL/SQL

- **PL/pgSQL** is PostgreSQL’s procedural language, similar to PL/SQL.
- Supports:
  - Variables and constants
  - Control structures (`IF`, `LOOP`, `WHILE`, `FOR`)
  - Exception handling (`EXCEPTION WHEN`)
  - Transactions (`BEGIN`, `COMMIT`, `ROLLBACK`)
- Example function:
  ```sql
  CREATE OR REPLACE FUNCTION get_customer_count()
  RETURNS INTEGER AS $$
  DECLARE
    count INTEGER;
  BEGIN
    SELECT COUNT(*) INTO count FROM customers;
    RETURN count;
  END;
  $$ LANGUAGE plpgsql;
  ```

---

## 🧩 Extensibility

PostgreSQL allows:
- **Custom aggregates**
- **Foreign data wrappers (FDW)** for external sources
- **Extensions** like `PostGIS`, `pg_stat_statements`, `uuid-ossp`

---

Would you like a cheat sheet for PL/SQL-to-PL/pgSQL syntax conversion or a sample migration of a package to PostgreSQL schema + functions?

Perfect — let’s expand your telecom PostgreSQL model to showcase a wide range of supported database objects. This will give you a comprehensive playground similar to Oracle, with schemas, roles, functions, procedures, types, and more.

---

## 🧱 1. Schemas

PostgreSQL uses schemas to organize objects. Let’s define two:

```sql
CREATE SCHEMA core;
CREATE SCHEMA billing;
```

- `core`: for customer, plan, and service data
- `billing`: for usage, invoices, and financial logic

---

## 👤 2. Roles

```sql
CREATE ROLE telecom_admin LOGIN PASSWORD 'securepass' CREATEDB;
CREATE ROLE billing_user LOGIN PASSWORD 'readonlypass';
GRANT USAGE ON SCHEMA billing TO billing_user;
```

- `telecom_admin`: full access
- `billing_user`: read-only access to billing schema

---

## 🧩 3. Composite Type

```sql
CREATE TYPE core.plan_summary AS (
    plan_name TEXT,
    monthly_fee NUMERIC,
    data_limit_gb INTEGER,
    voice_minutes INTEGER
);
```

Used for returning structured rows from functions.

---

## 🧠 4. Function (Read-only)

```sql
CREATE OR REPLACE FUNCTION core.get_active_plan_summary(cust_id INT)
RETURNS core.plan_summary AS $$
DECLARE
    summary core.plan_summary;
BEGIN
    SELECT p.plan_name, p.monthly_fee, p.data_limit_gb, p.voice_minutes
    INTO summary
    FROM core.customer_plan cp
    JOIN core.plans p ON cp.plan_id = p.plan_id
    WHERE cp.customer_id = cust_id AND cp.is_active = TRUE
    LIMIT 1;
    RETURN summary;
END;
$$ LANGUAGE plpgsql;
```

---

## 🛠️ 5. Procedure (Write operation)

```sql
CREATE OR REPLACE PROCEDURE billing.generate_invoice(cust_id INT, usage_gb INT, call_minutes INT)
LANGUAGE plpgsql
AS $$
DECLARE
    base_fee NUMERIC;
    extra_data NUMERIC := GREATEST(usage_gb - 50, 0) * 10;
    extra_calls NUMERIC := GREATEST(call_minutes - 1000, 0) * 0.5;
    total NUMERIC;
BEGIN
    SELECT monthly_fee INTO base_fee
    FROM core.customer_plan cp
    JOIN core.plans p ON cp.plan_id = p.plan_id
    WHERE cp.customer_id = cust_id AND cp.is_active = TRUE;

    total := base_fee + extra_data + extra_calls;

    INSERT INTO billing.invoices (customer_id, amount, generated_on)
    VALUES (cust_id, total, CURRENT_DATE);
END;
$$;
```

---

## 📄 6. View

```sql
CREATE VIEW billing.active_invoices AS
SELECT i.*, c.full_name
FROM billing.invoices i
JOIN core.customers c ON i.customer_id = c.customer_id
WHERE i.paid = FALSE;
```

---

## 🔄 7. Trigger + Function

```sql
CREATE OR REPLACE FUNCTION billing.log_invoice_insert()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO billing.invoice_log (customer_id, amount, log_time)
    VALUES (NEW.customer_id, NEW.amount, CURRENT_TIMESTAMP);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_invoice_insert
AFTER INSERT ON billing.invoices
FOR EACH ROW EXECUTE FUNCTION billing.log_invoice_insert();
```

---

## 📊 8. Sequence

```sql
CREATE SEQUENCE billing.invoice_seq START 1000;
```

Used for invoice IDs or other auto-generated values.

---

Would you like me to generate sample data for the `billing` schema next — including usage records and invoices? I can also provide a schema diff snapshot to test your CI_CD DB Tool.

Yes, you can absolutely store the above responses directly in VS Code — here are a few clean and developer-friendly ways to do it:

---

## 🗂️ 1. Create a Markdown Documentation Folder

Organize everything into a `docs/` folder:

```
project-root/
├── docs/
│   ├── README.md
│   ├── telecom_schema.sql
│   ├── sample_data.sql
│   ├── functions_and_procedures.sql
│   ├── roles_and_schemas.sql
│   └── object_types.sql
```

- Paste each section into its respective `.sql` or `.md` file.
- Use VS Code’s Markdown preview (`Ctrl + Shift + V`) to view `.md` files.

---

## 📄 2. Use `.sql` Files for Executable Snippets

For SQL objects (tables, functions, procedures), create `.sql` files:

- `telecom_schema.sql`: table definitions
- `sample_data.sql`: `INSERT` statements
- `functions_and_procedures.sql`: PL/pgSQL logic
- `roles_and_schemas.sql`: `CREATE ROLE`, `CREATE SCHEMA`
- `object_types.sql`: `CREATE TYPE`, `SEQUENCE`, `TRIGGER`

You can run these directly in VS Code using:
- PostgreSQL extension (e.g., **PostgreSQL by Microsoft**)
- Connected database via `.env` or launch config

---

## 🧠 3. Use a `.vscode/` Workspace Config (Optional)

If you want to automate tasks like snapshot generation or schema diffing:

- Create `.vscode/tasks.json` for CLI commands
- Add `.vscode/launch.json` for debugging Python scripts

---

## 🧪 4. Use Jupyter Notebook for Interactive SQL + Python

Install the Jupyter extension and create a `.ipynb` notebook:

- Run Python functions and SQL queries side by side
- Great for testing `get_active_plan_summary()` or `generate_invoice()`

---

Would you like me to generate the actual file content for each `.sql` or `.md` file so you can copy-paste it cleanly into VS Code? I can also help you set up a Git repo structure with commit-ready folders.