-- OPTIONAL, run manually as the database owner AFTER a successful pipeline run.
-- Creates a fresh dedicated login with no password; set it interactively (psql
-- \password powerbi_reader or pgAdmin role properties). Never store its secret here.
-- A preexisting role with this name is not altered: inspect memberships/attributes.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'powerbi_reader') THEN
        CREATE ROLE powerbi_reader LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
    END IF;
    EXECUTE format('GRANT CONNECT ON DATABASE %I TO powerbi_reader', current_database());
END
$$;

GRANT USAGE ON SCHEMA analytics TO powerbi_reader;
GRANT SELECT ON analytics.portfolio_summary, analytics.category_summary,
    analytics.region_summary, analytics.launch_trends, analytics.ownership_summary,
    analytics.product_details TO powerbi_reader;
-- No raw/staging schema access or write permissions are granted.
