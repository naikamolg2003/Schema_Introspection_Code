CREATE OR REPLACE FUNCTION billing.log_invoice_insert()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO billing.invoice_log (customer_id, amount, log_time)
    VALUES (NEW.customer_id, NEW.amount, CURRENT_TIMESTAMP);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
