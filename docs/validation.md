# Validation record

Executed during the upgrade on December 20, 2026 using Python 3.12.16, PostgreSQL 16.2, pandas 2.3.3, SQLAlchemy 2.0.59, psycopg2 2.9.13, python-dotenv 1.2.4 and pytest 9.2.0.

- Fresh PostgreSQL database initialized by one pipeline command.
- 223 raw and 191 staging rows; six analytical views created.
- **37 tests passed**, including 27 non-database tests, 7 read-only DB integration tests and 3 disposable-database mutation/permission tests.
- A second full refresh preserved exact counts and usable views.
- A simulated staging insertion failure rolled back both tables, leaving prior rows and views intact.
- The Power BI read-only role could query analytics.product_details without staging write/read privileges.
- A separate compatibility test initialized original-style pandas tables and dependent views, then refreshed with the new pipeline. Staging table OID was unchanged and the KPI matched 187 case-insensitive unique names.
- Source CSV and expected cleaned records were preserved; all database record values match CSV expectations.
- The exported four-page Power BI PDF rendered successfully, and the project owner reported that filters work in Desktop.

All 37 tests also passed in four successful GitHub Actions runs on December 20, 2026 (Central time), before public publication. See the public repository's Actions tab for ongoing results. Local PostgreSQL connections and Power BI credentials are configured independently. Tests of role privileges use an isolated database; the actual user role is not created by the pipeline automatically.

## Category normalization revision (December 28, 2026)

The [December 28 public CI run](https://github.com/Ceva1738/pepsico-product-intelligence/actions/runs/52337910973) was inspected and its pytest log confirmed **37 passed** on the preceding revision. The subsequent mapping revision adds four regression tests (41 total) for alias behavior, canonical duplicates, snapshot counts and database category summaries. The clean CSV was regenerated and verified to preserve 191 records, 154 active and 37 discontinued, 187 distinct names and 15 reported region labels while reducing categories from 26 to 23. The raw SHA-256 is unchanged. The corrected expanded suite passed all **41 tests** in the [verified GitHub Actions run](https://github.com/Ceva1738/pepsico-product-intelligence/actions/runs/52376064314), including the fresh PostgreSQL refresh and database category summary checks. See Actions for subsequent results.
