from common import *

# ---------------------------------------------------------------- diagrams
def arch_svg():
    X0, W = 175, 760
    lanes = [
        ("1", "SOURCES", 20, 92, "#e8eef7", "#5d7299",
         [("ERP / SAP", "finance, orders"), ("CRM", "customers, leads"), ("Excel / CSV", "manual files"),
          ("APIs / SaaS", "web, apps"), ("OLTP DBs", "operational")]),
        ("2", "INGEST + ETL", 150, 92, "#e3f4f0", "#2a9d8f",
         [("Azure Data Factory", "pipelines, copy activity"), ("Transform", "data flows / SQL / Databricks"),
          ("Orchestrate", "triggers, schedules, alerts")]),
        ("3", "STORE", 280, 92, "#e9f1fb", "#2f6fb0",
         [("Raw / Bronze", "as-is landing"), ("Clean / Silver", "validated, typed"),
          ("Curated / Gold", "business rules"), ("Data Warehouse", "star schema + views")]),
        ("4", "PBI DESKTOP", 440, 92, "#fff6d6", "#c08f00",
         [("Get Data", "Import / DirectQuery"), ("Power Query", "shape, clean"), ("Data Model", "star schema"),
          ("DAX", "measures, KPIs"), ("Report", "visuals, pages")]),
        ("5", "PBI SERVICE", 570, 92, "#fde9cc", "#d27300",
         [("Workspaces", "Dev / Test / Prod"), ("Semantic Model", "shared dataset"), ("Gateway", "scheduled refresh"),
          ("Security", "RLS / roles"), ("Pipelines", "deploy + CI/CD")]),
        ("6", "CONSUME", 700, 92, "#f1e8fb", "#7b4fc4",
         [("Apps", "curated bundle"), ("Dashboards", "pinned KPIs"), ("Teams / SP", "embedded"),
          ("Email subs", "PDF / image"), ("Mobile", "on the go"), ("Excel", "Analyze in Excel")]),
        ("7", "BUSINESS", 830, 92, "#e6f5e8", "#3c8d4a",
         [("CXO / Leadership", "KPIs, strategy"), ("Managers", "targets, operations"),
          ("Analysts", "self-service"), ("Decisions", "act + new asks")]),
    ]
    s = [f'<svg viewBox="0 0 1000 1010" width="100%" xmlns="http://www.w3.org/2000/svg">{SVG_DEFS}']
    # your-scope highlight
    s.append('<rect x="168" y="420" width="775" height="385" rx="14" fill="#fffbea" stroke="#F2C811" stroke-width="2.5" stroke-dasharray="9 6"/>')
    s.append(f'<rect x="760" y="408" width="170" height="26" rx="13" fill="#F2C811"/>'
             f'<text x="845" y="426" text-anchor="middle" font-size="13" font-weight="700" fill="#0f3d6e" {FONT}>YOUR SCOPE</text>')
    for num, label, y, h, fill, stroke, boxes in lanes:
        s.append(f'<rect x="10" y="{y}" width="150" height="{h}" rx="9" fill="{stroke}"/>')
        s.append(f'<text x="85" y="{y+h/2-6}" text-anchor="middle" font-size="22" font-weight="800" fill="#fff" opacity=".55" {FONT}>{num}</text>')
        s.append(f'<text x="85" y="{y+h/2+16}" text-anchor="middle" font-size="13" font-weight="700" fill="#fff" {FONT}>{label}</text>')
        n = len(boxes); gap = 12; bw = (W - (n - 1) * gap) / n
        for i, (t, sub) in enumerate(boxes):
            ts = 14 if n <= 5 else 13
            s.append(svg_box(X0 + i * (bw + gap), y, bw, h, t, sub, fill, stroke, ts=ts, ss=11))
    arrows = [(112, 150, "extract"), (242, 280, "load"), (372, 440, "connect to curated views"),
              (532, 570, "publish"), (662, 700, "share"), (792, 830, "insights")]
    for y1, y2, lab in arrows:
        s.append(svg_arrow(555, y1 + 3, 555, y2 - 4, label=lab, lx=566, ly=(y1 + y2) / 2 + 5))
    # hand-off line
    s.append('<line x1="10" y1="396" x2="160" y2="396" stroke="#9aa6b8" stroke-width="1.5" stroke-dasharray="5 4"/>')
    s.append(f'<text x="12" y="389" font-size="11" fill="#5b6675" {FONT}>↑ Data Engineering</text>')
    s.append(f'<text x="12" y="413" font-size="11" font-weight="700" fill="#b07d00" {FONT}>↓ BI Development</text>')
    # governance band
    s.append('<rect x="950" y="20" width="40" height="902" rx="9" fill="#9b1c31"/>')
    s.append(f'<text transform="translate(976,471) rotate(-90)" text-anchor="middle" font-size="13" font-weight="700" fill="#fff" {FONT}>GOVERNANCE + SECURITY · Entra ID · RLS/OLS · labels · audit</text>')
    # feedback loop
    s.append('<path d="M 175 940 C 120 975, 40 975, 30 940" fill="none" stroke="#3c8d4a" stroke-width="2" stroke-dasharray="6 5"/>')
    s.append(f'<text x="190" y="968" font-size="13" fill="#3c8d4a" font-weight="600" {FONT}>↺ Feedback loop: new questions and changed KPIs go back to the BI developer as new requirements</text>')
    s.append('</svg>')
    return "".join(s)


def lifecycle_svg():
    steps = [("1", "Requirements", "KPIs, audience, grain"), ("2", "Data discovery", "find tables, validate"),
             ("3", "Wireframe", "layout mock-up, sign-off"), ("4", "Model + DAX", "star schema, measures"),
             ("5", "Build report", "visuals, UX, drill"), ("6", "UAT", "reconcile numbers"),
             ("7", "Deploy + secure", "RLS, app, refresh"), ("8", "Support", "monitor, enhance")]
    cols = ["#1f6fb2", "#1f6fb2", "#2a9d8f", "#2a9d8f", "#c08f00", "#c08f00", "#9b1c31", "#3c8d4a"]
    s = [f'<svg viewBox="0 0 1000 230" width="100%" xmlns="http://www.w3.org/2000/svg">']
    w, h = 240, 92
    for i, (n, t, sub) in enumerate(steps):
        r, c = divmod(i, 4)
        x, y = 8 + c * 246, 12 + r * 110
        pts = f"{x},{y} {x+w-22},{y} {x+w},{y+h/2} {x+w-22},{y+h} {x},{y+h} {x+22},{y+h/2}"
        s.append(f'<polygon points="{pts}" fill="{cols[i]}"/>')
        s.append(f'<text x="{x+w/2+4}" y="{y+40}" text-anchor="middle" font-size="16" font-weight="700" fill="#fff" {FONT}>{n}. {t}</text>')
        s.append(f'<text x="{x+w/2+4}" y="{y+62}" text-anchor="middle" font-size="12" fill="#eef4fb" {FONT}>{sub}</text>')
    s.append('</svg>')
    return "".join(s)


def local_svg():
    s = [f'<svg viewBox="0 0 1000 330" width="100%" xmlns="http://www.w3.org/2000/svg">{SVG_DEFS}']
    boxes = [("Raw files", "data/raw/*.csv", "#e8eef7", "#5d7299"),
             ("Python ETL", "etl/load_*.py", "#e3f4f0", "#2a9d8f"),
             ("SQL Server", "stg → dw → rpt", "#e9f1fb", "#2f6fb0"),
             ("PBI Desktop", "model + report (.pbip)", "#fff6d6", "#c08f00"),
             ("PBI Service", "workspace + app", "#fde9cc", "#d27300")]
    w, gap = 160, 46
    for i, (t, sub, f, st) in enumerate(boxes):
        x = 8 + i * (w + gap)
        s.append(svg_box(x, 40, w, 110, t, sub, f, st, ts=16, ss=12))
        if i < 4:
            lab = ["extract", "load", "Import", "publish"][i]
            s.append(svg_arrow(x + w + 2, 95, x + w + gap - 3, 95))
            s.append(f'<text x="{x+w+gap/2}" y="80" text-anchor="middle" font-size="11" font-style="italic" fill="#5b6675" {FONT}>{lab}</text>')
    s.append(f'<text x="912" y="175" text-anchor="middle" font-size="11.5" fill="#d27300" {FONT}>needs on-prem gateway</text>')
    s.append(f'<text x="912" y="191" text-anchor="middle" font-size="11.5" fill="#d27300" {FONT}>for local SQL refresh</text>')
    s.append(svg_box(300, 235, 400, 75, "GitHub repository", "etl/ · sql/ · powerbi/*.pbip · docs/ · screenshots/", "#f2f4f7", "#1b2430", ts=16, ss=12))
    for x in (88, 294, 500, 706):
        s.append(f'<line x1="{x}" y1="152" x2="{min(max(x, 330), 670)}" y2="233" stroke="#1b2430" stroke-width="1.4" stroke-dasharray="5 4"/>')
    s.append(f'<text x="20" y="22" font-size="12.5" font-weight="700" fill="#0f3d6e" {FONT}>Everything runs on your Windows laptop. The Power BI Service step is optional (trial / free account).</text>')
    s.append('</svg>')
    return "".join(s)


# ---------------------------------------------------------------- content
def build():
    body = []
    body.append(sec("", "Contents", """<div class="toc">
<div><span>01</span>Raw data to business decisions: the big picture</div>
<div><span>02</span>Stage-by-stage walkthrough</div>
<div><span>03</span>How Power BI gets data from the database</div>
<div><span>04</span>How business clients consume the output</div>
<div><span>05</span>Delivery lifecycle of a dashboard request</div>
<div><span>06</span>Role clarity: what a Power BI developer owns</div>
<div><span>07</span>What this role creates: value, demand and pay</div>
<div><span>08</span>Skill match and gap analysis</div>
<div><span>09</span>Local end-to-end setup and GitHub structure</div>
<div><span>10</span>Glossary</div></div>""" + callout("tip", "How to use this guide set",
        ul(["<b>Doc 1 (this one)</b>: understand the flow, the role and where you fit.",
            "<b>Doc 2: Interview Q&amp;A</b>: theory, scenario, negative-case and security questions with answers.",
            "<b>Doc 3: Hands-on POC Playbook</b>: local setup, 12 POCs, an 8-week plan, templates and the copy-friendly master prompt."]))).replace('<span class="num"></span>', ''))

    body.append(sec("01", "Raw data to business decisions: the big picture",
        '<p class="lead">Data is created in business systems. Data engineering moves it, cleans it and stores it in a warehouse. '
        'The <b>Power BI developer</b> connects to that curated data, turns it into a trustworthy model with KPIs, designs reports around a business requirement, '
        'then publishes and secures them so business users can make decisions.</p>'
        + figure(arch_svg(), "Figure 1: End-to-end architecture. Layers 4–6 (yellow dashed frame) are the Power BI developer's core scope. Governance applies to every layer.")
        + callout("ok", "One-line summary",
                  "<p><b>Sources → ETL (ADF) → Warehouse (curated views) → Power BI Desktop (Power Query + model + DAX + visuals) → Power BI Service (publish, refresh, security) → Apps, Teams, email and mobile → business decisions → new requirements.</b></p>"), brk=True))

    body.append(sec("02", "Stage-by-stage walkthrough", tbl(
        ["#", "Stage", "What happens", "Typical owner", "Tools", "Output"],
        [["1", "<b>Sources</b>", "Business transactions are recorded: orders, invoices, customers, HR events.", "App / business teams", "SAP, Salesforce, Dynamics, Excel, APIs", "Raw operational data"],
         ["2", "<b>Ingest + ETL</b>", "Data is extracted on a schedule, copied to the lake, then cleaned, de-duplicated and conformed.", "Data engineer", "ADF, SSIS, Databricks, Fabric pipelines", "Pipelines + logs"],
         ["3", "<b>Store</b>", "Layered storage (raw → clean → curated). The warehouse holds facts and dimensions plus reporting views.", "Data engineer (+ BI dev input)", "ADLS, Azure SQL, Synapse, Fabric Warehouse, SQL Server", "Star schema, <code>rpt</code> views"],
         ["4", "<b>PBI Desktop</b>", "Connect to views, shape with Power Query, build relationships, write DAX measures, design pages.", "<b>Power BI developer</b>", "Power BI Desktop, DAX Studio, Tabular Editor", ".pbix / .pbip"],
         ["5", "<b>PBI Service</b>", "Publish to a workspace, configure the gateway and scheduled refresh, apply RLS, promote Dev → Test → Prod.", "<b>Power BI developer</b> (+ admin)", "Power BI Service, gateway, deployment pipelines", "Live semantic model + reports"],
         ["6", "<b>Consume</b>", "Share through an App, Teams tab, email subscription, mobile, Excel or embedding.", "<b>Power BI developer</b>", "Apps, subscriptions, alerts", "Accessible insights"],
         ["7", "<b>Business</b>", "Leaders and managers act on KPIs, then come back with new questions.", "Business stakeholders", "-", "Decisions + new requirements"]])
        + callout("tip", "The hand-off contract",
                  "<p>The cleanest setup is for data engineering to expose <b>reporting views</b> (for example <code>rpt.vw_FactSales</code>, <code>rpt.vw_DimCustomer</code>) "
                  "with business-friendly column names. Power BI connects only to those views. If tables change underneath, the view keeps reports from breaking.</p>")))

    body.append(sec("03", "How Power BI gets data from the database", tbl(
        ["Mode", "How it works", "Pros", "Cons", "Use when"],
        [["<b>Import</b> (default)", "Data is copied into the in-memory VertiPaq engine and refreshed on a schedule.", "Fastest visuals, full DAX + Power Query", "Data only as fresh as the last refresh; model size limits (1 GB per model on Pro)", "Most reports. Start here."],
         ["<b>DirectQuery</b>", "Each visual sends SQL to the source at view time.", "Near-real-time, no size limit in PBI", "Slower, load on DB, some DAX/M limits, 1M-row intermediate limit", "Huge or real-time data, or security must stay in the DB"],
         ["<b>Composite</b>", "Mix of Import and DirectQuery tables (dual storage, aggregations).", "Speed for summaries, detail on demand", "More design complexity", "Large facts with summary-level dashboards"],
         ["<b>Live connection</b>", "Report connects to an existing published semantic model or SSAS.", "One model reused by many reports", "Cannot change the model in the report", "Enterprise shared models (\"golden dataset\")"],
         ["<b>Direct Lake</b> (Fabric)", "Reads Delta/Parquet files in OneLake directly.", "Import-like speed without a scheduled copy", "Requires Microsoft Fabric capacity", "Fabric lakehouse/warehouse projects"]])
        + "<h3>Recommended connection pattern (what interviewers expect)</h3>"
        + ul(["Connect with a <b>read-only SQL login</b> or Entra ID account (least privilege), granted <code>SELECT</code> on the <code>rpt</code> schema only.",
              "Use <b>Power Query parameters</b> for <code>ServerName</code> and <code>DatabaseName</code> so Dev, Test and Prod can be switched without editing queries.",
              "Prefer <b>views over raw tables</b>. Keep transformations that <b>fold</b> (run in SQL) and push heavy logic upstream to SQL or ETL.",
              "Bring only needed columns and rows. Integer keys, no free-text blobs, split date and time.",
              "Use <b>Import + incremental refresh</b> for large facts. Use DirectQuery only for a clear real-time need."])))

    body.append(sec("04", "How business clients consume the output", tbl(
        ["Channel", "What the user gets", "Best for"],
        [["<b>Power BI App</b>", "A packaged, read-only set of reports and dashboards with navigation and audiences", "Main delivery method to business users"],
         ["<b>Dashboard</b>", "A single page of pinned tiles from several reports; supports data alerts", "Executives' at-a-glance KPIs"],
         ["<b>Microsoft Teams / SharePoint</b>", "Report embedded as a tab or web part", "Teams that work inside Teams"],
         ["<b>Email subscriptions</b>", "Scheduled snapshot (image/PDF) with a link", "Daily or weekly status emails"],
         ["<b>Data alerts</b>", "Notification when a KPI crosses a threshold", "Operations and exceptions"],
         ["<b>Mobile app</b>", "Phone-optimized layout", "Field sales, leadership on the move"],
         ["<b>Analyze in Excel</b>", "Pivot tables connected live to the semantic model", "Finance and analysts who live in Excel"],
         ["<b>Paginated reports</b>", "Pixel-perfect, printable, multi-page (invoices, statements)", "Operational and regulatory reports"],
         ["<b>Embedded</b>", "Reports inside an internal portal or a customer-facing app", "Partners and external customers"]])
        + callout("warn", "Licensing in one paragraph",
                  "<p>Authors need <b>Pro</b> (or Premium Per User) to publish and share. Viewers also need Pro/PPU, <b>unless</b> the workspace runs on Premium or <b>Fabric capacity F64 or higher</b>, where free users can view. "
                  "Deployment pipelines, larger models and 48 refreshes/day need Premium, PPU or Fabric capacity. Pro allows 8 scheduled refreshes/day.</p>"), brk=True))

    body.append(sec("05", "Delivery lifecycle of a dashboard request",
        figure(lifecycle_svg(), "Figure 2: How one business request becomes a production dashboard")
        + tbl(["Step", "Key questions / activities", "Artifact you produce"],
              [["1. Requirements", "Who is the audience? Which decisions? Which KPIs, with exact definitions? What grain, filters, refresh frequency, security and devices?", "Requirement doc + KPI dictionary"],
               ["2. Data discovery", "Which views/tables hold the data? Are keys clean? Do totals reconcile with the source system?", "Source-to-report mapping, data-quality notes"],
               ["3. Wireframe", "Sketch pages: KPI cards on top, trends, breakdowns, detail. Get sign-off before building.", "Wireframe (PowerPoint / Figma / paper)"],
               ["4. Model + DAX", "Star schema, date table, relationships, base and time-intelligence measures.", "Semantic model + measure catalogue"],
               ["5. Build report", "Visuals, slicers, drill-through, tooltips, bookmarks, theme, mobile layout.", "Report pages"],
               ["6. UAT", "Business users test; numbers reconciled against source; feedback fixed.", "UAT checklist + sign-off"],
               ["7. Deploy + secure", "Publish, gateway, scheduled refresh, RLS roles, App audience, Dev → Test → Prod.", "Production app + runbook"],
               ["8. Support", "Monitor refresh failures, usage metrics, performance; handle enhancements.", "Change log, support tickets"]])))

    body.append(sec("06", "Role clarity: what a Power BI developer owns",
        callout("ok", "Role statement",
                "<p><b>A Power BI developer turns curated warehouse data into secure, fast, reliable and easy-to-read reports that answer specific business questions.</b> "
                "You sit between data engineering (upstream) and the business (downstream). You translate business language into data models and DAX, and data back into business insight.</p>")
        + cards([
            ("You own", ul(["Requirement → KPI translation", "Power Query and connections", "Star-schema semantic model", "DAX measures", "Report design and UX",
                            "Publishing, refresh, RLS", "Report performance", "Documentation"]), "#1e7b46"),
            ("You contribute to", ul(["Reporting views in SQL", "Data-quality rules", "Naming / KPI standards", "ETL timing (refresh after load)", "Workspace governance", "User training"]), "#c08f00"),
            ("You usually do not own", ul(["Building ADF pipelines", "Source-system fixes", "Data lake architecture", "Tenant admin settings", "Licensing purchases", "Defining business strategy"]), "#9b1c31")])
        + "<h3>RACI: who does what</h3>"
        + tbl(["Activity", "Business user", "Business analyst", "Data engineer", "<b>Power BI developer</b>", "PBI admin"],
              [["Define requirement / KPI", "A", "R", "I", "C", "-"],
               ["Build ETL pipelines", "-", "I", "R/A", "C", "-"],
               ["Create reporting views", "-", "I", "R", "C (often R)", "-"],
               ["Semantic model + DAX", "-", "C", "C", "<b>R/A</b>", "-"],
               ["Report design", "C", "C", "-", "<b>R/A</b>", "-"],
               ["Gateway + refresh", "-", "-", "C", "<b>R</b>", "A"],
               ["RLS / access", "A (who sees what)", "C", "-", "<b>R</b>", "C"],
               ["UAT sign-off", "<b>A</b>", "R", "-", "C", "-"],
               ["Tenant settings", "-", "-", "-", "C", "<b>R/A</b>"]])
        + '<p class="small muted">R = Responsible, A = Accountable, C = Consulted, I = Informed</p>'
        + "<h3>A typical day</h3>"
        + ul(["Morning: check overnight refresh status and fix failures (gateway, credentials, schema changes).",
              "Stand-up: update on stories such as \"Sales by region dashboard\" or \"Add YoY margin KPI\".",
              "Build: write SQL to validate data, add measures, design visuals, optimize slow pages.",
              "Stakeholder call: demo a wireframe or UAT build and clarify a KPI definition (for example, \"Is revenue net of returns?\").",
              "Release: publish to Test, run the reconciliation checklist, promote to Prod, update the App and release notes."]), brk=True))

    body.append(sec("07", "What this role creates: value, demand and pay",
        "<h3>Business value you create</h3>"
        + cards([
            ("Single version of truth", "<p>One certified model replaces dozens of conflicting Excel files, so everyone sees the same numbers.</p>", "#1f6fb2"),
            ("Time saved", "<p>Manual monthly reporting that took days becomes an automatic daily refresh. Analysts move from preparing data to analyzing it.</p>", "#2a9d8f"),
            ("Faster decisions", "<p>Managers see yesterday's sales, stock-outs or attrition today and act sooner, which is direct revenue or cost impact.</p>", "#c08f00"),
            ("Self-service", "<p>A good semantic model lets analysts answer their own questions in Excel or new reports without new tickets.</p>", "#7b4fc4"),
            ("Governance and trust", "<p>RLS, certified datasets and documented KPIs reduce data leaks and disputes over the numbers.</p>", "#9b1c31"),
            ("Visibility", "<p>Executives use your dashboards in meetings, so the role is highly visible.</p>", "#1e7b46")])
        + "<h3>Market demand</h3>"
        + ul(["Power BI is among the most widely used enterprise BI tools, so demand comes from IT services, product companies, consulting, BFSI, retail, healthcare and manufacturing.",
              "Microsoft Fabric is pulling Power BI developers toward <b>analytics engineering</b> (lakehouse + semantic models), so ADF/Fabric knowledge is an advantage.",
              "Common job titles: Power BI Developer, BI Developer, Data Visualization Engineer, Reporting Analyst, BI Consultant, Analytics Engineer."])
        + "<h3>Indicative salary bands</h3>"
        + tbl(["Experience", "India (₹ LPA, indicative)", "US (USD/yr, indicative)", "Typical title"],
              [["0–2 yrs", "3 – 6", "60k – 80k", "Junior BI / Reporting Analyst"],
               ["2–5 yrs", "6 – 12", "80k – 110k", "Power BI Developer"],
               ["5–8 yrs", "12 – 20", "105k – 135k", "Senior Power BI / BI Developer"],
               ["8+ yrs", "20 – 35+", "130k – 165k+", "BI Lead / BI Architect / Analytics Engineer"]])
        + callout("warn", "These numbers are only a guide",
                  "<p>Salaries vary widely by city, company type (product vs services), domain and skill depth (DAX, modeling, Fabric, Azure). "
                  "Check current listings on Naukri, LinkedIn, Glassdoor or AmbitionBox before negotiating. The levers that raise pay most are <b>strong data modeling + DAX</b>, <b>Azure/Fabric end-to-end skills</b>, <b>PL-300 / DP-600 certification</b> and a <b>public GitHub portfolio</b>.</p>")
        + "<h3>Career path</h3>"
        + "<p><b>Reporting Analyst → Power BI Developer → Senior BI Developer → BI Lead / Architect</b>, or a branch into <b>Analytics Engineer / Fabric Data Engineer</b>. Your ADF background makes the second branch easier.</p>", brk=True))

    body.append(sec("08", "Skill match and gap analysis",
        tbl(["Skill", "Needed level", "Your current level", "Gap", "How to close it"],
            [["ADF / ETL concepts", "Understand pipelines and timing", "Basic ✔", "<b style='color:#1e7b46'>Low</b>", "Enough. Learn to trigger a dataset refresh after a pipeline run."],
             ["SQL (joins, CTEs, window functions, views)", "Strong", "Unknown", "<b style='color:#b54708'>Medium–High</b>", "Write <code>rpt</code> views and reconciliation queries for every POC."],
             ["Data modeling (star schema)", "Strong", "To build", "<b style='color:#9b1c31'>High</b>", "POC 3. Practise fact/dim grain, date table, role-playing dimensions."],
             ["Power Query (M)", "Good", "To build", "<b style='color:#b54708'>Medium</b>", "POC 2. Learn query folding and parameters."],
             ["DAX", "Strong", "To build", "<b style='color:#9b1c31'>High</b>", "POC 4 + 11. CALCULATE, filter context, time intelligence."],
             ["Visualization / UX", "Good", "To build", "<b style='color:#b54708'>Medium</b>", "POC 5. Requirement-driven pages and wireframes."],
             ["Power BI Service, gateway, RLS", "Good", "To build", "<b style='color:#b54708'>Medium</b>", "POCs 7, 8. Use a free trial tenant."],
             ["Performance tuning", "Good (for mid-level)", "To build", "<b style='color:#b54708'>Medium</b>", "POC 9. DAX Studio, VertiPaq Analyzer."],
             ["Git + documentation", "Good", "To build", "<b style='color:#1e7b46'>Low</b>", "Save as .pbip, write a README per POC."],
             ["Stakeholder communication", "Strong", "-", "-", "Practise explaining KPIs in plain language (Doc 2, scenarios)."]])
        + callout("ok", "Verdict",
                  "<p><b>Good fit.</b> The role is mainly downstream of ETL, so basic ADF is enough. Knowing it helps you understand refresh timing and data lineage, which many Power BI developers lack. "
                  "Your main effort should go to <b>SQL → star-schema modeling → DAX</b>, in that order. Interviews mostly test these three. The PL-300 certification is a structured way to prove the skills.</p>")))

    tree = r"""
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
"""
    body.append(sec("09", "Local end-to-end setup and GitHub structure",
        figure(local_svg(), "Figure 3: Local lab that mirrors the enterprise flow on one laptop")
        + tbl(["Layer", "Enterprise tool", "Local equivalent (free)"],
              [["Sources", "SAP / CRM", "CSV files from a Python data generator"],
               ["Ingest + ETL", "Azure Data Factory", "Python (pandas + SQLAlchemy). Optional: an ADF free account for one demo pipeline"],
               ["Warehouse", "Azure SQL / Synapse / Fabric", "SQL Server 2022 Developer Edition (or Express) + SSMS"],
               ["BI authoring", "Power BI Desktop", "Power BI Desktop (free, Windows)"],
               ["Publish / share", "Power BI Service", "Power BI Service trial (needs a work/school account) + on-premises data gateway"],
               ["Quality tools", "DAX Studio, Tabular Editor", "DAX Studio (free), Tabular Editor 2 (free)"],
               ["Version control", "Azure DevOps / GitHub", "Git + GitHub, Power BI Project (.pbip) format"]])
        + "<h3>Recommended repository layout</h3>" + code(tree, light=True)
        + callout("tip", "Why .pbip?", "<p>A <code>.pbix</code> is a binary zip, so GitHub cannot show what changed. <b>File → Save as → Power BI Project (.pbip)</b> stores the report and model as text (JSON + TMDL), "
                  "so every measure and visual change appears as a readable diff. Commit the <code>.pbip</code> folders and screenshots.</p>"), brk=True))

    body.append(sec("10", "Glossary", tbl(["Term", "Meaning"], [
        ["ETL / ELT", "Extract-Transform-Load (transform before loading) / Extract-Load-Transform (transform inside the warehouse)."],
        ["Bronze / Silver / Gold", "Medallion layers: raw → cleaned → business-ready."],
        ["Fact table", "Numeric events at a defined grain (one row per order line): SalesAmount, Qty."],
        ["Dimension", "Descriptive context: Customer, Product, Date, Region."],
        ["Grain", "What one row in a fact table represents. Always define it first."],
        ["Star schema", "Fact in the centre, dimensions around it, one-to-many relationships. Best practice for Power BI."],
        ["Semantic model", "The published Power BI model (tables, relationships, measures, security); formerly called \"dataset\"."],
        ["Power Query / M", "The data-shaping layer and its language."],
        ["DAX", "Data Analysis Expressions, the formula language for measures and calculated columns."],
        ["Query folding", "Power Query translating your steps into native SQL so the database does the work."],
        ["VertiPaq", "Power BI's in-memory columnar compression engine (Import mode)."],
        ["Gateway", "Bridge software that lets the cloud service reach on-premises data for refresh or DirectQuery."],
        ["RLS / OLS", "Row-Level / Object-Level Security: restrict rows, or whole tables/columns, per user role."],
        ["Workspace / App", "Collaboration container for content / read-only package published to business users."],
        ["Deployment pipeline", "Dev → Test → Prod promotion of Power BI content."],
        ["Fabric", "Microsoft's unified analytics platform (OneLake, pipelines, warehouse, Power BI)."]])))

    cov = cover("Power BI Developer Guide · Document 1 of 3",
                "Architecture, Data Flow<br>&amp; Role Clarity",
                "From raw data to business decisions: where the Power BI developer fits, what the role owns, the value it creates, and how to rebuild the full flow on your laptop.",
                ["End-to-end architecture", "Import vs DirectQuery", "Consumption channels", "RACI", "Career &amp; pay", "Local lab"],
                "Hands-on learning portfolio · <b>Edition: December 2026</b>")
    return page("Architecture and Role", "Power BI Developer Guide · Architecture & Role", cov, "".join(body))
