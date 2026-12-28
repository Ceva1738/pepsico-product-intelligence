# Data dictionary and provenance

**Source:** PepsiCo products Details: 180+ products — Shivam Maurya (mauryansshivam), Kaggle. [Author profile](https://www.kaggle.com/mauryansshivam). The [original data card](https://www.kaggle.com/datasets/mauryansshivam/pepsico-products-details-180-products) is listed as CC0: Public Domain (confirmed from the supplied screenshot and Kaggle dataset API metadata). Do not republish its cover photograph.

File: `data/raw/pepsico_products.csv` (UTF-8 with BOM; 223 rows, 6 columns). SHA-256: `81ec0e55ef716aed16de062f123c37ca71b1475fc069f5587542115505aee150`. Launch-year range: 1863–2021. The cleaned file is regenerated from this source; the raw bytes are never rewritten.

| Column | PostgreSQL type | Definition and rule |
|---|---|---|
| product_name | TEXT | Product's recorded name; nonblank |
| year_launched | BIGINT | Integer launch year; 1800–2021 validation envelope appropriate to this frozen snapshot |
| status | TEXT | Active or Discontinued at source snapshot |
| region_served | TEXT | Reported region label as supplied; nonblank |
| category | TEXT | Raw: original category; staging/analytics: canonical category; nonblank |
| ownership | TEXT | Source ownership label, including subsidiaries or partnerships; nonblank |
| launch_decade | BIGINT | Derived in analytics.product_details via integer division by 10 and multiplication by 10 |
| is_active | INTEGER | Derived flag: 1 for Active, else 0 |

**Grain:** one distinct complete catalog record after whitespace trimming and explicit category alias mapping. Product name is not a primary key. Do not deduplicate by name alone or infer sales transactions from records.
Exact duplicates removed: 32. Distinct case-sensitive names: 188. Distinct case-insensitive names: 187. SQL distinct product-name metrics use LOWER(product_name), matching the historical report's count. Case-variant records are deliberately retained.

| SQL view | Grain / output |
|---|---|
| analytics.portfolio_summary | One row; portfolio totals and rates |
| analytics.category_summary | One row per normalized category |
| analytics.region_summary | One row per literal region label |
| analytics.launch_trends | One row per observed launch year |
| analytics.ownership_summary | One row per ownership label |
| analytics.product_details | One row per cleaned record, plus two derived columns |

Limitations: the source is a historical catalog, lacks sales, financials and discontinuation dates, and does not establish geographic or product completeness. Names are not a reliable global product ID. “Worldwide” and individual region labels can overlap geographically.

## Category mapping and geographic scope

| Source category | Canonical category |
|---|---|
| Juices | Fruit Juice |
| Fruit Juices | Fruit Juice |
| Fruit Juice | Fruit Juice |
| Bottled Water | Water |
| Water | Water |

All other category labels remain unchanged. Source labels are retained in the raw CSV and raw PostgreSQL table. This mapping reduces 26 source categories to 23 canonical categories, with no change to the 191 validated rows. Fruit Juice has 5 records (3 discontinued); Water has 10 (4 discontinued).

Reported regions are retained rather than artificially expanded or assigned to countries. The dashboard distinguishes four scopes: worldwide (global), North America and Europe (continental), country labels, and US state labels. Worldwide can overlap every scope; North America includes Canada, Mexico, and US states; Europe includes France, Belgium, Spain and the United Kingdom. These are not mutually exclusive markets. Counts partition records by literal label, not geography, and should not be interpreted as market share or summed to estimate geographic product coverage.
