-- Bootstrap a pre-created database; safe to rerun.
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;

-- Preserve existing tables and Power BI's dependent views.
CREATE TABLE IF NOT EXISTS raw.pepsico_products (
    product_name TEXT NOT NULL,
    year_launched BIGINT NOT NULL,
    status TEXT NOT NULL,
    region_served TEXT NOT NULL,
    category TEXT NOT NULL,
    ownership TEXT NOT NULL
);

-- Constraints are applied on newly created databases. Existing tables are not
-- altered destructively; the Python validator enforces the same incoming rules.
CREATE TABLE IF NOT EXISTS staging.pepsico_products (
    product_name TEXT NOT NULL CHECK (btrim(product_name) <> ''),
    year_launched BIGINT NOT NULL CHECK (year_launched BETWEEN 1800 AND 2021),
    status TEXT NOT NULL CHECK (status IN ('Active', 'Discontinued')),
    region_served TEXT NOT NULL CHECK (btrim(region_served) <> ''),
    category TEXT NOT NULL CHECK (btrim(category) <> ''),
    ownership TEXT NOT NULL CHECK (btrim(ownership) <> ''),
    UNIQUE (product_name, year_launched, status, region_served, category, ownership)
);
