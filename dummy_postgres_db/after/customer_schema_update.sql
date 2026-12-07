-- ============================
-- 🔢 Sequence: customer_id_seq
-- ============================

DROP SEQUENCE IF EXISTS customer_id_seq;
CREATE SEQUENCE customer_id_seq START 1000 INCREMENT 1;

-- ============================
-- 🧾 Table: customers
-- ============================

DROP TABLE IF EXISTS customers CASCADE;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY DEFAULT nextval('customer_id_seq'),
    full_name VARCHAR(100) NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone_number VARCHAR(15),
    signup_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    loyalty_points INTEGER DEFAULT 0
);

-- ============================
-- 📋 Table: customer_audit
-- ============================

DROP TABLE IF EXISTS customer_audit;

CREATE TABLE customer_audit (
    audit_id SERIAL PRIMARY KEY,
    customer_id INTEGER,
    action TEXT,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================
-- 🔁 Trigger Function: log_customer_change
-- ============================

CREATE OR REPLACE FUNCTION log_customer_change()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO customer_audit (customer_id, action)
    VALUES (NEW.customer_id, TG_OP);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ✅ Trigger on INSERT and UPDATE
CREATE TRIGGER customer_audit_trigger
AFTER INSERT OR UPDATE ON customers
FOR EACH ROW
EXECUTE FUNCTION log_customer_change();

-- ============================
-- 🧪 Function: is_valid_email
-- ============================

CREATE OR REPLACE FUNCTION is_valid_email(email TEXT)
RETURNS BOOLEAN AS $$
BEGIN
    RETURN email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$';
END;
$$ LANGUAGE plpgsql;

-- ============================
-- 🛠️ Procedure: insert_bulk_customers
-- ============================

CREATE OR REPLACE PROCEDURE insert_bulk_customers(IN data JSON)
LANGUAGE plpgsql
AS $$
DECLARE
    item JSON;
BEGIN
    FOR item IN SELECT * FROM json_array_elements(data)
    LOOP
        INSERT INTO customers (full_name, email, phone_number)
        VALUES (
            item->>'full_name',
            item->>'email',
            item->>'phone_number'
        );
    END LOOP;
END;
$$;

-- ============================
-- 🧪 Sample Usage
-- ============================

-- CALL insert_bulk_customers(
--     '[{"full_name":"Alice","email":"alice@example.com","phone_number":"1234567890"},
--       {"full_name":"Bob","email":"bob@example.com","phone_number":"9876543210"}]'::json
-- );

-- SELECT full_name FROM customers WHERE is_valid_email(email);
