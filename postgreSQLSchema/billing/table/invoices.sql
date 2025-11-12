CREATE TABLE billing.invoices (
    invoice_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES core.customers(customer_id),
    amount NUMERIC(10,2) NOT NULL,
    generated_on DATE DEFAULT CURRENT_DATE,
    due_date DATE,
    paid BOOLEAN DEFAULT FALSE,
    payment_date DATE
);
