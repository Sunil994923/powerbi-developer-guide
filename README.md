# Power BI Developer: From Database to Dashboard

A hands-on learning portfolio for the **Power BI developer** role. Data that has already been through ETL is pulled from a SQL database, modelled, turned into requirement-driven reports, and then secured and published.

```text
 Raw data ─► ETL (Python / ADF) ─► SQL Server warehouse (stg → dw → rpt views)
                                              │
                                              ▼
                         Power BI Desktop: Power Query → star schema → DAX → report
                                              │
                                              ▼
                 Power BI Service: gateway, scheduled refresh, RLS, App ─► business users
```

Everything runs **locally on Windows** with free tools and synthetic data. The Power BI Service parts are optional and need a trial account.

---

## Start here

| # | Read | PDF | Markdown |
|---|---|---|---|
| 1 | **How data becomes a dashboard** (beginner, diagrams) | [PDF](pdf/guides/01-architecture-flow-and-role.pdf) | [MD](docs/guides/01-architecture-flow-and-role.md) |
| 2 | **Hands-on POC playbook** (setup, roadmap, templates, master prompt) | [PDF](pdf/guides/03-hands-on-poc-playbook.pdf) | [MD](docs/guides/03-hands-on-poc-playbook.md) |
| 3 | **Interview Q&A**: 94 questions tagged Theory, Scenario, Negative and Security | [PDF](pdf/guides/02-interview-questions-and-answers.pdf) | [MD](docs/guides/02-interview-questions-and-answers.md) |
| 4 | Architecture advanced reference (licensing, RACI, glossary) | [PDF](pdf/guides/04-architecture-advanced-reference.pdf) | [MD](docs/guides/04-architecture-advanced-reference.md) |
| – | All guides in one file | [PDF](pdf/guides/00-complete-guide.pdf) | – |

## Hands-on POCs (detailed technical guides)

| POC | Topic | Level | PDF | Markdown |
|---|---|---|---|---|
| 00 | Lab setup: SQL Server warehouse, data generator, ETL | Foundation | [PDF](pdf/pocs/POC-00-lab-setup.pdf) | [MD](docs/pocs/POC-00-lab-setup.md) |
| 01 | Connect to SQL Server: Import vs DirectQuery vs native SQL | Beginner | [PDF](pdf/pocs/POC-01-connect-to-sql-server.pdf) | [MD](docs/pocs/POC-01-connect-to-sql-server.md) |
| 02 | Power Query shaping and query folding | Beginner | [PDF](pdf/pocs/POC-02-power-query-and-folding.pdf) | [MD](docs/pocs/POC-02-power-query-and-folding.md) |
| 03 | Star-schema data model | Beginner → Intermediate | [PDF](pdf/pocs/POC-03-star-schema-model.pdf) | [MD](docs/pocs/POC-03-star-schema-model.md) |
| 04 | Core DAX measures library | Intermediate | [PDF](pdf/pocs/POC-04-dax-measures-library.pdf) | [MD](docs/pocs/POC-04-dax-measures-library.md) |
| 05 | Requirement → wireframe → executive dashboard | Intermediate | [PDF](pdf/pocs/POC-05-requirement-to-dashboard.pdf) | [MD](docs/pocs/POC-05-requirement-to-dashboard.md) |
| 06 | Incremental refresh | Intermediate | [PDF](pdf/pocs/POC-06-incremental-refresh.pdf) | [MD](docs/pocs/POC-06-incremental-refresh.md) |
| 07 | Row-level and object-level security | Intermediate | [PDF](pdf/pocs/POC-07-row-and-object-level-security.pdf) | [MD](docs/pocs/POC-07-row-and-object-level-security.md) |
| 08 | Publish, gateway, scheduled refresh, App | Intermediate | [PDF](pdf/pocs/POC-08-publish-gateway-refresh-app.pdf) | [MD](docs/pocs/POC-08-publish-gateway-refresh-app.md) |
| 09 | Performance tuning (Performance Analyzer, DAX Studio, VertiPaq, BPA) | Intermediate → Advanced | [PDF](pdf/pocs/POC-09-performance-tuning.pdf) | [MD](docs/pocs/POC-09-performance-tuning.md) |
| 10 | Composite model and aggregations | Advanced | [PDF](pdf/pocs/POC-10-composite-model-aggregations.pdf) | [MD](docs/pocs/POC-10-composite-model-aggregations.md) |
| 11 | Calculation groups, field parameters, dynamic formatting | Advanced | [PDF](pdf/pocs/POC-11-calculation-groups-field-parameters.pdf) | [MD](docs/pocs/POC-11-calculation-groups-field-parameters.md) |
| 12 | Capstone: end-to-end project (optional ADF → refresh) | Capstone | [PDF](pdf/pocs/POC-12-capstone-end-to-end.pdf) | [MD](docs/pocs/POC-12-capstone-end-to-end.md) |

## Quick start (POC 00)

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r etl/requirements.txt
python etl/generate_data.py
sqlcmd -S localhost -E -C -i sql\01_ddl\01_create_database_and_tables.sql
sqlcmd -S localhost -E -C -i sql\02_procs\01_usp_BuildDimDate.sql
sqlcmd -S localhost -E -C -i sql\02_procs\02_usp_LoadWarehouse.sql
sqlcmd -S localhost -E -C -i sql\03_views\01_rpt_views.sql
sqlcmd -S localhost -E -C -d RetailDW -Q "EXEC dw.usp_BuildDimDate '2023-01-01', '2027-12-31'"
copy etl\config.example.ini etl\config.ini
python etl/load_to_sql.py
```

## Repository structure

```text
├── README.md
├── docs/
│   ├── guides/              Markdown copies of the guide PDFs (+ assets/ diagrams as SVG)
│   ├── pocs/                POC-00 … POC-12 detailed guides (the Markdown is the source)
│   ├── requirements/        your requirement docs (POC 05, 12)
│   └── …                    data-dictionary.md, kpi-catalogue.md, security-matrix.md, runbook.md as you build them
├── pdf/
│   ├── guides/              01–04 guide PDFs + 00-complete-guide.pdf
│   └── pocs/                POC-00 … POC-12 PDFs
├── etl/                     generate_data.py, load_to_sql.py, config.example.ini, requirements.txt
├── sql/
│   ├── 01_ddl/              database, schemas stg/dw/rpt, tables
│   ├── 02_procs/            usp_BuildDimDate, usp_LoadWarehouse
│   ├── 03_views/            rpt.vw_* views (Power BI connects here), read-only login
│   └── 04_tests/            data-quality and reconciliation queries
├── data/raw/                generated CSVs (git-ignored)
├── powerbi/                 your .pbip projects, one folder per POC
├── screenshots/             evidence per POC
├── prompts/master_prompt.txt  copy-friendly prompt for an AI mentor
└── build/                   scripts that regenerate every PDF and Markdown copy
```

## Rebuilding the documents

```powershell
pip install -r build/requirements.txt     # needs Microsoft Edge or Google Chrome installed
python build/build.py                     # all   (or: python build/build.py pocs | guides)
```

- **POC guides:** edit `docs/pocs/*.md`, which is the source. Code between `<!-- include -->` markers is re-synced from `etl/` and `sql/` on every build.
- **Guides 01–04:** generated from `build/doc*.py`. Edit those, not the generated `.md`.

## Tech stack

SQL Server 2022 · T-SQL · Python (pandas, pyodbc) · Power BI Desktop and Service · Power Query (M) · DAX · DAX Studio · Tabular Editor · On-premises data gateway · *(optional)* Azure Data Factory

> All data is synthetic. No real company, customer or personal data is used.
