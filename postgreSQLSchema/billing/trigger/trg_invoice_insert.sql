CREATE TRIGGER trg_invoice_insert
AFTER INSERT ON billing.invoices
FOR EACH ROW EXECUTE FUNCTION billing.log_invoice_insert();