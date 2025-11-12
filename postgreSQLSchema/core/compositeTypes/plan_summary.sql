CREATE TYPE core.plan_summary AS (
    plan_name TEXT,
    monthly_fee NUMERIC,
    data_limit_gb INTEGER,
    voice_minutes INTEGER
);
