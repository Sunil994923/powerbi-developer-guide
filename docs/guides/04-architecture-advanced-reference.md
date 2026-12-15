# Architecture, Data Flow & Role Clarity

*Power BI Developer Guide · Document 1 of 3*

From raw data to business decisions: where the Power BI developer fits, what the role owns, the value it creates, and how to rebuild the full flow on your laptop.

`End-to-end architecture` · `Import vs DirectQuery` · `Consumption channels` · `RACI` · `Career & pay` · `Local lab`

---

## Contents

- **01** Raw data to business decisions: the big picture
- **02** Stage-by-stage walkthrough
- **03** How Power BI gets data from the database
- **04** How business clients consume the output
- **05** Delivery lifecycle of a dashboard request
- **06** Role clarity: what a Power BI developer owns
- **07** What this role creates: value, demand and pay
- **08** Skill match and gap analysis
- **09** Local end-to-end setup and GitHub structure
- **10** Glossary

> **How to use this guide set**
>
> - **Doc 1 (this one)**: understand the flow, the role and where you fit.
> - **Doc 2: Interview Q&A**: theory, scenario, negative-case and security questions with answers.
> - **Doc 3: Hands-on POC Playbook**: local setup, 12 POCs, an 8-week plan, templates and the copy-friendly master prompt.

## 01. Raw data to business decisions: the big picture

Data is created in business systems. Data engineering moves it, cleans it and stores it in a warehouse. The **Power BI developer** connects to that curated data, turns it into a trustworthy model with KPIs, designs reports around a business requirement, then publishes and secures them so business users can make decisions.

![Figure 1](assets/04-architecture-advanced-reference-fig1.svg)

*Figure 1: End-to-end architecture. Layers 4–6 (yellow dashed frame) are the Power BI developer's core scope. Governance applies to every layer.*

> **One-line summary**
>
> **Sources → ETL (ADF) → Warehouse (curated views) → Power BI Desktop (Power Query + model + DAX + visuals) → Power BI Service (publish, refresh, security) → Apps, Teams, email and mobile → business decisions → new requirements.**

## 02. Stage-by-stage walkthrough

| # | Stage | What happens | Typical owner | Tools | Output |
|---|---|---|---|---|---|
| 1 | **Sources** | Business transactions are recorded: orders, invoices, customers, HR events. | App / business teams | SAP, Salesforce, Dynamics, Excel, APIs | Raw operational data |
| 2 | **Ingest + ETL** | Data is extracted on a schedule, copied to the lake, then cleaned, de-duplicated and conformed. | Data engineer | ADF, SSIS, Databricks, Fabric pipelines | Pipelines + logs |
| 3 | **Store** | Layered storage (raw → clean → curated). The warehouse holds facts and dimensions plus reporting views. | Data engineer (+ BI dev input) | ADLS, Azure SQL, Synapse, Fabric Warehouse, SQL Server | Star schema, `rpt` views |
| 4 | **PBI Desktop** | Connect to views, shape with Power Query, build relationships, write DAX measures, design pages. | **Power BI developer** | Power BI Desktop, DAX Studio, Tabular Editor | .pbix / .pbip |
| 5 | **PBI Service** | Publish to a workspace, configure the gateway and scheduled refresh, apply RLS, promote Dev → Test → Prod. | **Power BI developer** (+ admin) | Power BI Service, gateway, deployment pipelines | Live semantic model + reports |
| 6 | **Consume** | Share through an App, Teams tab, email subscription, mobile, Excel or embedding. | **Power BI developer** | Apps, subscriptions, alerts | Accessible insights |
| 7 | **Business** | Leaders and managers act on KPIs, then come back with new questions. | Business stakeholders | - | Decisions + new requirements |

> **The hand-off contract**
>
> The cleanest setup is for data engineering to expose **reporting views** (for example `rpt.vw_FactSales`, `rpt.vw_DimCustomer`) with business-friendly column names. Power BI connects only to those views. If tables change underneath, the view keeps reports from breaking.

## 03. How Power BI gets data from the database

| Mode | How it works | Pros | Cons | Use when |
|---|---|---|---|---|
| **Import** (default) | Data is copied into the in-memory VertiPaq engine and refreshed on a schedule. | Fastest visuals, full DAX + Power Query | Data only as fresh as the last refresh; model size limits (1 GB per model on Pro) | Most reports. Start here. |
| **DirectQuery** | Each visual sends SQL to the source at view time. | Near-real-time, no size limit in PBI | Slower, load on DB, some DAX/M limits, 1M-row intermediate limit | Huge or real-time data, or security must stay in the DB |
| **Composite** | Mix of Import and DirectQuery tables (dual storage, aggregations). | Speed for summaries, detail on demand | More design complexity | Large facts with summary-level dashboards |
| **Live connection** | Report connects to an existing published semantic model or SSAS. | One model reused by many reports | Cannot change the model in the report | Enterprise shared models ("golden dataset") |
| **Direct Lake** (Fabric) | Reads Delta/Parquet files in OneLake directly. | Import-like speed without a scheduled copy | Requires Microsoft Fabric capacity | Fabric lakehouse/warehouse projects |

### Recommended connection pattern (what interviewers expect)

- Connect with a **read-only SQL login** or Entra ID account (least privilege), granted `SELECT` on the `rpt` schema only.
- Use **Power Query parameters** for `ServerName` and `DatabaseName` so Dev, Test and Prod can be switched without editing queries.
- Prefer **views over raw tables**. Keep transformations that **fold** (run in SQL) and push heavy logic upstream to SQL or ETL.
- Bring only needed columns and rows. Integer keys, no free-text blobs, split date and time.
- Use **Import + incremental refresh** for large facts. Use DirectQuery only for a clear real-time need.

## 04. How business clients consume the output

| Channel | What the user gets | Best for |
|---|---|---|
| **Power BI App** | A packaged, read-only set of reports and dashboards with navigation and audiences | Main delivery method to business users |
| **Dashboard** | A single page of pinned tiles from several reports; supports data alerts | Executives' at-a-glance KPIs |
| **Microsoft Teams / SharePoint** | Report embedded as a tab or web part | Teams that work inside Teams |
| **Email subscriptions** | Scheduled snapshot (image/PDF) with a link | Daily or weekly status emails |
| **Data alerts** | Notification when a KPI crosses a threshold | Operations and exceptions |
| **Mobile app** | Phone-optimized layout | Field sales, leadership on the move |
| **Analyze in Excel** | Pivot tables connected live to the semantic model | Finance and analysts who live in Excel |
| **Paginated reports** | Pixel-perfect, printable, multi-page (invoices, statements) | Operational and regulatory reports |
| **Embedded** | Reports inside an internal portal or a customer-facing app | Partners and external customers |

> **Licensing in one paragraph**
>
> Authors need **Pro** (or Premium Per User) to publish and share. Viewers also need Pro/PPU, **unless** the workspace runs on Premium or **Fabric capacity F64 or higher**, where free users can view. Deployment pipelines, larger models and 48 refreshes/day need Premium, PPU or Fabric capacity. Pro allows 8 scheduled refreshes/day.

## 05. Delivery lifecycle of a dashboard request

![Figure 2](assets/04-architecture-advanced-reference-fig2.svg)

*Figure 2: How one business request becomes a production dashboard*

| Step | Key questions / activities | Artifact you produce |
|---|---|---|
| 1. Requirements | Who is the audience? Which decisions? Which KPIs, with exact definitions? What grain, filters, refresh frequency, security and devices? | Requirement doc + KPI dictionary |
| 2. Data discovery | Which views/tables hold the data? Are keys clean? Do totals reconcile with the source system? | Source-to-report mapping, data-quality notes |
| 3. Wireframe | Sketch pages: KPI cards on top, trends, breakdowns, detail. Get sign-off before building. | Wireframe (PowerPoint / Figma / paper) |
| 4. Model + DAX | Star schema, date table, relationships, base and time-intelligence measures. | Semantic model + measure catalogue |
| 5. Build report | Visuals, slicers, drill-through, tooltips, bookmarks, theme, mobile layout. | Report pages |
| 6. UAT | Business users test; numbers reconciled against source; feedback fixed. | UAT checklist + sign-off |
| 7. Deploy + secure | Publish, gateway, scheduled refresh, RLS roles, App audience, Dev → Test → Prod. | Production app + runbook |
| 8. Support | Monitor refresh failures, usage metrics, performance; handle enhancements. | Change log, support tickets |

## 06. Role clarity: what a Power BI developer owns

> **Role statement**
>
> **A Power BI developer turns curated warehouse data into secure, fast, reliable and easy-to-read reports that answer specific business questions.** You sit between data engineering (upstream) and the business (downstream). You translate business language into data models and DAX, and data back into business insight.

#### You own

- Requirement → KPI translation
- Power Query and connections
- Star-schema semantic model
- DAX measures
- Report design and UX
- Publishing, refresh, RLS
- Report performance
- Documentation

#### You contribute to

- Reporting views in SQL
- Data-quality rules
- Naming / KPI standards
- ETL timing (refresh after load)
- Workspace governance
- User training

#### You usually do not own

- Building ADF pipelines
- Source-system fixes
- Data lake architecture
- Tenant admin settings
- Licensing purchases
- Defining business strategy

### RACI: who does what

| Activity | Business user | Business analyst | Data engineer | **Power BI developer** | PBI admin |
|---|---|---|---|---|---|
| Define requirement / KPI | A | R | I | C | - |
| Build ETL pipelines | - | I | R/A | C | - |
| Create reporting views | - | I | R | C (often R) | - |
| Semantic model + DAX | - | C | C | **R/A** | - |
| Report design | C | C | - | **R/A** | - |
| Gateway + refresh | - | - | C | **R** | A |
| RLS / access | A (who sees what) | C | - | **R** | C |
| UAT sign-off | **A** | R | - | C | - |
| Tenant settings | - | - | - | C | **R/A** |

R = Responsible, A = Accountable, C = Consulted, I = Informed

### A typical day

- Morning: check overnight refresh status and fix failures (gateway, credentials, schema changes).
- Stand-up: update on stories such as "Sales by region dashboard" or "Add YoY margin KPI".
- Build: write SQL to validate data, add measures, design visuals, optimize slow pages.
- Stakeholder call: demo a wireframe or UAT build and clarify a KPI definition (for example, "Is revenue net of returns?").
- Release: publish to Test, run the reconciliation checklist, promote to Prod, update the App and release notes.

## 07. What this role creates: value, demand and pay

### Business value you create

#### Single version of truth

One certified model replaces dozens of conflicting Excel files, so everyone sees the same numbers.

#### Time saved

Manual monthly reporting that took days becomes an automatic daily refresh. Analysts move from preparing data to analyzing it.

#### Faster decisions

Managers see yesterday's sales, stock-outs or attrition today and act sooner, which is direct revenue or cost impact.

#### Self-service

A good semantic model lets analysts answer their own questions in Excel or new reports without new tickets.

#### Governance and trust

RLS, certified datasets and documented KPIs reduce data leaks and disputes over the numbers.

#### Visibility

Executives use your dashboards in meetings, so the role is highly visible.

### Market demand

- Power BI is among the most widely used enterprise BI tools, so demand comes from IT services, product companies, consulting, BFSI, retail, healthcare and manufacturing.
- Microsoft Fabric is pulling Power BI developers toward **analytics engineering** (lakehouse + semantic models), so ADF/Fabric knowledge is an advantage.
- Common job titles: Power BI Developer, BI Developer, Data Visualization Engineer, Reporting Analyst, BI Consultant, Analytics Engineer.

### Indicative salary bands

| Experience | India (₹ LPA, indicative) | US (USD/yr, indicative) | Typical title |
|---|---|---|---|
| 0–2 yrs | 3 – 6 | 60k – 80k | Junior BI / Reporting Analyst |
| 2–5 yrs | 6 – 12 | 80k – 110k | Power BI Developer |
| 5–8 yrs | 12 – 20 | 105k – 135k | Senior Power BI / BI Developer |
| 8+ yrs | 20 – 35+ | 130k – 165k+ | BI Lead / BI Architect / Analytics Engineer |

> **These numbers are only a guide**
>
> Salaries vary widely by city, company type (product vs services), domain and skill depth (DAX, modeling, Fabric, Azure). Check current listings on Naukri, LinkedIn, Glassdoor or AmbitionBox before negotiating. The levers that raise pay most are **strong data modeling + DAX**, **Azure/Fabric end-to-end skills**, **PL-300 / DP-600 certification** and a **public GitHub portfolio**.

### Career path

**Reporting Analyst → Power BI Developer → Senior BI Developer → BI Lead / Architect**, or a branch into **Analytics Engineer / Fabric Data Engineer**. Your ADF background makes the second branch easier.

## 08. Skill match and gap analysis

| Skill | Needed level | Your current level | Gap | How to close it |
|---|---|---|---|---|
| ADF / ETL concepts | Understand pipelines and timing | Basic ✔ | **Low** | Enough. Learn to trigger a dataset refresh after a pipeline run. |
| SQL (joins, CTEs, window functions, views) | Strong | Unknown | **Medium–High** | Write `rpt` views and reconciliation queries for every POC. |
| Data modeling (star schema) | Strong | To build | **High** | POC 3. Practise fact/dim grain, date table, role-playing dimensions. |
| Power Query (M) | Good | To build | **Medium** | POC 2. Learn query folding and parameters. |
| DAX | Strong | To build | **High** | POC 4 + 11. CALCULATE, filter context, time intelligence. |
| Visualization / UX | Good | To build | **Medium** | POC 5. Requirement-driven pages and wireframes. |
| Power BI Service, gateway, RLS | Good | To build | **Medium** | POCs 7, 8. Use a free trial tenant. |
| Performance tuning | Good (for mid-level) | To build | **Medium** | POC 9. DAX Studio, VertiPaq Analyzer. |
| Git + documentation | Good | To build | **Low** | Save as .pbip, write a README per POC. |
| Stakeholder communication | Strong | - | - | Practise explaining KPIs in plain language (Doc 2, scenarios). |

> **Verdict**
>
> **Good fit.** The role is mainly downstream of ETL, so basic ADF is enough. Knowing it helps you understand refresh timing and data lineage, which many Power BI developers lack. Your main effort should go to **SQL → star-schema modeling → DAX**, in that order. Interviews mostly test these three. The PL-300 certification is a structured way to prove the skills.

## 09. Local end-to-end setup and GitHub structure

![Figure 3](assets/04-architecture-advanced-reference-fig3.svg)

*Figure 3: Local lab that mirrors the enterprise flow on one laptop*

| Layer | Enterprise tool | Local equivalent (free) |
|---|---|---|
| Sources | SAP / CRM | CSV files from a Python data generator |
| Ingest + ETL | Azure Data Factory | Python (pandas + SQLAlchemy). Optional: an ADF free account for one demo pipeline |
| Warehouse | Azure SQL / Synapse / Fabric | SQL Server 2022 Developer Edition (or Express) + SSMS |
| BI authoring | Power BI Desktop | Power BI Desktop (free, Windows) |
| Publish / share | Power BI Service | Power BI Service trial (needs a work/school account) + on-premises data gateway |
| Quality tools | DAX Studio, Tabular Editor | DAX Studio (free), Tabular Editor 2 (free) |
| Version control | Azure DevOps / GitHub | Git + GitHub, Power BI Project (.pbip) format |

### Recommended repository layout

```
powerbi-portfolio/
├── README.md                 # overview, architecture diagram, how to run, screenshots
├── docs/
│   ├── architecture.md       # end-to-end flow (this guide)
│   ├── requirements/         # one requirement doc per dashboard
│   ├── data-dictionary.md    # tables, columns, grain
│   └── kpi-catalogue.md      # measure name, DAX, business definition, owner
├── data/
│   └── raw/                  # sample CSVs (small, or a generator script)
├── etl/
│   ├── config.example.ini    # server/db names – NO passwords committed
│   ├── generate_data.py      # creates realistic fake data
│   └── load_to_sql.py        # raw -> stg -> dw
├── sql/
│   ├── 01_ddl/               # schemas stg, dw, rpt + tables
│   ├── 02_procs/             # load / merge procedures
│   ├── 03_views/             # rpt.vw_* reporting views (Power BI connects here)
│   └── 04_tests/             # reconciliation & data-quality queries
├── powerbi/
│   ├── poc01-connect/        # saved as .pbip (text, Git-friendly)
│   ├── poc02-power-query/
│   └── ...
├── screenshots/
└── .gitignore                # *.pbix (optional), .pbi/cache, localSettings, *.ini secrets
```

> **Why .pbip?**
>
> A `.pbix` is a binary zip, so GitHub cannot show what changed. **File → Save as → Power BI Project (.pbip)** stores the report and model as text (JSON + TMDL), so every measure and visual change appears as a readable diff. Commit the `.pbip` folders and screenshots.

## 10. Glossary

| Term | Meaning |
|---|---|
| ETL / ELT | Extract-Transform-Load (transform before loading) / Extract-Load-Transform (transform inside the warehouse). |
| Bronze / Silver / Gold | Medallion layers: raw → cleaned → business-ready. |
| Fact table | Numeric events at a defined grain (one row per order line): SalesAmount, Qty. |
| Dimension | Descriptive context: Customer, Product, Date, Region. |
| Grain | What one row in a fact table represents. Always define it first. |
| Star schema | Fact in the centre, dimensions around it, one-to-many relationships. Best practice for Power BI. |
| Semantic model | The published Power BI model (tables, relationships, measures, security); formerly called "dataset". |
| Power Query / M | The data-shaping layer and its language. |
| DAX | Data Analysis Expressions, the formula language for measures and calculated columns. |
| Query folding | Power Query translating your steps into native SQL so the database does the work. |
| VertiPaq | Power BI's in-memory columnar compression engine (Import mode). |
| Gateway | Bridge software that lets the cloud service reach on-premises data for refresh or DirectQuery. |
| RLS / OLS | Row-Level / Object-Level Security: restrict rows, or whole tables/columns, per user role. |
| Workspace / App | Collaboration container for content / read-only package published to business users. |
| Deployment pipeline | Dev → Test → Prod promotion of Power BI content. |
| Fabric | Microsoft's unified analytics platform (OneLake, pipelines, warehouse, Power BI). |

---
*This Markdown file mirrors the PDF of the same name in `pdf/guides/`.*
