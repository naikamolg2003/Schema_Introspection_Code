CREATE TABLE billing.invoice_log (
    log_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    amount NUMERIC(10,2) NOT NULL,
    log_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
