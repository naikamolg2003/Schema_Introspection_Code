Here’s a production-grade deployment script for your PostgreSQL telecom database, designed to run from the root folder `POSTGRESQLSCHEMA`. It applies best practices for dependency ordering, error handling, modularity, and idempotency.

---

## ✅ Best Practices Applied

- **Transactional safety**: Uses `BEGIN ... COMMIT` to ensure atomic deployment.
- **Dependency-aware ordering**: Schemas → Roles → Tables → Sequences → Functions → Procedures → Triggers → Views.
- **Modular structure**: Each object type is loaded from its own folder.
- **Idempotency**: Assumes each script handles `DROP IF EXISTS` or `CREATE OR REPLACE` where applicable.
- **Relative paths**: Uses `\i` for clean inclusion from subfolders.

---

## 📄 `deploy_all.sql` (Place in `POSTGRESQLSCHEMA`)

```sql
-- 🏁 Begin deployment
BEGIN;

-- 📦 Create schemas
\echo 'Creating schemas...'
\i schemas/createSchemas.sql

-- 👤 Create roles
\echo 'Creating roles...'
\i roles/createRoles.sql

-- 🧱 Create tables
\echo 'Creating billing tables...'
\i billing/table/invoices.sql
\i billing/table/invoice_log.sql

-- 🔢 Create sequences
\echo 'Creating billing sequences...'
\i billing/sequence/invoice_seq.sql

-- 🧠 Create functions
\echo 'Creating billing functions...'
\i billing/function/log_invoice_insert.sql

-- 🛠️ Create procedures
\echo 'Creating billing procedures...'
\i billing/procedure/generate_invoice.sql

-- 🔁 Create triggers
\echo 'Creating billing triggers...'
\i billing/trigger/trg_invoice_insert.sql

-- 👓 Create views
\echo 'Creating billing views...'
\i billing/view/active_invoices.sql

-- 📊 Load sample data (optional)
\echo 'Loading sample data...'
-- Uncomment if sampleData scripts exist
-- \i billing/table/sampleData/invoices_sample.sql
-- \i billing/table/sampleData/invoice_log_sample.sql

-- ✅ Commit deployment
COMMIT;

\echo '✅ Deployment completed successfully.'
```

---

## 🧠 How to Run

From your terminal (inside `POSTGRESQLSCHEMA`):

```bash
psql -U your_user -d telecom -f deploy_all.sql
```

Replace `your_user` with your PostgreSQL username.

---

Would you like me to generate a matching `rollback.sql` for safe teardown, or a shell script wrapper for automated deployment across environments?