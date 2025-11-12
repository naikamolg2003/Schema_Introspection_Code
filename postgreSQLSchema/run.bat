set PGPASSWORD=postgres
$env:PGPASSWORD = "postgres"
psql -U postgres -f pre_deploy.sql
psql -U postgres -d telecom -f deploy_all.sql