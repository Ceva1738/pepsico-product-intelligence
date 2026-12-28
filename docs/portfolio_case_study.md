# PepsiCo Product Intelligence | Case Study

**Role:** Independent data analytics and engineering portfolio project

**Challenge:** Turn a raw historical product catalog into a reproducible dataset for category, region, ownership and lifecycle analysis, while demonstrating the engineering workflow behind the dashboard.

**Solution:** Built a Python/Pandas ETL process to ingest 223 historical records, normalize text and schema, remove 32 exact duplicates, and load 191 validated records into a layered PostgreSQL database. Created six reusable analytics views and an interactive four-page Power BI report. Strengthened the refresh with transactional writes, automated initialization and credential-safe logging; built a 37-test suite and a GitHub Actions workflow using isolated PostgreSQL.

**Impact:** Removed 14.35% duplicate source records and delivered a consistent, repeatable analysis. The catalog shows that Snacks form 46.60% of records; Sports Drink has 63.64% discontinued records (7 of 11); North America represents 68.06% of catalog rows. These are historical catalog findings, not sales or market-share claims.

**Technical stack:** Python, Pandas, SQLAlchemy, PostgreSQL, SQL, Power BI, DAX, pytest, GitHub Actions, Git.

**Evidence:** View the [dashboard](../dashboards/PepsiCo_Product_Portfolio.pdf), [technical runbook](runbook.md) and [repository](../README.md).

**Limitations:** Status is as recorded through the historical snapshot, with no revenue, sales, inventory, discontinuation dates or verified market coverage. Distinct product names are case-insensitive; multi-region records and case variants are retained at source record grain.

## Project highlights

- Developed a Python/Pandas ETL pipeline processing 223 historical catalog records, removing 32 duplicates and loading 191 validated records into a three-layer PostgreSQL architecture.
- Designed six reusable SQL analytics views and an interactive, four-page Power BI report with DAX measures and slicers for category, region, ownership and lifecycle analysis.
- Implemented a transactional full refresh with schema initialization, count reconciliation, rotating logs and 37 automated tests covering data quality, PostgreSQL integration, rollback and read-only access.
- Configured a GitHub Actions workflow to provision an isolated PostgreSQL service and run end-to-end pipeline and regression checks on repository changes.

All 37 tests passed in four verified pre-publication GitHub Actions runs; the public repository's Actions tab reports its current test status. This project used publicly available historical data and is not official PepsiCo work.
