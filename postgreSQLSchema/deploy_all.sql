--  Begin deployment
BEGIN;

    
--  Create schemas
\echo ' Creating schemas...'
\i schemas/createSchemas.sql

--  Create roles
\echo ' Creating roles...'
\i roles/createRoles.sql

--  Create core tables
\echo ' Creating core tables...'
\i core/table/customers.sql
\i core/table/plans.sql
\i core/table/services.sql
\i core/table/customer_plan.sql
\i core/table/customer_service.sql

--  Create composite types
\echo ' Creating composite types...'
\i core/compositeTypes/plan_summary.sql

--  Load core sample data
\echo ' Loading core sample data...'
\i core/table/sampleData/customers.sql
\i core/table/sampleData/plans.sql
\i core/table/sampleData/services.sql
\i core/table/sampleData/customer_plan.sql
\i core/table/sampleData/customer_service.sql

--  Create core functions
\echo ' Creating core functions...'
\i core/function/get_active_plan_summary.sql
\i core/function/get_customer_count.sql

--  Create billing tables
\echo ' Creating billing tables...'
\i billing/table/invoices.sql
\i billing/table/invoice_log.sql

--  Create billing sequences
\echo ' Creating billing sequences...'
\i billing/sequence/invoice_seq.sql

--  Create billing functions
\echo ' Creating billing functions...'
\i billing/function/log_invoice_insert.sql

--  Create billing procedures
\echo ' Creating billing procedures...'
\i billing/procedure/generate_invoice.sql

--  Create billing triggers
\echo ' Creating billing triggers...'
\i billing/trigger/trg_invoice_insert.sql

--  Create billing views
\echo ' Creating billing views...'
\i billing/view/active_invoices.sql

--  Commit deployment
COMMIT;

\echo ' Deployment completed successfully.'
