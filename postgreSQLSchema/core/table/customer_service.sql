CREATE TABLE core.customer_service (
    customer_id INTEGER REFERENCES core.customers(customer_id),
    service_id INTEGER REFERENCES core.services(service_id),
    subscribed_on DATE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    PRIMARY KEY (customer_id, service_id)
);
