from common import *
from doc1_architecture import local_svg

POCS = [
("POC 01", "Connect Power BI to SQL Server: compare the connection modes", "Beginner",
 "Sales leadership wants a simple sales overview from the new warehouse.",
 ["Load sample data into SQL Server (stg → dw → rpt)", "Connect to <code>rpt</code> views with Import, then DirectQuery, then a native SQL query",
  "Add <code>pServer</code>/<code>pDatabase</code> parameters", "Compare file size, speed and feature limits"],
 ["Connection modes, read-only login, parameters, views as a contract"], "A table comparing the modes in the README, plus screenshots"),
("POC 02", "Power Query shaping and query folding", "Beginner",
 "Product data arrives with messy text, a monthly-target sheet is in wide format, and regions come from a CSV.",
 ["Clean types, trim, split, replace values", "Unpivot the wide targets sheet", "Merge (join) and Append (union)",
  "Check <i>View Native Query</i> and order steps to keep folding", "Create a reusable function for file loading"],
 ["M basics, folding, privacy levels, staging queries"], "Documented applied-steps list and a folding check"),
("POC 03", "Star-schema data model", "Beginner → Intermediate",
 "Model sales with Order Date and Ship Date, Customer, Product, Store and Budget.",
 ["Define grain for each fact", "Build a DimDate table (SQL or DAX) and mark it as the date table", "1-to-many single-direction relationships; one inactive Ship Date relationship",
  "Add an Unknown member (-1) for orphan keys", "Hide technical keys and organize display folders"],
 ["Grain, role-playing dimensions, referential integrity, auto date/time off"], "Model diagram screenshot and a data dictionary"),
("POC 04", "Core DAX measures library", "Intermediate",
 "Finance needs revenue, margin, YTD, PY, YoY %, running total, rank and % of total.",
 ["Base measures (Sales, Cost, Margin, Margin %)", "Time intelligence (YTD, QTD, PY, YoY)", "RANKX, ALLSELECTED, % of total, running total",
  "USERELATIONSHIP for ship-date sales", "Validate every measure against a SQL query"],
 ["Filter context, CALCULATE, iterators, variables"], "A <code>kpi-catalogue.md</code> with each DAX formula and its business definition"),
("POC 05", "Requirement → wireframe → executive sales dashboard", "Intermediate",
 "Use the sample requirement in section 4 below.",
 ["Write the requirement and KPI definitions", "Sketch a wireframe and self-review it", "Build an overview page, drill-through customer page and tooltip page",
  "Bookmarks for chart/table toggle; custom JSON theme", "Mobile layout"],
 ["Requirement translation, visual choice, UX"], "Requirement doc, wireframe and final screenshots side by side"),
("POC 06", "Incremental refresh", "Intermediate",
 "The fact table grows to tens of millions of rows; full refresh is too slow.",
 ["Generate a large fact (for example 20M rows) with the Python script", "Create <code>RangeStart</code>/<code>RangeEnd</code> and filter with folding",
  "Policy: archive 5 years, refresh the last 10 days", "Publish and inspect partitions (SSMS via XMLA if available)"],
 ["Partitioning, folding requirement, refresh windows"], "Before/after refresh time"),
("POC 07", "Row-Level and Object-Level Security", "Intermediate",
 "Regional managers see only their regions; the CEO sees all; HR cannot see margin.",
 ["Static role, then dynamic RLS with a <code>SecUserRegion</code> table and <code>USERPRINCIPALNAME()</code>", "Test with <i>View as</i>",
  "OLS on margin columns via Tabular Editor", "Document the workspace-role trap (RLS applies to Viewers only)"],
 ["Security design and testing"], "Security matrix (role → filter → members) and test evidence"),
("POC 08", "Publish, gateway, refresh and App", "Intermediate",
 "Make the dashboard available to users with a daily refresh.",
 ["Create a workspace in a trial tenant", "Install a standard on-premises gateway for local SQL Server",
  "Map the data source, schedule refresh, add failure alerts", "Publish an App with audiences, a subscription and a data alert"],
 ["Service operations: what happens after Desktop"], "A runbook (<code>docs/runbook.md</code>) with screenshots"),
("POC 09", "Performance tuning", "Intermediate → Advanced",
 "A deliberately slow report (wide tables, bidirectional relationships, FILTER over the whole fact).",
 ["Measure with Performance Analyzer", "Analyze queries in DAX Studio (server timings)", "VertiPaq Analyzer: find heavy columns",
  "Fix and re-measure"], ["A repeatable tuning method"], "A before/after table of timings and model size"),
("POC 10", "Composite model and aggregations", "Advanced",
 "Executives need summaries fast; analysts occasionally need order-line detail from a huge table.",
 ["DirectQuery fact + Import aggregation table", "Dual storage mode for dimensions", "Configure <i>Manage aggregations</i> and verify hits in DAX Studio"],
 ["Large-data design patterns"], "Architecture note and timing evidence"),
("POC 11", "Calculation groups, field parameters, dynamic formatting", "Advanced",
 "Users want to switch metrics (Sales/Margin/Qty) and time views (MTD/YTD/PY) without 30 measures.",
 ["Calculation group for time intelligence", "Field parameters for metric/dimension switching", "Dynamic titles with SELECTEDVALUE; dynamic format strings"],
 ["Scalable model design"], "Demo GIF of the switching behaviour"),
("POC 12", "Capstone: an end-to-end project like a real job", "Capstone",
 "Pick a domain (Retail sales, HR attrition or Finance budget vs actual) and do everything.",
 ["Requirement doc → SQL views → model → DAX → report → RLS → publish → runbook", "Optional: an ADF pipeline that loads one table and triggers a dataset refresh via REST",
  "Optional: save as .pbip and use deployment pipelines / Git integration", "Record a 3-minute demo video"],
 ["The full delivery lifecycle (Doc 1, section 5)"], "Portfolio-ready repo with README, architecture diagram and screenshots"),
]

ROADMAP = [
    ["1", "SQL refresh + local setup", "Install tools, generate data, build stg/dw/rpt, write 10 practice queries", "POC 01"],
    ["2", "Power Query", "Shaping, merge/append, parameters, folding", "POC 02"],
    ["3", "Data modeling", "Star schema, date table, relationships, role-playing", "POC 03"],
    ["4", "DAX I", "CALCULATE, filter context, time intelligence", "POC 04"],
    ["5", "Requirements + visualization", "Requirement doc, wireframe, dashboard build", "POC 05"],
    ["6", "Service + security", "Publish, gateway, refresh, RLS/OLS, App", "POC 07, 08"],
    ["7", "Scale + performance", "Incremental refresh, tuning, composite", "POC 06, 09, 10"],
    ["8", "Advanced + capstone", "Calc groups, field parameters, capstone, interview prep (Doc 2)", "POC 11, 12"],
]

MASTER_PROMPT = open(__file__.replace("doc3_playbook.py", "master_prompt.txt"), encoding="utf-8").read()


def poc_card(p):
    pid, title, lvl, req, steps, learn, done = p
    return (f'<div class="poc"><div class="hd"><span class="id">{pid}</span><b>{title}</b><span class="lvl">{lvl}</span></div>'
            f'<div class="bd"><div class="full"><h4>Business requirement</h4><p>{req}</p></div>'
            f'<div><h4>Build steps</h4>{ul(steps)}</div>'
            f'<div><h4>You learn</h4>{ul(learn)}<h4 style="margin-top:2mm">Done when (GitHub evidence)</h4><p>{done}</p></div></div></div>')


def build():
    body = []
    body.append(sec("01", "Local lab setup (Windows)",
        figure(local_svg(), "The local lab that mirrors the enterprise flow")
        + tbl(["#", "Install", "Why / notes"], [
            ["1", "<b>SQL Server 2022 Developer Edition</b> (free) or Express", "Local warehouse. Alternative: Azure SQL free offer."],
            ["2", "<b>SSMS</b> (SQL Server Management Studio)", "Run DDL, views, reconciliation queries"],
            ["3", "<b>Power BI Desktop</b> (Microsoft Store version auto-updates)", "Authoring; enable the <i>Power BI Project (.pbip)</i> save option if your version requires it"],
            ["4", "<b>Python 3</b> + <code>pip install pandas sqlalchemy pyodbc faker</code>", "Data generator + ETL. Install ODBC Driver 18 for SQL Server."],
            ["5", "<b>Git</b> + <b>VS Code</b> + GitHub account", "Version control and documentation"],
            ["6", "<b>DAX Studio</b>, <b>Tabular Editor 2</b> (free)", "Performance tuning, OLS, Best Practice Analyzer"],
            ["7", "Optional: <b>Power BI Service</b> trial + <b>on-premises data gateway</b>", "Publishing, refresh, RLS testing. Needs a work/school account; a Microsoft 365 developer/trial tenant works."],
            ["8", "Optional: <b>Azure free account</b> → ADF", "One demo pipeline: copy CSV → SQL, then a Web activity that triggers the dataset refresh"]])
        + "<h3>Warehouse layers to create</h3>"
        + code("""CREATE SCHEMA stg;   -- raw copies of CSVs, all NVARCHAR, truncated each load
CREATE SCHEMA dw;    -- typed star schema: DimDate, DimCustomer, DimProduct, DimStore, FactSales, FactBudget
CREATE SCHEMA rpt;   -- views that Power BI connects to (business names, only needed columns)

CREATE LOGIN pbi_reader WITH PASSWORD = '<strong-password>';      -- keep secrets out of Git
CREATE USER  pbi_reader FOR LOGIN pbi_reader;
GRANT SELECT ON SCHEMA::rpt TO pbi_reader;                          -- least privilege

CREATE VIEW rpt.vw_FactSales AS
SELECT f.OrderDateKey, f.ShipDateKey, f.CustomerKey, f.ProductKey, f.StoreKey,
       f.Quantity, f.SalesAmount, f.CostAmount
FROM dw.FactSales f;""")
        + "<h3>Sample dataset (retail)</h3>"
        + tbl(["Table", "Grain / content", "Approx. rows"], [
            ["FactSales", "One row per order line: date keys, customer, product, store, qty, sales, cost", "1M (20M for POC 06)"],
            ["FactBudget", "Month × store × category target", "~3K"],
            ["DimDate", "Calendar 2021–2027 with fiscal columns", "~2.5K"],
            ["DimCustomer", "Customer with segment, city, region (SCD2 optional)", "50K"],
            ["DimProduct", "Product → subcategory → category, list price", "1K"],
            ["DimStore / DimRegion", "Store, region, regional manager email", "50 / 5"],
            ["SecUserRegion", "UserEmail → RegionKey (for RLS)", "~10"]]), brk=True))

    body.append(sec("02", "The 12 hands-on POCs",
        callout("ok", "Detailed technical guide for every POC",
                "<p>This section is the overview. Each POC has its own step-by-step guide, with full SQL, M, DAX and PowerShell code, validation queries, troubleshooting and interview questions, in "
                "<code>pdf/pocs/POC-NN-*.pdf</code> and <code>docs/pocs/POC-NN-*.md</code>. Start with <b>POC 00: Lab Setup</b>, which builds the <code>RetailDW</code> warehouse that all other POCs use.</p>")
        + "".join(poc_card(p) for p in POCS), brk=True))

    body.append(sec("03", "8-week roadmap (about 8–10 hours/week)",
        tbl(["Week", "Focus", "Activities", "POC"], ROADMAP)
        + callout("tip", "Certification path", "<p><b>PL-300: Microsoft Power BI Data Analyst</b> maps directly to these POCs (prepare, model, visualize and analyze, deploy and maintain). "
                  "Next step: <b>DP-600 / Fabric Analytics Engineer</b> if you want to grow toward Fabric and your ADF skills.</p>")))

    body.append(sec("04", "Sample business requirement (for POC 05)",
        tbl(["Field", "Content"], [
            ["Title", "Executive Sales Performance Dashboard"],
            ["Audience", "CEO, Sales Director, 5 Regional Managers (mobile + desktop)"],
            ["Business questions", "Are we on track vs budget? Which regions/categories drive growth or decline? Who are the top customers and products? Is margin eroding?"],
            ["KPIs", "Net Sales, Gross Margin %, Orders, Avg Order Value, Sales vs Budget %, YoY growth %"],
            ["KPI definitions", "Net Sales = SalesAmount − returns, by <i>order date</i>, in INR; Margin % = (Sales − Cost) / Sales"],
            ["Dimensions / slicers", "Date (FY, quarter, month), Region, Store, Category, Customer segment"],
            ["Pages", "1) Overview, 2) Region drill-through, 3) Product analysis, 4) Customer detail (drill-through)"],
            ["Refresh", "Daily by 7:00 AM, after the ETL completes"],
            ["Security", "Regional managers see only their region; CEO/Director see all; margin hidden from the HR audience"],
            ["Acceptance criteria", "Totals reconcile to SQL within 0.01%; pages load in under 3 s; works on mobile"]])
        + "<h3>Wireframe pattern for the overview page</h3>"
        + code("""┌──────────────────────────────────────────────────────────────────────┐
│ Title + last refreshed                        [FY] [Region] [Category] │
├────────────┬────────────┬────────────┬────────────┬─────────────────────┤
│ Net Sales  │ Margin %   │ vs Budget  │ YoY %      │ Avg Order Value     │
├────────────┴────────────┴────────────┼────────────┴─────────────────────┤
│ Sales vs Budget trend (line, by month)│ Sales by Region (bar, sorted)    │
├───────────────────────────────────────┼──────────────────────────────────┤
│ Category × Month matrix (cond. format)│ Top 10 customers (drill-through) │
└───────────────────────────────────────┴──────────────────────────────────┘""", light=True), brk=True))

    body.append(sec("05", "Documentation templates",
        "<h3>README per POC</h3>"
        + code("""# POC 04 – Core DAX Measures Library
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
1. Run sql/01_ddl and etl/load_to_sql.py   2. Open powerbi/poc04/*.pbip   3. Set pServer/pDatabase""", light=True)
        + "<h3>KPI catalogue entry</h3>"
        + tbl(["Measure", "Business definition", "DAX", "Format", "Owner", "Validated by"],
              [["Net Sales", "Sales minus returns, by order date, INR", "<code>SUM(FactSales[SalesAmount]) - [Returns]</code>", "₹ #,##0", "Finance", "sql/04_tests/net_sales.sql"]])
        + "<h3>.gitignore essentials</h3>"
        + code("""# Power BI project – local-only files
**/.pbi/localSettings.json
**/.pbi/cache.abf
# secrets
etl/config.ini
*.env
# large data
data/raw/*.csv
!data/raw/sample_*.csv""", light=True)
        + callout("sec", "Security hygiene for a public GitHub repo",
                  ul(["Never commit passwords, connection strings with credentials, tenant IDs or real company data.",
                      "Use synthetic data (Faker) only, and commit <code>config.example.ini</code> instead of the real config.",
                      "Strip real emails from RLS mapping tables; use <code>manager1@contoso.example</code>-style placeholders."])), brk=True))

    body.append(sec("06", "Copy-friendly master prompt",
        '<p class="lead">Paste this into Claude (or any assistant) to get step-by-step help building the portfolio. The same text is in <code>prompts/master_prompt.txt</code>, which is easier to copy than a PDF.</p>'
        + code(MASTER_PROMPT), brk=True))

    cov = cover("Power BI Developer Guide · Document 3 of 3", "Hands-on POC<br>Playbook",
                "A local end-to-end lab, 12 progressively harder POCs, an 8-week roadmap, documentation templates and the master prompt to build a GitHub portfolio.",
                ["SQL Server", "Python ETL", "Power BI Desktop", "Service + gateway", "RLS", "GitHub .pbip"],
                "Hands-on learning portfolio · <b>Edition: December 2026</b>")
    return page("POC Playbook", "Power BI Developer Guide · Hands-on Playbook", cov, "".join(body))
