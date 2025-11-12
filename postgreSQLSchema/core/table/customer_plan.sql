CREATE TABLE core.customer_plan (
    customer_id INTEGER REFERENCES core.customers(customer_id),
    plan_id INTEGER REFERENCES core.plans(plan_id),
    start_date DATE NOT NULL,
    end_date DATE,
    is_active BOOLEAN DEFAULT TRUE,
    PRIMARY KEY (customer_id, plan_id, start_date)
);
