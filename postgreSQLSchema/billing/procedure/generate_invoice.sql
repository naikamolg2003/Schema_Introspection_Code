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
