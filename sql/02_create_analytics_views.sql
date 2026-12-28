
-- PepsiCo Product Portfolio Analytics
-- Business-ready analytical views
-- Distinct product names are case-insensitive (aligned with Power BI).
-- Record counts preserve original case-variant entries.

-- 1. Overall portfolio summary
CREATE OR REPLACE VIEW analytics.portfolio_summary AS
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT LOWER(product_name)) AS unique_products,
    COUNT(*) FILTER (
        WHERE status = 'Active'
    ) AS active_records,
    COUNT(*) FILTER (
        WHERE status = 'Discontinued'
    ) AS discontinued_records,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE status = 'Discontinued'
        ) / NULLIF(COUNT(*), 0), 2
    ) AS discontinued_percentage,
    COUNT(DISTINCT category) AS total_categories,
    COUNT(DISTINCT region_served) AS total_regions
FROM staging.pepsico_products;


-- 2. Product category performance
CREATE OR REPLACE VIEW analytics.category_summary AS
SELECT
    category,
    COUNT(*) AS total_records,
    COUNT(*) FILTER (
        WHERE status = 'Active'
    ) AS active_records,
    COUNT(*) FILTER (
        WHERE status = 'Discontinued'
    ) AS discontinued_records,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE status = 'Discontinued'
        ) / NULLIF(COUNT(*), 0), 2
    ) AS discontinued_percentage
FROM staging.pepsico_products
GROUP BY category;


-- 3. Regional product distribution
CREATE OR REPLACE VIEW analytics.region_summary AS
SELECT
    region_served,
    COUNT(*) AS total_records,
    COUNT(DISTINCT category) AS category_count,
    COUNT(*) FILTER (
        WHERE status = 'Active'
    ) AS active_records,
    COUNT(*) FILTER (
        WHERE status = 'Discontinued'
    ) AS discontinued_records
FROM staging.pepsico_products
GROUP BY region_served;


-- 4. Historical product launch trends
CREATE OR REPLACE VIEW analytics.launch_trends AS
SELECT
    year_launched,
    COUNT(*) AS launch_records,
    COUNT(DISTINCT LOWER(product_name)) AS unique_products
FROM staging.pepsico_products
GROUP BY year_launched;


-- 5. Ownership distribution
CREATE OR REPLACE VIEW analytics.ownership_summary AS
SELECT
    ownership,
    COUNT(*) AS total_records,
    COUNT(DISTINCT LOWER(product_name)) AS unique_products,
    COUNT(DISTINCT category) AS category_count
FROM staging.pepsico_products
GROUP BY ownership;


-- 6. Detailed product reporting
CREATE OR REPLACE VIEW analytics.product_details AS
SELECT
    product_name,
    year_launched,
    status,
    region_served,
    category,
    ownership,
    (year_launched / 10) * 10 AS launch_decade,
    CASE
        WHEN status = 'Active' THEN 1
        ELSE 0
    END AS is_active
FROM staging.pepsico_products;
