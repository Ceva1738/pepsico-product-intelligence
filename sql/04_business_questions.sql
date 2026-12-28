-- Read-only exploratory queries. Results describe catalog records, not sales.
-- Which categories contain most catalog rows and what share do they represent?
SELECT category, total_records,
       ROUND(100.0 * total_records / NULLIF(SUM(total_records) OVER (), 0), 2) AS catalog_share_pct,
       discontinued_records, discontinued_percentage
FROM analytics.category_summary
ORDER BY total_records DESC, category;

-- Which categories have elevated recorded discontinuation proportions?
-- Denominators remain visible: small groups should not be overinterpreted.
SELECT category, discontinued_records, total_records, discontinued_percentage
FROM analytics.category_summary
ORDER BY discontinued_percentage DESC NULLS LAST, total_records DESC;

-- How are records distributed across the reported region labels?
SELECT region_served, total_records, active_records, discontinued_records,
       ROUND(100.0 * discontinued_records / NULLIF(total_records, 0), 2) AS discontinued_rate_pct
FROM analytics.region_summary
ORDER BY total_records DESC, region_served;

-- Which launch cohorts are represented? Missing years are not inferred.
SELECT launch_decade, COUNT(*) AS launch_records,
       COUNT(*) FILTER (WHERE status = 'Discontinued') AS discontinued_records
FROM analytics.product_details
GROUP BY launch_decade
ORDER BY launch_decade;
