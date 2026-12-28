# PepsiCo Product Intelligence
### End-to-end analytics engineering portfolio project

[![ETL and PostgreSQL tests](https://github.com/Ceva1738/pepsico-product-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/Ceva1738/pepsico-product-intelligence/actions/workflows/ci.yml)

An independent analytics project turning a historical product catalog into validated, reusable PostgreSQL analytics views and an interactive four-page Power BI report. It demonstrates data ingestion, transformation, transactional loading, SQL analysis, DAX, testing, CI configuration, and business reporting.

[Cameron's portfolio](https://ceva1738.github.io/) · [View the normalized catalog dashboard](https://ceva1738.github.io/dashboard/) · [Original Power BI export (pre-normalization PDF)](dashboards/PepsiCo_Product_Portfolio.pdf) · [Case study](docs/portfolio_case_study.md) · [Technical runbook](docs/runbook.md) · [Data dictionary](docs/data_dictionary.md)

![Normalized catalog dashboard](dashboards/catalog-dashboard.png)

## Results at a glance

| Metric | Result |
|---|---:|
| Raw source records | 223 |
| Exact duplicate records removed | 32 (14.35%) |
| Validated catalog records | 191 |
| Distinct product names (case-insensitive) | 187 |
| Active records | 154 (80.63%) |
| Discontinued records | 37 (19.37%) |
| Normalized categories / reported region labels | 23 / 15 |
| Launch year coverage | 1863–2021 |

**Business findings:**

- Snack is the largest category in this catalog: 89 records (46.60% of the snapshot).
- Sports Drink has 7 discontinued out of 11 records (63.64%); all seven are reported in North America. One record changes the share by 9.09 percentage points. Investigate launch cohorts, product replacements or relaunches, and distribution by channel, using discontinuation dates, product IDs, time-series sales, margins and promotion data. The snapshot cannot establish reasons or commercial performance.
- North America accounts for 130 records (68.06%) and 36 of the 37 discontinued records. This is catalog coverage, not market share. Geographic labels mix global, continental, country and state scopes and overlap: North America includes Canada, Mexico and US states, while Worldwide can overlap all labels.
- Two catalog records differ only in the capitalization of “Ocean Spray Pact Cranberry.” They are retained as distinct source records, while product-name distinct counts are case-insensitive to align with Power BI.

Category aliases are standardized in the ETL: Juices and Fruit Juices → Fruit Juice (5 records); Bottled Water → Water (10 records). The original 26 source categories become 23 normalized categories; no additional records are collapsed in this snapshot.

The input describes historical product status, not present-day operations. There are no sales, revenue, profit, inventory, discontinuation dates or market-share measurements. Conclusions are descriptive and do not represent official PepsiCo results.

## Architecture

```mermaid
flowchart TD
    A["Public CSV · 223 records"] --> B["Python / Pandas: extract & profile"]
    B --> C["Normalize columns, trim text, map category aliases, validate status and years"]
    C --> D["Deduplicate exact records · 191 rows"]
    D --> E["PostgreSQL transaction: initialize & refresh"]
    B --> E
    E --> F["raw schema · 223 records"]
    E --> G["staging schema · 191 records"]
    G --> H["analytics schema · 6 SQL views"]
    H --> I["Power BI · imported Product Details and summary views"]
    I --> J["Executive · Category · Region · Lifecycle"]
    E --> K["Count and metric validation"]
    D --> L["Processed CSV (atomic local replacement)"]
    K --> L
    M["pytest · 41 tests / CI on PostgreSQL 16"] -.-> C
    M -.-> E
    E -.-> N["Rotating pipeline logs"]
```

The database transaction serializes cooperating refreshes with an advisory lock, creates missing schemas/tables/views, truncates and reloads both tables, and checks counts and portfolio metrics before commit. Failed refreshes roll back. Existing tables are not dropped, preserving the view dependencies needed by Power BI.

### Stack

Python 3.12 · Pandas · SQLAlchemy · psycopg2 · PostgreSQL · SQL · pytest · GitHub Actions · Power BI Desktop · Git

## Quick start

The database must already exist. The pipeline creates its schemas, tables and views automatically. Use an owned **project database** only: the full-refresh pipeline replaces the contents of its two named project tables.

1. Install Python 3.12 and PostgreSQL. Create a local database named `data_analytics` in pgAdmin (skip if it already exists).
2. Clone the public repository and prepare a local environment on macOS or Linux:

```bash
git clone https://github.com/Ceva1738/pepsico-product-intelligence.git
cd pepsico-product-intelligence
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

If you already have a virtual environment and working `.env`, reuse them; **do not overwrite that .env file**. Edit the local configuration with your database username and password.

3. Check and run the complete pipeline:

```bash
python -m src.test_connection
python -m src.run_pipeline
```

Expected output: 223 raw, 191 staging, analytics validated. Logs are saved to `logs/pipeline.log`.

If you only want the validated CSV and do not have PostgreSQL, run:

```bash
python -m src.run_pipeline --csv-only
```

4. Run tests:

```bash
python -m pytest -m "not integration" -v
RUN_DB_TESTS=1 python -m pytest -m "not mutation" -v
```

The first command runs 30 CSV, transform and orchestration tests. The second runs those plus 8 read-only database integration tests after the pipeline has successfully loaded PostgreSQL. Three additional mutation/permission tests require a disposable database ending in `_test` and both `RUN_DB_TESTS=1` and `RUN_MUTATION_TESTS=1`.

The GitHub Actions workflow starts an isolated PostgreSQL service, runs the pipeline and executes all 41 tests, including four new category checks. The [December 28, 2026 verified run](https://github.com/Ceva1738/pepsico-product-intelligence/actions/runs/52337910973) passed all 37 tests in the prior suite. The [category-normalization regression run](https://github.com/Ceva1738/pepsico-product-intelligence/actions/runs/52376064314) passed all 41 tests on December 28, 2026. The status badge above reports the latest run.

## Report

The report is designed as a historical snapshot with four interactive pages:

| Page | Purpose |
|---|---|
| Executive Overview | Scale, status shares, product mix, annual launches |
| Category Analysis | Record volume, discontinued counts and category-level metrics |
| Regional Analysis | Reported region and ownership distribution; not market share |
| Product Lifecycle Analysis | Launch cohorts, recorded status, product-level detail |

The included PDF and original executive preview are historical Power BI exports from before category normalization (26 source categories). The current [normalized dashboard](https://ceva1738.github.io/dashboard/) is generated directly from the processed CSV. To regenerate the browser dashboard, run `python -m src.build_dashboard`; add `--preview` with matplotlib installed to generate the share image. To update the editable Power BI report, refresh the existing model after the new ETL run and re-export it. The editable PBIP is kept separately so local connection metadata and caches are not accidentally published. For reproduction, connect Power BI Desktop to the six `analytics` views in Import mode; use `product_details` for shared slicers and DAX measures. See [Power BI model and setup](docs/power_bi.md).

## Repository structure

```text
.github/workflows/ci.yml       Fresh PostgreSQL CI service + tests
src/config.py                  Database settings and project paths
src/explore_data.py            Source profiling
src/transform_data.py          Validation and category normalization
src/build_dashboard.py          Reproducible cleaned-catalog dashboard
src/load_data.py               Transactional schema/view bootstrap and refresh
src/run_pipeline.py            One-command pipeline, rotating logs
src/test_connection.py         Manual connection smoke test
sql/                           Bootstrap, analytics views, reader role, analysis queries
tests/                         Snapshot tests, edge cases, DB and refresh tests
data/raw/                      Unmodified historical CSV
data/processed/                Deterministic clean CSV
dashboards/                    Normalized browser dashboard, preview, original Power BI PDF
docs/                          Runbook, data dictionary, case study, test evidence
.env.example                   Configuration placeholders (no secrets)
```

## Data provenance and license

Dataset: **PepsiCo products Details: 180+ products**, by Shivam Maurya (`mauryansshivam`) on [Kaggle](https://www.kaggle.com/mauryansshivam). The [original dataset](https://www.kaggle.com/datasets/mauryansshivam/pepsico-products-details-180-products) is listed under **CC0: Public Domain** on Kaggle (confirmed from the supplied data card and Kaggle dataset API metadata). See [source details](docs/data_dictionary.md). This portfolio project is independent and not affiliated with or endorsed by PepsiCo. No internal employee or company data is used.
