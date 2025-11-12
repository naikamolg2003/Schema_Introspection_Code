BEGIN;

-- Set schema context
SET search_path TO billing, public;

-- 1. Add column
ALTER TABLE billing.invoices
ADD COLUMN IF NOT EXISTS payment_status TEXT DEFAULT 'pending';

-- 2. Replace function
DROP FUNCTION IF EXISTS billing.generate_invoice(INT);
CREATE FUNCTION billing.generate_invoice(customer_id INT)
RETURNS VOID AS $$
BEGIN
    UPDATE billing.invoices
    SET status = 'generated'
    WHERE customer_id = customer_id;
END;
$$ LANGUAGE plpgsql;

-- 3. Create procedure
DROP PROCEDURE IF EXISTS billing.archive_old_invoices(DATE);
CREATE PROCEDURE billing.archive_old_invoices(cutoff_date DATE)
LANGUAGE plpgsql
AS $$
BEGIN
    DELETE FROM billing.invoices
    WHERE invoice_date < cutoff_date;
END;
$$;

-- 4. Create table
DROP TABLE IF EXISTS billing.invoice_archive;
CREATE TABLE billing.invoice_archive (
    archive_id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL,
    invoice_data JSONB,
    archived_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Create sequence
DROP SEQUENCE IF EXISTS billing.invoice_ref_seq;
CREATE SEQUENCE billing.invoice_ref_seq
START WITH 1000
INCREMENT BY 1
OWNED BY billing.invoices.invoice_id;

COMMIT;
