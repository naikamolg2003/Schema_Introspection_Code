-- Postpaid Telecom Billing Simulation schema and business logic
-- PostgreSQL 12+

BEGIN;

-- Customers
DROP TABLE IF EXISTS invoice_lines CASCADE;
DROP TABLE IF EXISTS payments CASCADE;
DROP TABLE IF EXISTS invoices CASCADE;
DROP TABLE IF EXISTS usage_records CASCADE;
DROP TABLE IF EXISTS subscriptions CASCADE;
DROP TABLE IF EXISTS phone_numbers CASCADE;
DROP TABLE IF EXISTS postpaid_plans CASCADE;
DROP TABLE IF EXISTS customers CASCADE;

CREATE TABLE customers (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    billing_address TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Plans (pricing)
CREATE TABLE postpaid_plans (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    monthly_rental NUMERIC(12,2) DEFAULT 0,
    call_per_minute NUMERIC(12,6) DEFAULT 0, -- currency per minute
    sms_per_unit NUMERIC(12,6) DEFAULT 0,    -- currency per SMS
    data_per_mb NUMERIC(12,6) DEFAULT 0,     -- currency per MB
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Phone numbers
CREATE TABLE phone_numbers (
    id BIGSERIAL PRIMARY KEY,
    number VARCHAR(32) UNIQUE NOT NULL,
    customer_id BIGINT REFERENCES customers(id) ON DELETE CASCADE,
    active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Subscriptions linking customers, plan and phone number
CREATE TABLE subscriptions (
    id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT REFERENCES customers(id) ON DELETE CASCADE,
    phone_number_id BIGINT REFERENCES phone_numbers(id) ON DELETE CASCADE,
    plan_id BIGINT REFERENCES postpaid_plans(id),
    start_date DATE NOT NULL,
    end_date DATE,
    active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Usage records (CDRs). usage_type: voice, sms, data
CREATE TABLE usage_records (
    id BIGSERIAL PRIMARY KEY,
    subscription_id BIGINT REFERENCES subscriptions(id) ON DELETE CASCADE,
    usage_type VARCHAR(10) NOT NULL CHECK (usage_type IN ('voice','sms','data')),
    usage_ts TIMESTAMPTZ NOT NULL,
    duration_seconds INT DEFAULT 0,         -- for voice
    quantity NUMERIC(18,6) DEFAULT 0,      -- for data MB or sms count
    unit_price NUMERIC(12,6),              -- computed unit price used
    charged_amount NUMERIC(12,2),          -- computed charged amount for this record
    billed BOOLEAN DEFAULT false,          -- whether included on an invoice
    created_at TIMESTAMPTZ DEFAULT now()
);
CREATE INDEX idx_usage_subscription_ts ON usage_records(subscription_id, usage_ts);

-- Invoices (per customer per period)
CREATE TABLE invoices (
    id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT REFERENCES customers(id) ON DELETE CASCADE,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    generated_at TIMESTAMPTZ DEFAULT now(),
    total_before_tax NUMERIC(12,2) DEFAULT 0,
    tax_amount NUMERIC(12,2) DEFAULT 0,
    total_amount NUMERIC(12,2) DEFAULT 0,
    paid BOOLEAN DEFAULT false
);

-- Invoice lines (optional per usage record)
CREATE TABLE invoice_lines (
    id BIGSERIAL PRIMARY KEY,
    invoice_id BIGINT REFERENCES invoices(id) ON DELETE CASCADE,
    subscription_id BIGINT REFERENCES subscriptions(id),
    usage_record_id BIGINT REFERENCES usage_records(id),
    description TEXT,
    quantity NUMERIC(18,6),
    unit_price NUMERIC(12,6),
    line_amount NUMERIC(12,2)
);

-- Payments
CREATE TABLE payments (
    id BIGSERIAL PRIMARY KEY,
    invoice_id BIGINT REFERENCES invoices(id) ON DELETE CASCADE,
    paid_at TIMESTAMPTZ DEFAULT now(),
    amount NUMERIC(12,2) NOT NULL,
    method VARCHAR(50)
);

-- Simple tax table (can be expanded later)
DROP TABLE IF EXISTS tax_rates CASCADE;
CREATE TABLE tax_rates (
    id SMALLSERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    rate NUMERIC(5,4) NOT NULL DEFAULT 0.0 -- fraction, e.g. 0.15 = 15%
);
INSERT INTO tax_rates (name, rate) VALUES ('VAT', 0.15) ON CONFLICT DO NOTHING;


-- Business logic functions

-- calculate charge: returns record (unit_price numeric, charged numeric)
CREATE OR REPLACE FUNCTION calculate_charge(subscription_id_input BIGINT, utype TEXT, duration_seconds INT, quantity NUMERIC)
RETURNS TABLE(unit_price NUMERIC, charged_amount NUMERIC) LANGUAGE plpgsql AS $$
DECLARE
    plan_row postpaid_plans%ROWTYPE;
    minutes NUMERIC;
BEGIN
    SELECT p.* INTO plan_row
    FROM subscriptions s
    JOIN postpaid_plans p ON p.id = s.plan_id
    WHERE s.id = subscription_id_input
    LIMIT 1;

    IF plan_row.id IS NULL THEN
        RAISE EXCEPTION 'No plan found for subscription %', subscription_id_input;
    END IF;

    IF utype = 'voice' THEN
        -- charge by minute (pro-rate by seconds)
        minutes := GREATEST(1, ceil(duration_seconds::numeric / 60.0));
        unit_price := plan_row.call_per_minute; -- per minute
        charged_amount := round(unit_price * minutes, 2);
    ELSIF utype = 'sms' THEN
        unit_price := plan_row.sms_per_unit; -- per SMS
        charged_amount := round(unit_price * COALESCE(quantity,1), 2);
    ELSIF utype = 'data' THEN
        -- quantity assumed in MB
        unit_price := plan_row.data_per_mb; -- per MB
        charged_amount := round(unit_price * COALESCE(quantity,0), 2);
    ELSE
        RAISE EXCEPTION 'Unknown usage type: %', utype;
    END IF;

    RETURN NEXT;
END;
$$;

-- generate invoice for a customer for a period. It will:
-- 1) find all non-billed usage_records belonging to customer's subscriptions for the period
-- 2) compute price per record via calculate_charge
-- 3) create invoice and invoice_lines
-- 4) mark usage_records as billed

CREATE OR REPLACE FUNCTION generate_invoice_for_customer(cust_id BIGINT, period_start DATE, period_end DATE)
RETURNS BIGINT LANGUAGE plpgsql AS $$
DECLARE
    inv_id BIGINT;
    rec RECORD;
    up NUMERIC;
    ch NUMERIC;
    tax_rate NUMERIC := (SELECT rate FROM tax_rates WHERE name = 'VAT' LIMIT 1);
    subtotal NUMERIC := 0;
BEGIN
    -- create invoice header (totals updated later)
    INSERT INTO invoices(customer_id, period_start, period_end)
    VALUES (cust_id, period_start, period_end)
    RETURNING id INTO inv_id;

    FOR rec IN
        SELECT ur.*
        FROM usage_records ur
        JOIN subscriptions s ON s.id = ur.subscription_id
        WHERE s.customer_id = cust_id
          AND ur.billed = false
          AND ur.usage_ts >= period_start::timestamptz
          AND ur.usage_ts < (period_end::timestamptz + interval '1 day')
        ORDER BY ur.usage_ts
    LOOP
        -- compute price
        SELECT unit_price, charged_amount INTO up, ch
          FROM calculate_charge(rec.subscription_id, rec.usage_type, rec.duration_seconds, rec.quantity);

        -- insert invoice line
        INSERT INTO invoice_lines(invoice_id, subscription_id, usage_record_id, description, quantity, unit_price, line_amount)
        VALUES (inv_id, rec.subscription_id, rec.id, concat(rec.usage_type, ' @ ', rec.usage_ts), COALESCE(rec.quantity, rec.duration_seconds), up, ch);

        -- update usage record with computed amounts and mark billed
        UPDATE usage_records SET unit_price = up, charged_amount = ch, billed = true WHERE id = rec.id;

        subtotal := subtotal + ch;
    END LOOP;

    -- add monthly rentals for active subscriptions in period (one line per subscription)
    FOR rec IN
        SELECT s.* FROM subscriptions s WHERE s.customer_id = cust_id AND s.active = true AND (s.end_date IS NULL OR s.end_date >= period_start) AND s.start_date <= period_end
    LOOP
        -- fetch plan rental
        SELECT monthly_rental INTO ch FROM postpaid_plans WHERE id = rec.plan_id LIMIT 1;
        IF ch IS NULL THEN
            ch := 0;
        END IF;
        IF ch > 0 THEN
            INSERT INTO invoice_lines(invoice_id, subscription_id, description, quantity, unit_price, line_amount)
            VALUES (inv_id, rec.id, 'Monthly rental for subscription ' || rec.id, 1, ch, ch);
            subtotal := subtotal + ch;
        END IF;
    END LOOP;

    -- compute tax and totals
    IF tax_rate IS NULL THEN
        tax_rate := 0;
    END IF;
    UPDATE invoices SET total_before_tax = round(subtotal::numeric,2), tax_amount = round(subtotal * tax_rate,2), total_amount = round(subtotal * (1 + tax_rate),2) WHERE id = inv_id;

    RETURN inv_id;
END;
$$;

-- simulate usage: create random usage records for a subscription
CREATE OR REPLACE FUNCTION simulate_usage(subscription_id_input BIGINT, start_ts TIMESTAMPTZ, entries INT)
RETURNS VOID LANGUAGE plpgsql AS $$
DECLARE
    i INT := 0;
    utype TEXT;
    dur INT;
    qty NUMERIC;
BEGIN
    IF entries <= 0 THEN
        RETURN;
    END IF;
    FOR i IN 1..entries LOOP
        PERFORM pg_sleep(0); -- no-op, helps planner
        -- pick usage type randomly
        utype := (ARRAY['voice','sms','data'])[ceil(random()*3)::int];
        IF utype = 'voice' THEN
            dur := (floor(random()*600)+10)::int; -- 10..609 seconds
            qty := NULL;
        ELSIF utype = 'sms' THEN
            dur := 0;
            qty := 1;
        ELSE
            dur := 0;
            qty := round( (random()*50 + 0.5)::numeric, 3); -- 0.5..50.5 MB
        END IF;

        INSERT INTO usage_records(subscription_id, usage_type, usage_ts, duration_seconds, quantity)
        VALUES (subscription_id_input, utype, start_ts + ((i-1) * interval '10 minutes') + (random() * interval '5 minutes'), dur, qty);
    END LOOP;
END;
$$;

COMMIT;

-- Helpful view: outstanding amount per customer
CREATE OR REPLACE VIEW customer_outstanding AS
SELECT c.id as customer_id, c.name, COALESCE(SUM(i.total_amount),0) as total_outstanding
FROM customers c
LEFT JOIN invoices i ON i.customer_id = c.id AND i.paid = false
GROUP BY c.id, c.name;

-- done

/* End of create_schema.sql */
