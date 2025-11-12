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
