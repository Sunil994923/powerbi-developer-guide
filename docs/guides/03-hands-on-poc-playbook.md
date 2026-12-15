# Hands-on POC Playbook

*Power BI Developer Guide · Document 3 of 3*

A local end-to-end lab, 12 progressively harder POCs, an 8-week roadmap, documentation templates and the master prompt to build a GitHub portfolio.

`SQL Server` · `Python ETL` · `Power BI Desktop` · `Service + gateway` · `RLS` · `GitHub .pbip`

---

## 01. Local lab setup (Windows)

![Figure 1](assets/03-hands-on-poc-playbook-fig1.svg)

*The local lab that mirrors the enterprise flow*

| # | Install | Why / notes |
|---|---|---|
| 1 | **SQL Server 2022 Developer Edition** (free) or Express | Local warehouse. Alternative: Azure SQL free offer. |
| 2 | **SSMS** (SQL Server Management Studio) | Run DDL, views, reconciliation queries |
| 3 | **Power BI Desktop** (Microsoft Store version auto-updates) | Authoring; enable the *Power BI Project (.pbip)* save option if your version requires it |
| 4 | **Python 3** + `pip install pandas sqlalchemy pyodbc faker` | Data generator + ETL. Install ODBC Driver 18 for SQL Server. |
| 5 | **Git** + **VS Code** + GitHub account | Version control and documentation |
| 6 | **DAX Studio**, **Tabular Editor 2** (free) | Performance tuning, OLS, Best Practice Analyzer |
| 7 | Optional: **Power BI Service** trial + **on-premises data gateway** | Publishing, refresh, RLS testing. Needs a work/school account; a Microsoft 365 developer/trial tenant works. |
| 8 | Optional: **Azure free account** → ADF | One demo pipeline: copy CSV → SQL, then a Web activity that triggers the dataset refresh |

### Warehouse layers to create

```
CREATE SCHEMA stg;   -- raw copies of CSVs, all NVARCHAR, truncated each load
CREATE SCHEMA dw;    -- typed star schema: DimDate, DimCustomer, DimProduct, DimStore, FactSales, FactBudget
CREATE SCHEMA rpt;   -- views that Power BI connects to (business names, only needed columns)

CREATE LOGIN pbi_reader WITH PASSWORD = '<strong-password>';      -- keep secrets out of Git
CREATE USER  pbi_reader FOR LOGIN pbi_reader;
GRANT SELECT ON SCHEMA::rpt TO pbi_reader;                          -- least privilege

CREATE VIEW rpt.vw_FactSales AS
SELECT f.OrderDateKey, f.ShipDateKey, f.CustomerKey, f.ProductKey, f.StoreKey,
       f.Quantity, f.SalesAmount, f.CostAmount
FROM dw.FactSales f;
```

### Sample dataset (retail)

| Table | Grain / content | Approx. rows |
|---|---|---|
| FactSales | One row per order line: date keys, customer, product, store, qty, sales, cost | 1M (20M for POC 06) |
| FactBudget | Month × store × category target | ~3K |
| DimDate | Calendar 2021–2027 with fiscal columns | ~2.5K |
| DimCustomer | Customer with segment, city, region (SCD2 optional) | 50K |
| DimProduct | Product → subcategory → category, list price | 1K |
| DimStore / DimRegion | Store, region, regional manager email | 50 / 5 |
| SecUserRegion | UserEmail → RegionKey (for RLS) | ~10 |

## 02. The 12 hands-on POCs

> **Detailed technical guide for every POC**
>
> This section is the overview. Each POC has its own step-by-step guide, with full SQL, M, DAX and PowerShell code, validation queries, troubleshooting and interview questions, in `pdf/pocs/POC-NN-*.pdf` and `docs/pocs/POC-NN-*.md`. Start with **POC 00: Lab Setup**, which builds the `RetailDW` warehouse that all other POCs use.

### POC 01: Connect Power BI to SQL Server: compare the connection modes
*Level: Beginner*

#### Business requirement

Sales leadership wants a simple sales overview from the new warehouse.

#### Build steps

- Load sample data into SQL Server (stg → dw → rpt)
- Connect to `rpt` views with Import, then DirectQuery, then a native SQL query
- Add `pServer`/`pDatabase` parameters
- Compare file size, speed and feature limits

#### You learn

- Connection modes, read-only login, parameters, views as a contract

#### Done when (GitHub evidence)

A table comparing the modes in the README, plus screenshots

### POC 02: Power Query shaping and query folding
*Level: Beginner*

#### Business requirement

Product data arrives with messy text, a monthly-target sheet is in wide format, and regions come from a CSV.

#### Build steps

- Clean types, trim, split, replace values
- Unpivot the wide targets sheet
- Merge (join) and Append (union)
- Check *View Native Query* and order steps to keep folding
- Create a reusable function for file loading

#### You learn

- M basics, folding, privacy levels, staging queries

#### Done when (GitHub evidence)

Documented applied-steps list and a folding check

### POC 03: Star-schema data model
*Level: Beginner → Intermediate*

#### Business requirement

Model sales with Order Date and Ship Date, Customer, Product, Store and Budget.

#### Build steps

- Define grain for each fact
- Build a DimDate table (SQL or DAX) and mark it as the date table
- 1-to-many single-direction relationships; one inactive Ship Date relationship
- Add an Unknown member (-1) for orphan keys
- Hide technical keys and organize display folders

#### You learn

- Grain, role-playing dimensions, referential integrity, auto date/time off

#### Done when (GitHub evidence)

Model diagram screenshot and a data dictionary

### POC 04: Core DAX measures library
*Level: Intermediate*

#### Business requirement

Finance needs revenue, margin, YTD, PY, YoY %, running total, rank and % of total.

#### Build steps

- Base measures (Sales, Cost, Margin, Margin %)
- Time intelligence (YTD, QTD, PY, YoY)
- RANKX, ALLSELECTED, % of total, running total
- USERELATIONSHIP for ship-date sales
- Validate every measure against a SQL query

#### You learn

- Filter context, CALCULATE, iterators, variables

#### Done when (GitHub evidence)

A `kpi-catalogue.md` with each DAX formula and its business definition

### POC 05: Requirement → wireframe → executive sales dashboard
*Level: Intermediate*

#### Business requirement

Use the sample requirement in section 4 below.

#### Build steps

- Write the requirement and KPI definitions
- Sketch a wireframe and self-review it
- Build an overview page, drill-through customer page and tooltip page
- Bookmarks for chart/table toggle; custom JSON theme
- Mobile layout

#### You learn

- Requirement translation, visual choice, UX

#### Done when (GitHub evidence)

Requirement doc, wireframe and final screenshots side by side

### POC 06: Incremental refresh
*Level: Intermediate*

#### Business requirement

The fact table grows to tens of millions of rows; full refresh is too slow.

#### Build steps

- Generate a large fact (for example 20M rows) with the Python script
- Create `RangeStart`/`RangeEnd` and filter with folding
- Policy: archive 5 years, refresh the last 10 days
- Publish and inspect partitions (SSMS via XMLA if available)

#### You learn

- Partitioning, folding requirement, refresh windows

#### Done when (GitHub evidence)

Before/after refresh time

### POC 07: Row-Level and Object-Level Security
*Level: Intermediate*

#### Business requirement

Regional managers see only their regions; the CEO sees all; HR cannot see margin.

#### Build steps

- Static role, then dynamic RLS with a `SecUserRegion` table and `USERPRINCIPALNAME()`
- Test with *View as*
- OLS on margin columns via Tabular Editor
- Document the workspace-role trap (RLS applies to Viewers only)

#### You learn

- Security design and testing

#### Done when (GitHub evidence)

Security matrix (role → filter → members) and test evidence

### POC 08: Publish, gateway, refresh and App
*Level: Intermediate*

#### Business requirement

Make the dashboard available to users with a daily refresh.

#### Build steps

- Create a workspace in a trial tenant
- Install a standard on-premises gateway for local SQL Server
- Map the data source, schedule refresh, add failure alerts
- Publish an App with audiences, a subscription and a data alert

#### You learn

- Service operations: what happens after Desktop

#### Done when (GitHub evidence)

A runbook (`docs/runbook.md`) with screenshots

### POC 09: Performance tuning
*Level: Intermediate → Advanced*

#### Business requirement

A deliberately slow report (wide tables, bidirectional relationships, FILTER over the whole fact).

#### Build steps

- Measure with Performance Analyzer
- Analyze queries in DAX Studio (server timings)
- VertiPaq Analyzer: find heavy columns
- Fix and re-measure

#### You learn

- A repeatable tuning method

#### Done when (GitHub evidence)

A before/after table of timings and model size

### POC 10: Composite model and aggregations
*Level: Advanced*

#### Business requirement

Executives need summaries fast; analysts occasionally need order-line detail from a huge table.

#### Build steps

- DirectQuery fact + Import aggregation table
- Dual storage mode for dimensions
- Configure *Manage aggregations* and verify hits in DAX Studio

#### You learn

- Large-data design patterns

#### Done when (GitHub evidence)

Architecture note and timing evidence

### POC 11: Calculation groups, field parameters, dynamic formatting
*Level: Advanced*

#### Business requirement

Users want to switch metrics (Sales/Margin/Qty) and time views (MTD/YTD/PY) without 30 measures.

#### Build steps

- Calculation group for time intelligence
- Field parameters for metric/dimension switching
- Dynamic titles with SELECTEDVALUE; dynamic format strings

#### You learn

- Scalable model design

#### Done when (GitHub evidence)

Demo GIF of the switching behaviour

### POC 12: Capstone: an end-to-end project like a real job
*Level: Capstone*

#### Business requirement

Pick a domain (Retail sales, HR attrition or Finance budget vs actual) and do everything.

#### Build steps

- Requirement doc → SQL views → model → DAX → report → RLS → publish → runbook
- Optional: an ADF pipeline that loads one table and triggers a dataset refresh via REST
- Optional: save as .pbip and use deployment pipelines / Git integration
- Record a 3-minute demo video

#### You learn

- The full delivery lifecycle (Doc 1, section 5)

#### Done when (GitHub evidence)

Portfolio-ready repo with README, architecture diagram and screenshots

## 03. 8-week roadmap (about 8–10 hours/week)

| Week | Focus | Activities | POC |
|---|---|---|---|
| 1 | SQL refresh + local setup | Install tools, generate data, build stg/dw/rpt, write 10 practice queries | POC 01 |
| 2 | Power Query | Shaping, merge/append, parameters, folding | POC 02 |
| 3 | Data modeling | Star schema, date table, relationships, role-playing | POC 03 |
| 4 | DAX I | CALCULATE, filter context, time intelligence | POC 04 |
| 5 | Requirements + visualization | Requirement doc, wireframe, dashboard build | POC 05 |
| 6 | Service + security | Publish, gateway, refresh, RLS/OLS, App | POC 07, 08 |
| 7 | Scale + performance | Incremental refresh, tuning, composite | POC 06, 09, 10 |
| 8 | Advanced + capstone | Calc groups, field parameters, capstone, interview prep (Doc 2) | POC 11, 12 |

> **Certification path**
>
> **PL-300: Microsoft Power BI Data Analyst** maps directly to these POCs (prepare, model, visualize and analyze, deploy and maintain). Next step: **DP-600 / Fabric Analytics Engineer** if you want to grow toward Fabric and your ADF skills.

## 04. Sample business requirement (for POC 05)

| Field | Content |
|---|---|
| Title | Executive Sales Performance Dashboard |
| Audience | CEO, Sales Director, 5 Regional Managers (mobile + desktop) |
| Business questions | Are we on track vs budget? Which regions/categories drive growth or decline? Who are the top customers and products? Is margin eroding? |
| KPIs | Net Sales, Gross Margin %, Orders, Avg Order Value, Sales vs Budget %, YoY growth % |
| KPI definitions | Net Sales = SalesAmount − returns, by *order date*, in INR; Margin % = (Sales − Cost) / Sales |
| Dimensions / slicers | Date (FY, quarter, month), Region, Store, Category, Customer segment |
| Pages | 1) Overview, 2) Region drill-through, 3) Product analysis, 4) Customer detail (drill-through) |
| Refresh | Daily by 7:00 AM, after the ETL completes |
| Security | Regional managers see only their region; CEO/Director see all; margin hidden from the HR audience |
| Acceptance criteria | Totals reconcile to SQL within 0.01%; pages load in under 3 s; works on mobile |

### Wireframe pattern for the overview page

```
┌──────────────────────────────────────────────────────────────────────┐
│ Title + last refreshed                        [FY] [Region] [Category] │
├────────────┬────────────┬────────────┬────────────┬─────────────────────┤
│ Net Sales  │ Margin %   │ vs Budget  │ YoY %      │ Avg Order Value     │
├────────────┴────────────┴────────────┼────────────┴─────────────────────┤
│ Sales vs Budget trend (line, by month)│ Sales by Region (bar, sorted)    │
├───────────────────────────────────────┼──────────────────────────────────┤
│ Category × Month matrix (cond. format)│ Top 10 customers (drill-through) │
└───────────────────────────────────────┴──────────────────────────────────┘
```

## 05. Documentation templates

### README per POC

```
# POC 04 – Core DAX Measures Library
## Business problem
Finance needs consistent revenue, margin and time-comparison KPIs.
## Architecture
CSV → Python ETL → SQL Server (rpt views) → Power BI (Import)
## What I built
- 18 measures in display folders (Base, Time Intelligence, Ranking)
- Validated against SQL (see sql/04_tests/poc04_reconciliation.sql)
## Key DAX
Sales YoY % = DIVIDE([Total Sales] - [Sales PY], [Sales PY])
## Screenshots
![overview](../../screenshots/poc04_overview.png)
## What I learned / challenges
- Context transition caused wrong totals → fixed with SUMX over VALUES
## How to run
1. Run sql/01_ddl and etl/load_to_sql.py   2. Open powerbi/poc04/*.pbip   3. Set pServer/pDatabase
```

### KPI catalogue entry

| Measure | Business definition | DAX | Format | Owner | Validated by |
|---|---|---|---|---|---|
| Net Sales | Sales minus returns, by order date, INR | `SUM(FactSales[SalesAmount]) - [Returns]` | ₹ #,##0 | Finance | sql/04_tests/net_sales.sql |

### .gitignore essentials

```
# Power BI project – local-only files
**/.pbi/localSettings.json
**/.pbi/cache.abf
# secrets
etl/config.ini
*.env
# large data
data/raw/*.csv
!data/raw/sample_*.csv
```

> **Security hygiene for a public GitHub repo**
>
> - Never commit passwords, connection strings with credentials, tenant IDs or real company data.
> - Use synthetic data (Faker) only, and commit `config.example.ini` instead of the real config.
> - Strip real emails from RLS mapping tables; use `manager1@contoso.example`-style placeholders.

## 06. Copy-friendly master prompt

Paste this into Claude (or any assistant) to get step-by-step help building the portfolio. The same text is in `prompts/master_prompt.txt`, which is easier to copy than a PDF.

```
ROLE: Act as a senior Power BI developer and mentor. Help me build a hands-on, end-to-end learning portfolio that I will publish on GitHub.

MY CONTEXT
- Goal: become a Power BI developer. My scope is pulling data that has already been processed (ETL'd) from a database and turning it into reports that meet business requirements.
- Flow to simulate: Raw data -> ETL (ADF/Python) -> SQL warehouse (stg -> dw -> rpt views) -> Power BI Desktop (Power Query, star-schema model, DAX, visuals) -> Power BI Service (publish, gateway, refresh, RLS, App) -> business users.
- Current skills: basic Azure Data Factory. Main gaps: SQL depth, data modeling, DAX, Power BI Service and security.
- Machine: Windows 11, local and free tools: SQL Server 2022 Developer, SSMS, Python (pandas, sqlalchemy, pyodbc, faker), Power BI Desktop, DAX Studio, Tabular Editor 2, Git/GitHub. Optional: Power BI Service trial + on-premises gateway, Azure free account for ADF.

REPO STRUCTURE (use this)
powerbi-portfolio/
  README.md
  docs/ (architecture.md, requirements/, data-dictionary.md, kpi-catalogue.md, runbook.md)
  data/raw/
  etl/ (generate_data.py, load_to_sql.py, config.example.ini)
  sql/01_ddl/ 02_procs/ 03_views/ 04_tests/
  powerbi/pocNN-name/ (saved as .pbip, not .pbix)
  screenshots/
  .gitignore

POCs TO BUILD (one at a time)
01 Connect to SQL Server: Import vs DirectQuery vs native query, parameters
02 Power Query shaping + query folding
03 Star-schema model: grain, date table, role-playing dates, unknown member
04 Core DAX library: CALCULATE, YTD/PY/YoY, rank, % of total, running total
05 Requirement -> wireframe -> executive sales dashboard
06 Incremental refresh (RangeStart/RangeEnd)
07 Dynamic RLS + OLS
08 Publish, gateway, scheduled refresh, App, subscriptions, alerts
09 Performance tuning: Performance Analyzer, DAX Studio, VertiPaq Analyzer
10 Composite model + aggregations
11 Calculation groups, field parameters, dynamic titles/formats
12 Capstone end-to-end project (optional ADF pipeline that triggers the dataset refresh via REST API)

FOR EACH POC GIVE ME
- Business requirement and acceptance criteria
- Exact SQL (DDL, views, test queries), Python and M/DAX code ready to copy
- Step-by-step Power BI Desktop/Service clicks
- How to validate numbers against SQL
- README content for the POC folder (problem, architecture, steps, screenshots list, learnings)
- 5 interview questions (theory, scenario, negative, security) with answers that this POC prepares me for

RULES
- Start with the local setup + data generator + POC 01 in full detail. Then wait until I say "next" before each following POC.
- Use synthetic data only; never put secrets in code meant for GitHub.
- Use code blocks for all code. Keep explanations practical, beginner-friendly and industry-accurate.
- At the end of each POC, tell me how to commit it (git commands + commit message).
```

---
*This Markdown file mirrors the PDF of the same name in `pdf/guides/`.*
