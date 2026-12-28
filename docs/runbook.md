# Technical runbook

## Local setup and safe refresh

Clone the repository, create a project-owned PostgreSQL database and follow the [README quick start](../README.md). Configure local credentials using `.env.example` as a starting point; do not commit the real `.env` or overwrite an existing working configuration.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.test_connection
python -m src.run_pipeline
RUN_DB_TESTS=1 python -m pytest -m "not mutation" -v
```

Expect 38 passing tests against the working project database. The three mutation tests are deliberately excluded. To run all 41, use a separate disposable `data_analytics_test` database and explicitly set `DB_NAME`, `RUN_DB_TESTS=1` and `RUN_MUTATION_TESTS=1`.

Shell environment values take precedence over `.env`.

## Checks, operations and recovery

- Run `python -m src.run_pipeline --csv-only` for dry-style filesystem validation without connecting to PostgreSQL; it rewrites the clean CSV.
- Inspect `logs/pipeline.log`. It records stages, record counts, duration, status and error type, not passwords or raw exception content. Logs rotate at approximately 1 MB, keeping three previous files.
- On database-stage failure, check the host/port, PostgreSQL server state, login credentials and ownership of the project schemas. The refresh uses a transaction; a pre-commit failure leaves previous loaded data and views intact. The processed CSV is written atomically after a successful DB transaction; disk failure can leave an older CSV with newer DB data. Rerun after fixing disk space/permissions.
- If a preexisting table has incompatible data types or columns, stop and inspect it; no table is automatically dropped or migrated. Compatibility was tested against the original-style tables.
- If a new source is supplied later, decide whether to revise the historical year rule and snapshot assertions together; do not weaken validation silently.

## Optional: dedicated read-only Power BI role

Only run after loading the database. This is a manual security change on your own project database.

1. Open Query Tool under data_analytics using the owner/admin account. Execute `sql/03_grant_powerbi_reader.sql`. It creates a login with no password (unless the role already exists). If the role already exists, first verify that it is not privileged and has no unexpected memberships.
2. In pgAdmin, open Login/Group Roles → powerbi_reader → Properties → Definition and set a strong unique password. Alternatively use interactive psql `\password powerbi_reader`. Do not type secrets into saved SQL or source code.
3. Verify it has CONNECT, analytics schema USAGE and SELECT on exactly six named views. No raw/staging privileges are granted. Confirm there are no inherited/public permissions exposing other schemas on your local instance.
4. For the VM connection, restrict the pg_hba rule to your database, powerbi_reader, and the single source address observed in PostgreSQL logs; use SCRAM authentication and TLS if configured. Do not add a blanket subnet rule or expose the port publicly. Back up authentication settings and validate the file before reloading. The source address can differ from the VM interface IP due to NAT.
5. In Power BI, clear/re-enter database credentials in Data source settings using the new role. Check Refresh and all filters. Keep the prior configuration until the new read-only connection succeeds.
6. After verification, remove unnecessary admin remote-access rules. Rotate any previously exposed database password, update your private .env and credential store, and retest Python. Do not disrupt the working local connection.

## Continuous integration and safe publication

`.github/workflows/ci.yml` starts an isolated PostgreSQL 16 container on the GitHub runner. The shared test credentials are intentionally ephemeral and are not credentials for any real database. No production secrets are required. GitHub Actions runs on push, pull request, or manual dispatch.

Review the staged diff and Git history for secrets, confidential data, private connection metadata and personal information before pushing. Keep `.env`, local caches and logs ignored. Rotate any exposed credentials. Verify the current CI result in the Actions tab. The included report is a static PDF export; editable local connection settings and Power BI caches are excluded.

The Kaggle dataset's documented CC0 designation applies to its data, not to the repository's source code. No code license has been assigned.
