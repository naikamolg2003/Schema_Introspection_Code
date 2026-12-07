-- ============================
-- 🧾 Modified Table: invoice_lines
-- ============================

DROP TABLE IF EXISTS invoice_lines CASCADE;

CREATE TABLE invoice_lines (
    id BIGSERIAL PRIMARY KEY,
    invoice_id BIGINT REFERENCES invoices(id) ON DELETE CASCADE,
    subscription_id BIGINT REFERENCES subscriptions(id),
    usage_record_id BIGINT REFERENCES usage_records(id),
    description TEXT,
    quantity NUMERIC(18,6),
    unit_price NUMERIC(12,6),
    line_amount NUMERIC(12,2),
    tax_rate NUMERIC(5,2) DEFAULT 18.00,
    discount NUMERIC(12,2) DEFAULT 0.00
);

-- ============================
-- 🧾 Modified Table: payments
-- ============================

DROP TABLE IF EXISTS payments CASCADE;

CREATE TABLE payments (
    id BIGSERIAL PRIMARY KEY,
    invoice_id BIGINT REFERENCES invoices(id) ON DELETE CASCADE,
    paid_at TIMESTAMPTZ DEFAULT now(),
    amount NUMERIC(12,2) NOT NULL,
    method VARCHAR(50),
    status VARCHAR(20) DEFAULT 'pending',
    reference TEXT
);

-- ============================
-- 🔁 Trigger Function: auto_calculate_line_amount
-- ============================

CREATE OR REPLACE FUNCTION auto_calculate_line_amount()
RETURNS TRIGGER AS $$
BEGIN
    NEW.line_amount := (NEW.quantity * NEW.unit_price) * (1 + NEW.tax_rate / 100) - NEW.discount;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ✅ Create trigger (no drop needed if table was recreated)
CREATE TRIGGER trg_calc_line_amount
BEFORE INSERT OR UPDATE ON invoice_lines
FOR EACH ROW
EXECUTE FUNCTION auto_calculate_line_amount();

-- ============================
-- 🔁 Trigger Function: log_payment_status
-- ============================

CREATE OR REPLACE FUNCTION log_payment_status()
RETURNS TRIGGER AS $$
BEGIN
    RAISE NOTICE 'Payment status changed for invoice %: %', NEW.invoice_id, NEW.status;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_log_payment_status
AFTER UPDATE OF status ON payments
FOR EACH ROW
EXECUTE FUNCTION log_payment_status();

-- ============================
-- 🛠️ Procedure: apply_bulk_discount
-- ============================

CREATE OR REPLACE PROCEDURE apply_bulk_discount(min_quantity NUMERIC, discount_rate NUMERIC)
LANGUAGE plpgsql
AS $$
BEGIN
    UPDATE invoice_lines
    SET discount = (quantity * unit_price) * discount_rate / 100
    WHERE quantity >= min_quantity;
END;
$$;

-- Example usage:
-- CALL apply_bulk_discount(10, 5);

-- ============================
-- 🧪 Function: is_high_value_payment
-- ============================

CREATE OR REPLACE FUNCTION is_high_value_payment(payment_id BIGINT)
RETURNS BOOLEAN AS $$
DECLARE
    amt NUMERIC;
BEGIN
    SELECT amount INTO amt FROM payments WHERE id = payment_id;
    RETURN amt > 10000;
END;
$$ LANGUAGE plpgsql;

-- Example usage:
-- SELECT is_high_value_payment(101);
