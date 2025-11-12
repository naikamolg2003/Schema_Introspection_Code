CREATE VIEW billing.active_invoices AS
SELECT i.*, c.full_name
FROM billing.invoices i
JOIN core.customers c ON i.customer_id = c.customer_id
WHERE i.paid = FALSE;
