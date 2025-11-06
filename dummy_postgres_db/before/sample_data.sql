-- Sample data and simulation for Telecom Billing Simulation
-- Run after create_schema.sql

BEGIN;

-- sample plans
INSERT INTO postpaid_plans (name, monthly_rental, call_per_minute, sms_per_unit, data_per_mb)
VALUES
  ('Basic', 10.00, 0.10, 0.05, 0.02),
  ('Premium', 25.00, 0.05, 0.02, 0.01)
ON CONFLICT DO NOTHING;

-- sample customers
INSERT INTO customers (name, email, billing_address) VALUES
  ('Alice Telecom', 'alice@example.com', '1 Main St'),
  ('Bob Operator', 'bob@example.com', '2 Market St')
ON CONFLICT DO NOTHING;

-- phone numbers & subscriptions
INSERT INTO phone_numbers (number, customer_id) VALUES ('+15550001001', 1), ('+15550001002', 2) ON CONFLICT DO NOTHING;

INSERT INTO subscriptions (customer_id, phone_number_id, plan_id, start_date, active)
SELECT c.id, pn.id, p.id, current_date - INTERVAL '60 days', true
FROM customers c
JOIN phone_numbers pn ON pn.customer_id = c.id
JOIN postpaid_plans p ON p.name = 'Basic'
WHERE c.id = 1
ON CONFLICT DO NOTHING;

-- For Bob use Premium
INSERT INTO subscriptions (customer_id, phone_number_id, plan_id, start_date, active)
SELECT c.id, pn.id, p.id, current_date - INTERVAL '45 days', true
FROM customers c
JOIN phone_numbers pn ON pn.customer_id = c.id
JOIN postpaid_plans p ON p.name = 'Premium'
WHERE c.id = 2;

-- A quick sanity check to ensure subscriptions exist
-- SELECT * FROM subscriptions;

-- Simulate usage for each subscription
DO $$
DECLARE
  s RECORD;
BEGIN
  FOR s IN SELECT id FROM subscriptions LOOP
    PERFORM simulate_usage(s.id, now() - interval '20 days', 60);
  END LOOP;
END$$;

-- Generate invoices for October 2025 as an example period
-- (Adjust dates to match your simulation timeframe)
-- Example: invoice for Alice and Bob for last 30 days
SELECT generate_invoice_for_customer(1, current_date - INTERVAL '30 days', current_date) AS invoice_id_alice;
SELECT generate_invoice_for_customer(2, current_date - INTERVAL '30 days', current_date) AS invoice_id_bob;

COMMIT;

-- Example queries you can run to inspect results:
-- SELECT * FROM invoices ORDER BY generated_at DESC LIMIT 10;
-- SELECT il.*, i.customer_id FROM invoice_lines il JOIN invoices i ON il.invoice_id = i.id ORDER BY il.id LIMIT 20;
-- SELECT * FROM usage_records WHERE billed = true LIMIT 20;

/* End of sample_data.sql */
