CREATE OR REPLACE FUNCTION core.get_customer_count()
RETURNS INTEGER AS $$
DECLARE
  count INTEGER;
BEGIN
  SELECT COUNT(*) INTO count FROM core.customers;
  RETURN count;
END;
$$ LANGUAGE plpgsql;
