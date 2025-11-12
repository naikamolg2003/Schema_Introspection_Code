set PGPASSWORD=postgres
$env:PGPASSWORD = "postgres"
psql -U postgres -d telecom -f delta_patch.sql