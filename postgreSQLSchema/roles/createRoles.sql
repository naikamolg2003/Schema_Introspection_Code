DROP ROLE IF EXISTS telecom_admin;
DROP ROLE IF EXISTS billing_user;
CREATE ROLE telecom_admin LOGIN PASSWORD 'securepass' CREATEDB;
CREATE ROLE billing_user LOGIN PASSWORD 'readonlypass';
GRANT USAGE ON SCHEMA billing TO billing_user;
