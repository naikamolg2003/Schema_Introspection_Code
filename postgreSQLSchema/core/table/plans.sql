CREATE TABLE core.plans (
    plan_id SERIAL PRIMARY KEY,
    plan_name VARCHAR(50) NOT NULL,
    monthly_fee NUMERIC(10,2) NOT NULL,
    data_limit_gb INTEGER,
    voice_minutes INTEGER,
    sms_limit INTEGER,
    is_postpaid BOOLEAN DEFAULT TRUE
);
