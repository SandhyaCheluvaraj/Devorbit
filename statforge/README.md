# StatForge

Local scientific analytics service for DevOrbit. Python 3.12, FastAPI, Pydantic, SQLAlchemy Core, SQLite, pandas, NumPy, SciPy, statsmodels, openpyxl and ReportLab power a React/TypeScript/Vite interface using the existing Tailwind theme, shadcn Button and Plotly. The service runs independently. No agent or orchestration framework is required.

## Start in PowerShell

From the repository root, create the environment once. Skip creation if the local virtual environment already exists.

```powershell
cd statforge
py -3.12 -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

In the ignored statforge/.env set JWT_SECRET to an independent random secret (generate with `.venv/Scripts/python -c "import secrets; print(secrets.token_urlsafe(48))"`) and ADMIN_PASSWORD to a unique password of at least 12 characters. Sign in as admin. Initialization uses the password only on the first startup. Changing the environment later does not reset accounts. JWTs expire after one hour. Sign-out clears browser session storage. Use HTTPS and a trusted origin outside local development.

RESEARCH_DB resolves relative to statforge, default ../datasets/sql/research_demo.sqlite. The synthetic source must already exist locally. UPLOAD_MB defaults to 8 and JOB_TIMEOUT to 120 seconds. Existing environment variables take priority.

```powershell
.venv/Scripts/python -m uvicorn app.main:app --host 127.0.0.1 --port 8017
```

Use one server process. In a second terminal from repository root:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

Open http://localhost:5173/statforge. Vite strips /stat-api and forwards to 127.0.0.1:8017. The existing /api proxy remains on 8000. Configure the same /stat-api reverse proxy when serving dist. The sidebar lists /statforge and child routes datasets, quality, explorer, statistics, experiments, reports, history, jobs and admin.

## Service map

* app/main.py handles request validation, bearer authentication, dependencies, authorization and API routing. See http://127.0.0.1:8017/docs or /openapi.json.
* app/data.py resolves settings and reads the SQLite source via mode=ro plus query_only. Table names come from sqlite_master, never free-form SQL. It parses CSV and the first XLSX sheet, filters and aggregates frames.
* app/store.py owns metadata transactions, account hashes, permission overrides, source fingerprints, audit events and immutable upload versions. Ignored data/state.sqlite stores metadata and execution JSON. Ignored data/ also holds uploaded bytes and reports under generated IDs. Keep this directory private and back it up together. Structured audit events go to SQLite and the service console. No external log files are required.
* app/analytics.py exposes calculate(frame, Analysis(...)). app/jobs.py processes the durable queue sequentially using short-lived Python processes. Progress 0, 10, 50 and 100 indicates queued, started, loaded and finished. Queued work survives restart. Interrupted running jobs fail explicitly. The worker retries transient I/O once. Only queued runs support cancellation.
* app/reporting.py writes a summary, source, parameters and result rows in CSV, Excel or PDF. PDF charts use the first numeric field for up to 30 rows. Use Plotly's camera for interactive chart snapshots.
* ../frontend/src/pages/StatForge.tsx, ForgeChart.tsx and statforge.css implement the pages. tests/test_statforge.py uses isolated storage.

## Permissions

| Operation | Administrator | Scientist | Analyst | Viewer |
|---|---|---|---|---|
| Browse, query, aggregate | All | Authorized | Authorized | Authorized |
| Run, rerun, inspect history, export | All runs | Own | Own | No |
| Upload | Yes | Yes | No | No |
| Append version | All | Latest owner | No | No |
| Accounts, dataset grants, audit | Yes | No | No | No |

Non-admins initially see experiments, campaigns, analytical_results, training_observations, prediction_history, deviations, samples and their own uploads. An explicit grant or denial overrides defaults across versions. Admins can view all datasets. Report downloads are personal and recheck source access. Research users and role_permissions are synthetic datasets and never used for authentication. Argon2id hashes stay in the application database.

## API and future tool boundaries

Use JSON except multipart uploads. Send Authorization Bearer with the login token. See OpenAPI for field constraints.

| Verb | Path | Purpose |
|---|---|---|
| GET | /health, /ready | Process and database checks |
| POST | /login | name and password to token and role |
| GET | /datasets?search=, /datasets/{dataset}?version= | Catalog, metadata, inferred types, missing counts and versions |
| POST | /upload | file and dataset name, reuse name to append |
| POST | /query | Filter, search, project, group, sort and page |
| POST | /runs | Submit analysis and retain parameters |
| GET | /runs, /runs/{id} | Recent history and individual job status, result, warnings, lineage and errors |
| POST | /runs/{id}/rerun, /runs/{id}/cancel | Repeat pinned inputs or cancel queued work |
| POST | /reports/{id}/{format} | Generate csv, xlsx or pdf from execution ID |
| GET | /reports, /reports/{report_id} | History and saved file |
| GET | /admin | Accounts, grants and latest audit events |
| POST | /users, /permissions | Create account or set dataset access |

Future LangGraph wrappers can discover schemas with GET /datasets/{dataset}, preview with POST /query, submit one method per POST /runs, poll the returned location until terminal and export with POST /reports/{id}/{format}. Example request:

```json
{"dataset":"experiments","method":"pearson","columns":["actual_yield_pct","predicted_yield_pct"],"filters":[{"column":"start_date","kind":"date","op":"ge","value":"2025-01-01"}]}
```

For /query omit method. Use page starting at 1 and size 1–500. Filters intersect. Kinds auto, number, text and date support eq, ne, lt, le, gt, ge, contains, missing and present. Group is a list of keys. Choose numeric columns and mean, median, min, max, sum or count, or leave columns empty for group sizes. Explorer charts use the current page in displayed order. Analysis uses all filtered rows.

## Methods and interpretation

* describe returns sample variance and SD, mode ties when repeated, quartiles, IQR, 5th/95th percentiles, skewness and excess kurtosis. Undefined moments are null. distribution adds Sturges histogram bins. confidence gives two-sided Student t intervals for means (default 95%).
* pearson and spearman use complete pairs. heatmap gives Pearson coefficients. paired uses matched rows, independent uses Welch's test on two separate columns, anova uses independent groups in separate columns and checks variance with Levene. normality runs Shapiro-Wilk for 3–5000 observations. regression fits OLS with intercept, response first, one or more predictors, and reports coefficient intervals and R². Check design, independence, linearity and repeated measures manually. Tests use two-sided alternatives where applicable. No multiple comparison adjustment.
* quality reports missing cells, duplicates after first occurrence, inferred types, invalid numeric values in numeric or mixed fields, mixed units per test_name and IQR and population Z flags. Score = 100 × rows free of missing values, duplicate status, invalid numbers, inconsistent units and failed required conditions / filtered rows. Count each affected row once. Outliers alone do not lower the score. Default fences are 1.5 IQR and 3 SD. Flagged indices are zero-based, first 100 per column. Supply rules as required filter conditions, e.g. number ge 0 for a nonnegative measure.
* experiment, campaign, lot and trend use experiments and the recorded campaign_id, material_lot_id and completion_date. prediction compares actual and predicted yield in experiments or prediction_history. Gaps use actual minus predicted in percentage points. deviation summarizes deviations by category with experiment links. limits checks analytical_results against its per-row mock limits. No verified batch key exists. batch returns an explicit error. control estimates individuals-chart limits as mean ± 3 × mean moving range / 1.128. Supply a unique order field and ≥20 observations from a stable process. Filter analytical results to a single test before analyzing result_value.

## Validation and limits

Run `.venv/Scripts/python -m pytest -q` in statforge and `npx.cmd tsc -b` then `npm.cmd run build` in frontend. Tests never use the shared database as a fixture.

Single-host development deployment. No multiworker coordination, SSO, token revocation, distributed queue or tamper-proof audit archive. Keep behind a trusted proxy with request size and rate limits. Upload validation happens after multipart parsing. Frames fit in memory (50,000 rows, 100 columns per upload). Keep the research file static. Versions identify the full file by SHA-256 and table. External changes require restart and old source bytes must be restored externally for historic reruns. Uploaded versions are retained. History lists show the latest 250 entries. PDF uses built-in fonts. Excel cell size limits apply. No orchestration layer is included.

## Browser check and source inventory

The optional Windows browser smoke test requires installed Chrome and the frontend dependencies. With ports 8017 and 5187 free, run the following from statforge. The script starts and stops temporary loopback servers, uses a disposable database and credentials, checks the Plotly overview, visits all ten routes and submits a descriptive analysis.

```powershell
.venv/Scripts/python -m pip install playwright
.venv/Scripts/python tests/browser_smoke.py
```

See [SOURCES.md](SOURCES.md) for the verified tables, column types, foreign keys, row counts and CSV inventory. No database or source CSV is included in the implementation.
