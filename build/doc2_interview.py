from common import *

TAGS = {"T": "Theory", "S": "Scenario", "N": "Negative", "X": "Security"}

# (section title, [(tag, question, answer_html), ...])
QA = [
("Fundamentals &amp; architecture", [
("T", "What are the main components of the Power BI ecosystem?",
 ul(["<b>Power BI Desktop</b>: free Windows authoring tool (Power Query, model, DAX, report).",
     "<b>Power BI Service</b> (app.powerbi.com): publish, share, refresh, secure, collaborate.",
     "<b>Mobile apps</b>: phone/tablet consumption.",
     "<b>On-premises data gateway</b>: lets the cloud refresh or query on-prem sources.",
     "<b>Report Builder / paginated reports</b>: pixel-perfect printable reports.",
     "<b>Power BI Report Server</b>: on-premises hosting option. Power BI is also the reporting layer of <b>Microsoft Fabric</b>."])),
("T", "Explain the end-to-end flow from raw data to a business user.",
 "<p>Sources (ERP, CRM, files) → ingestion/ETL (ADF) into a lake → cleaned and curated into a warehouse star schema → reporting views → Power BI connects (Import/DirectQuery) → Power Query shaping → semantic model + DAX → report → "
 "published to a workspace → gateway + scheduled refresh → RLS → shared via App/Teams/subscriptions → users decide and raise new requirements.</p>"),
("T", "Difference between a report, a dashboard, a semantic model and an app?",
 tbl(["Item", "What it is"], [["Semantic model", "Data + relationships + measures + security (formerly \"dataset\")"],
     ["Report", "Multi-page interactive visuals built on one semantic model"],
     ["Dashboard", "Single canvas (Service only) of tiles pinned from one or more reports; supports alerts"],
     ["App", "Packaged, read-only bundle of reports/dashboards from a workspace for end users"]])),
("T", "How does the role of a Power BI developer differ from a data engineer and a data analyst?",
 "<p><b>Data engineer</b>: moves and transforms data (pipelines, lake, warehouse). <b>Power BI developer</b>: builds semantic models, DAX, reports, security and deployment. "
 "<b>Data analyst</b>: uses reports and data to answer business questions. In smaller teams the BI developer also writes SQL views and does analysis.</p>"),
("T", "Explain Power BI licensing at a high level.",
 ul(["<b>Free</b>: author in Desktop or My workspace; cannot share.",
     "<b>Pro</b>: publish, share, collaborate; 1 GB per model; 8 scheduled refreshes/day.",
     "<b>Premium Per User (PPU)</b>: Premium features (larger models, 48 refreshes/day, deployment pipelines), but every viewer also needs PPU.",
     "<b>Capacity (Premium / Fabric F-SKU)</b>: dedicated compute. On F64 and above, free-licensed users can view content."])),
("T", "What is Microsoft Fabric and how does it affect a Power BI developer?",
 "<p>Fabric is a SaaS analytics platform that unifies data engineering (pipelines, notebooks), the lakehouse/warehouse (OneLake) and Power BI. "
 "For BI developers it adds <b>Direct Lake</b> mode, Git integration for workspaces and Dataflows Gen2, so the role is moving toward analytics engineering.</p>"),
]),
("Data connectivity &amp; Power Query", [
("T", "Compare Import, DirectQuery, Live connection, Composite and Direct Lake.",
 tbl(["Mode", "Key point"], [["Import", "Copy into VertiPaq; fastest; refreshed on a schedule; size-limited"],
     ["DirectQuery", "Query source on every interaction; fresh; slower; DB load; 1M-row intermediate result limit"],
     ["Live connection", "Connect to an existing published model or SSAS; no local modeling"],
     ["Composite", "Mix Import + DirectQuery (Dual storage, aggregations)"],
     ["Direct Lake", "Fabric only; reads Delta tables in OneLake directly with near-Import speed"]])),
("T", "Why connect Power BI to SQL views instead of base tables?",
 ul(["A <b>stable contract</b>: table changes do not break reports.",
     "Business-friendly column names and pre-applied filters (only active records, last 3 years).",
     "Security: grant <code>SELECT</code> on the <code>rpt</code> schema only.",
     "Business logic is centralized and reused by other tools, and keeps folding simple."])),
("T", "What is query folding and why does it matter?",
 "<p>Query folding means Power Query converts your steps into a single native SQL query so the <b>database</b> filters and aggregates instead of the Power BI engine. "
 "It is faster, uses less memory, and is <b>required for incremental refresh</b>. Check it by right-clicking a step → <i>View Native Query</i> (or the folding indicators). "
 "Steps that often break folding: adding an index column, some custom M functions, merging sources from different systems, <code>Table.Buffer</code>. Put folding steps first.</p>"),
("T", "Merge vs Append in Power Query?",
 "<p><b>Merge</b> = join (adds columns from another table on a key; like SQL JOIN). <b>Append</b> = union (stacks rows of tables with the same structure; like SQL UNION ALL).</p>"),
("T", "How do you use parameters in Power Query?",
 "<p>Create parameters such as <code>pServer</code> and <code>pDatabase</code> and reference them in <code>Sql.Database(pServer, pDatabase)</code>. You can then switch Dev/Test/Prod in the Service (dataset settings or deployment rules) without editing code. "
 "Incremental refresh also depends on two reserved datetime parameters, <code>RangeStart</code> and <code>RangeEnd</code>.</p>"),
("N", "You see \"Formula.Firewall: Query references other queries or steps…\". What is it and how do you fix it?",
 "<p>It is the <b>data privacy firewall</b>. Power Query blocks combining sources with different privacy levels in one query, to prevent data leaking from one source into another (for example, sending private values to a web API). "
 "Fix: set correct privacy levels (Organizational for internal sources), restructure into separate staging queries that are then combined, or, in Desktop only and when you understand the risk, ignore privacy levels. Never ignore them for sensitive data.</p>"),
("N", "Refresh fails with \"The column 'CustName' of the table wasn't found\". What happened and how do you prevent it?",
 "<p>Upstream renamed or dropped a column, and a hard-coded step (often <i>Changed Type</i> or <i>Renamed Columns</i>) refers to it. Fix the step to the new name, then validate visuals and measures. "
 "Prevent it with reporting <b>views as a contract</b>, a schema change process with data engineering, removing the automatic \"Changed Type\" over all columns, and <code>Table.SelectColumns(..., MissingField.UseNull)</code> where appropriate.</p>"),
]),
("Data modeling", [
("T", "Star schema vs snowflake: why is star preferred in Power BI?",
 "<p>A star schema has one fact table surrounded by <b>denormalized</b> dimensions with single 1-to-many relationships. Filters propagate simply, DAX is easier, compression is better and visuals are faster. "
 "A snowflake normalizes dimensions into chains (Product → Subcategory → Category), which adds relationships and complexity. Flatten them in SQL or Power Query.</p>"),
("T", "What is grain and what types of fact tables exist?",
 "<p><b>Grain</b> = what one fact row represents (one row per order line per day). Define it first. Types: <b>transaction</b> (each event), <b>periodic snapshot</b> (stock level per day), <b>accumulating snapshot</b> (order pipeline with milestone dates). "
 "Facts can be additive (amount), semi-additive (balance, which cannot be summed across time) or non-additive (ratios, which must be computed as measures).</p>"),
("T", "Explain cardinality and cross-filter direction. Why avoid bidirectional filters?",
 "<p>Cardinality: one-to-many (ideal), one-to-one, many-to-many. Cross-filter direction: <b>single</b> (dimension filters fact) or <b>both</b>. "
 "Bidirectional filters can create <b>ambiguous paths</b>, unexpected results, slower queries and RLS leakage risks. Use them sparingly, or enable them inside a measure with <code>CROSSFILTER()</code> only where needed.</p>"),
("T", "What are active and inactive relationships? How do you handle role-playing dimensions?",
 "<p>Only one active relationship can exist between two tables. A fact with OrderDate and ShipDate both related to DimDate has one active and one inactive (dotted) relationship. Use the inactive one in a measure:</p>"
 + code("Sales by Ship Date =\nCALCULATE ( [Total Sales], USERELATIONSHIP ( FactSales[ShipDateKey], DimDate[DateKey] ) )")
 + "<p>Alternative: import the date dimension twice (Order Date, Ship Date) when users need to slice by both at once.</p>"),
("T", "Why do you need a dedicated date table?",
 ul(["Time-intelligence functions need a <b>continuous</b> date range with no gaps, marked as a date table.",
     "One shared calendar for all facts, with fiscal year, week, month-name sort order and holidays.",
     "Turn off <i>Auto date/time</i> (File → Options), which creates hidden date tables for each date column and bloats the model."])),
("T", "Calculated column vs measure?",
 tbl(["", "Calculated column", "Measure"], [["Computed", "At refresh, row by row", "At query time, in filter context"],
     ["Stored", "Yes (uses memory)", "No"], ["Use for", "Slicing / grouping / relationships", "Aggregations, KPIs, ratios"],
     ["Example", "Age band, Full name", "Total Sales, Margin %, YoY"]]) + "<p>Rule: if it aggregates, make it a measure. Prefer creating columns in SQL or Power Query over DAX calculated columns.</p>"),
("T", "How are slowly changing dimensions (SCD Type 2) handled in Power BI?",
 "<p>The warehouse keeps history rows with a <b>surrogate key</b>, ValidFrom/ValidTo and an IsCurrent flag. The fact stores the surrogate key that was valid at transaction time. "
 "Power BI relates on the surrogate key, so sales are shown against the attribute values at that time (for example, the customer's region then). Use the business key and IsCurrent when users want \"as is today\" views.</p>"),
("S", "Sales is at day/product grain but the budget is at month/category grain. How do you model Actual vs Budget?",
 "<p>Do not relate budget directly to the product-level dimension. Options: (1) relate Budget to <b>shared dimensions at its grain</b> (a Category dimension and DimDate on month-start date) and keep visuals at month/category level; "
 "(2) use <code>TREATAS</code> to apply filters virtually; (3) allocate the budget down to day/product in ETL if the business agrees on an allocation rule. Make Budget measures return BLANK below their grain with <code>ISINSCOPE</code>.</p>"),
("N", "A visual shows a \"(Blank)\" category with values. Why?",
 "<p>A <b>referential integrity</b> issue: fact rows have keys that do not exist in the dimension (late-arriving dimension, bad data, -1 keys). Power BI adds a virtual blank row. "
 "Fix it upstream with an \"Unknown\" member (key -1) in each dimension and correct the ETL lookups. Find the culprits with a left anti join in SQL.</p>"),
("N", "You get \"You can't create a relationship… column must have unique values\". What do you do?",
 "<p>The dimension key has <b>duplicates</b> (or blanks), often from duplicated source rows, trailing spaces, or SCD history keyed on the business key. Find them with "
 "<code>SELECT key, COUNT(*) … HAVING COUNT(*)&gt;1</code>, fix them in SQL or ETL or switch to the surrogate key. Do not paper over it with a many-to-many relationship.</p>"),
("N", "After adding a relationship, totals suddenly doubled. Why?",
 "<p>A <b>fan-out</b>: the join path is many-to-many or goes through a bridge or bidirectional relationship, so fact rows get matched multiple times, or a measure iterates a table that now has duplicates. "
 "Check grain, remove bidirectional filters, validate dimension uniqueness and reconcile with a SQL total.</p>"),
]),
("DAX", [
("T", "Explain row context, filter context and context transition.",
 "<p><b>Filter context</b>: filters from slicers, visual axes, page/report filters and CALCULATE that restrict which rows are visible. "
 "<b>Row context</b>: the \"current row\" during iteration (calculated columns, SUMX, FILTER). It does <b>not</b> filter by itself. "
 "<b>Context transition</b>: CALCULATE (and every measure reference) turns the current row context into an equivalent filter context.</p>"),
("T", "What does CALCULATE do?",
 "<p>It evaluates an expression in a <b>modified filter context</b>: it adds, overrides or removes filters, then evaluates. It is the most important DAX function.</p>"
 + code("West Sales = CALCULATE ( [Total Sales], DimRegion[Region] = \"West\" )\nSales All Regions = CALCULATE ( [Total Sales], REMOVEFILTERS ( DimRegion ) )")),
("T", "SUM vs SUMX: when do you need an iterator?",
 "<p><code>SUM</code> aggregates one column. <code>SUMX</code> iterates a table and evaluates an expression per row, which you need when the calculation is row-level (Qty × Price) or when totals must be the sum of per-group results.</p>"
 + code("Revenue = SUMX ( FactSales, FactSales[Qty] * FactSales[UnitPrice] )")),
("T", "ALL vs ALLEXCEPT vs ALLSELECTED vs REMOVEFILTERS?",
 ul(["<code>ALL(T or col)</code>: ignore all filters on that table/column (also a table function).",
     "<code>REMOVEFILTERS</code>: same as ALL but only as a CALCULATE modifier; clearer intent.",
     "<code>ALLEXCEPT(T, col)</code>: remove all filters on T except the listed columns.",
     "<code>ALLSELECTED</code>: remove filters from the visual but keep slicer/page selections. Used for \"% of visible total\"."])),
("T", "Write YTD, previous year and YoY % measures.",
 code("""Total Sales = SUM ( FactSales[SalesAmount] )
Sales YTD   = TOTALYTD ( [Total Sales], DimDate[Date] )        -- add "6/30" for a fiscal year ending June
Sales PY    = CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
Sales YoY % = DIVIDE ( [Total Sales] - [Sales PY], [Sales PY] )""") + "<p>These require a marked, continuous date table.</p>"),
("T", "Why use variables (VAR) in DAX?",
 "<p>Readability, evaluation once (performance), and easier debugging (return an intermediate VAR). A variable is evaluated in the context where it is <b>defined</b>, not where it is used.</p>"),
("T", "DIVIDE() vs the / operator?",
 "<p><code>DIVIDE(a, b, alt)</code> safely handles division by zero or blank and returns BLANK (or an alternate result). The <code>/</code> operator returns an error or infinity. Use DIVIDE for ratios.</p>"),
("T", "Boolean filter vs FILTER() vs KEEPFILTERS in CALCULATE?",
 "<p>A boolean filter <code>Product[Color]=\"Red\"</code> is shorthand for <code>FILTER(ALL(Product[Color]), …)</code>, so it <b>overrides</b> existing filters on that column. "
 "<code>KEEPFILTERS</code> intersects with the existing filter instead. Use <code>FILTER</code> over a table only when you need conditions across columns or measures, and filter columns rather than whole tables for performance.</p>"),
("S", "Show the Top 5 products by sales, respecting slicers.",
 code("""Product Rank = RANKX ( ALLSELECTED ( DimProduct[ProductName] ), [Total Sales], , DESC, DENSE )
Top5 Sales   = IF ( [Product Rank] <= 5, [Total Sales] )""") + "<p>Or use the visual-level <i>Top N</i> filter. For a \"Top 5 + Others\" layout, add a disconnected table holding the product names plus an \"Others\" row and a measure that switches on it.</p>"),
("S", "Write a running total measure.",
 code("""Running Total =
VAR MaxDate = MAX ( DimDate[Date] )
RETURN CALCULATE ( [Total Sales], DimDate[Date] <= MaxDate, REMOVEFILTERS ( DimDate ) )""")),
("N", "The measure total row does not equal the sum of the rows. Is it a bug?",
 "<p>No. The total is evaluated in its own filter context (all rows), not as a sum of the rows. For non-additive logic (thresholds, MAX, distinct counts, ratios) the results differ. If the business wants the sum of the row results:</p>"
 + code("Bonus (sum of rows) = SUMX ( VALUES ( DimEmployee[EmployeeKey] ), [Bonus] )")),
("T", "What are calculation groups and field parameters?",
 "<p><b>Calculation groups</b> apply reusable logic (YTD, PY, YoY) to any measure using <code>SELECTEDMEASURE()</code>, so you avoid writing 3 × N measures. You can create them in Desktop's model view or Tabular Editor. "
 "<b>Field parameters</b> let users switch the measure or dimension shown in a visual from a slicer.</p>"),
("T", "What are SELECTEDVALUE and HASONEVALUE used for?",
 "<p><code>SELECTEDVALUE(col, alt)</code> returns the value when exactly one is in context, otherwise the alternate. Use it for dynamic titles (<code>\"Sales for \" &amp; SELECTEDVALUE(DimRegion[Region], \"All regions\")</code>) and for what-if parameters.</p>"),
("N", "Time-intelligence measures return blank or wrong values. What do you check?",
 ul(["The date table is <b>marked as a date table</b> and is continuous (full years, no gaps).",
     "The relationship goes from DimDate to the fact on the right key, and is active.",
     "The visual uses DimDate columns, not the fact's date column or an auto date hierarchy.",
     "The date column has no time portion, and the fiscal year-end parameter is correct."])),
("N", "\"A circular dependency was detected\". Why?",
 "<p>Usually calculated columns in the same table reference each other through CALCULATE (context transition makes each depend on all columns), or a calculated table depends on a relationship that depends on it. "
 "Move logic to SQL/Power Query, use measures instead, or restrict dependencies with <code>ALLEXCEPT</code> or <code>REMOVEFILTERS</code>.</p>"),
]),
("Visualization &amp; requirements", [
("T", "How do you gather requirements for a new dashboard?",
 ul(["<b>Audience and decisions</b>: who uses it, and which decision does it support?",
     "<b>KPIs with exact definitions</b>: is revenue gross or net? Which date (order or invoice)? Are returns included?",
     "<b>Grain and history</b>: daily or monthly? How many years?",
     "<b>Slicers / filters, drill paths, comparisons</b>: vs target, vs last year.",
     "<b>Refresh frequency and latency</b>, <b>security</b> (who sees what), <b>devices</b> (mobile?), <b>export needs</b>.",
     "Then build a <b>wireframe</b> and get sign-off before development."])),
("T", "How do you choose the right visual?",
 tbl(["Question", "Visual"], [["Compare categories", "Bar/column (sorted)"], ["Trend over time", "Line / area"],
     ["Part of whole (few parts)", "Stacked bar, donut ≤ 5 slices"], ["Single KPI vs target", "Card, KPI visual, gauge (sparingly)"],
     ["Distribution", "Histogram, box plot"], ["Relationship", "Scatter"], ["Detail / lookup", "Table / matrix with conditional formatting"],
     ["Geography", "Filled/bubble map (only if location matters)"]]) + "<p>Avoid 3D charts, crowded pies and decoration that does not carry data.</p>"),
("T", "Drill-down vs drill-through vs report-page tooltip vs bookmarks?",
 ul(["<b>Drill-down</b>: move within a hierarchy in the same visual (Year → Quarter → Month).",
     "<b>Drill-through</b>: right-click to a detail page filtered to the selected item (customer detail).",
     "<b>Tooltip page</b>: a mini report shown on hover.",
     "<b>Bookmarks</b>: saved states for toggles, guided stories and show/hide panels."])),
("S", "A stakeholder wants 40 visuals on one page. How do you respond?",
 "<p>Ask which decisions the page must support, then propose a <b>layered design</b>: an overview page with 5–8 key visuals (KPIs on top, trends, main breakdowns), with drill-through and tooltip pages for detail. "
 "Explain the cost: each visual runs its own query, so 40 visuals make the page slow and hard to read. Show a quick prototype of both versions to agree.</p>"),
("T", "What report design best practices do you follow?",
 ul(["Z-pattern layout: KPIs top-left, then trends, then detail.", "Consistent theme (JSON), fonts, number formats and units (K/M).",
     "Accessibility: sufficient contrast, do not rely on color alone, alt text, logical tab order.",
     "Clear titles that state the insight, and a \"last refreshed\" timestamp.", "A mobile layout for key pages."])),
("T", "When would you use a paginated report instead of a Power BI report?",
 "<p>When the output must be <b>printed or exported</b> pixel-perfect across many pages: invoices, statements, regulatory reports, or long row-level lists with export to PDF/Excel. Power BI reports are for interactive exploration.</p>"),
]),
("Power BI Service, refresh &amp; deployment", [
("T", "What workspace roles exist and what can each do?",
 tbl(["Role", "Can"], [["Admin", "Everything incl. manage access, delete workspace"], ["Member", "Publish, edit, share, add Contributors/Viewers, publish App"],
     ["Contributor", "Create/edit/publish content, schedule refresh; cannot manage access"], ["Viewer", "View only; <b>RLS applies</b>"]])),
("T", "What is the on-premises data gateway? Standard vs personal mode?",
 "<p>A Windows service that securely relays queries and refreshes between the Power BI Service and on-prem sources (SQL Server, file shares) using outbound connections only. "
 "<b>Standard</b> mode: shared by many users, supports Import + DirectQuery, centrally managed (use this in companies). <b>Personal</b> mode: single user, Import only, not for production. "
 "Cloud sources such as Azure SQL usually need no gateway unless they sit behind a private network.</p>"),
("T", "What are the scheduled refresh limits and timeouts?",
 "<p>Pro (shared capacity): up to <b>8</b> scheduled refreshes/day, <b>2-hour</b> timeout. Premium/PPU/Fabric: up to <b>48</b>/day, <b>5-hour</b> timeout. "
 "Power BI <b>disables a schedule after 4 consecutive failures</b> and pauses refresh on models nobody has visited for two months.</p>"),
("T", "How do you configure incremental refresh?",
 "<ol><li>Create datetime parameters <code>RangeStart</code> and <code>RangeEnd</code>.</li>"
 "<li>Filter the fact's date column: <code>[OrderDate] &gt;= RangeStart and [OrderDate] &lt; RangeEnd</code>. The query must <b>fold</b>.</li>"
 "<li>Define the policy: archive (for example 5 years), refresh (for example last 10 days), optionally <i>detect data changes</i> and <i>only refresh complete days</i>.</li>"
 "<li>Publish. The Service creates partitions, and later refreshes only reload recent partitions.</li></ol>"
 "<p>It is available on Pro. Hybrid tables (real-time DirectQuery partition) need Premium/Fabric.</p>"),
("T", "How do you promote content Dev → Test → Prod and use version control?",
 "<p><b>Deployment pipelines</b> (Premium/PPU/Fabric) compare stages and deploy, with <b>deployment rules</b> that switch parameters or data sources per stage. "
 "For source control, save as <b>.pbip</b> (TMDL + JSON) in Git, or use <b>Fabric Git integration</b> on workspaces. Automate with Azure DevOps or GitHub Actions using the REST APIs or a service principal.</p>"),
("T", "Why publish an App instead of sharing reports one by one?",
 "<p>Apps give users a curated, read-only, navigable experience. You can update and test content in the workspace before pushing to users. <b>Audiences</b> show different content to different groups, and access is managed in one place. Individual sharing is hard to govern.</p>"),
("T", "What are dataflows and when do you use them?",
 "<p>Dataflows (Gen1 in Power BI, Gen2 in Fabric) are Power Query running in the Service. They store reusable, cleaned entities (Date, Customer) once so many semantic models can reuse them. Use them when there is no warehouse layer or when logic must be shared across many models.</p>"),
("S", "How would you automatically refresh the semantic model right after the ADF pipeline finishes loading?",
 "<p>Instead of guessing a schedule time, add a final step to the pipeline: a <b>Web activity</b> that calls the Power BI REST API <code>POST …/datasets/{id}/refreshes</code> authenticated by a <b>service principal / managed identity</b> with workspace access. "
 "In Fabric pipelines, use the built-in <b>Semantic model refresh</b> activity. Add failure alerts to the pipeline.</p>"),
]),
("Performance", [
("S", "Users complain a report page takes 20 seconds to load. Walk through your diagnosis.",
 "<ol><li><b>Performance Analyzer</b> in Desktop: find which visuals are slow and whether DAX query or visual rendering time dominates.</li>"
 "<li>Copy the query to <b>DAX Studio</b>: check server timings (Formula Engine vs Storage Engine) and query plans.</li>"
 "<li><b>VertiPaq Analyzer</b>: find large, high-cardinality columns and remove or reduce them.</li>"
 "<li>Fixes: reduce visuals per page; replace complex iterators/FILTER(table) with column filters and variables; remove bidirectional and many-to-many relationships; star schema; integer keys; disable auto date/time; "
 "pre-aggregate in SQL; aggregations or composite models; incremental refresh.</li>"
 "<li>For DirectQuery, also check source indexes and query reduction options (Apply button on slicers).</li></ol>"),
("T", "How does VertiPaq compression work and what reduces model size?",
 "<p>Columnar storage with dictionary encoding, value encoding and run-length encoding. Size depends mostly on <b>column cardinality</b>. Reduce it by removing unused columns, splitting datetime into date and time, rounding decimals, "
 "avoiding high-cardinality text (GUIDs, comments), using integer surrogate keys, and dropping calculated columns in favour of upstream logic.</p>"),
("T", "What are aggregations in Power BI?",
 "<p>Smaller pre-summarized Import tables (for example sales by day and product category) that sit alongside a large DirectQuery fact. Power BI automatically answers queries at the aggregated grain from memory and only goes to DirectQuery for detail, giving speed with full detail on demand.</p>"),
("T", "Give tips for DirectQuery performance.",
 ul(["Proper indexes / columnstore on the source; views without heavy logic.", "Keep measures simple and avoid complex iterators.",
     "Limit visuals per page; use query reduction (Apply buttons).", "Use the Dual storage mode for dimensions; assume referential integrity on relationships when it is guaranteed.",
     "Consider aggregations or composite models."])),
]),
("Security &amp; governance", [
("X", "What is Row-Level Security? Static vs dynamic?",
 "<p>RLS restricts <b>which rows</b> a user sees through roles with DAX filter expressions. <b>Static</b>: one role per value (<code>[Region] = \"West\"</code>), so users are assigned to roles manually; this is simple but does not scale. "
 "<b>Dynamic</b>: a single role that filters based on the signed-in user via <code>USERPRINCIPALNAME()</code> and a security mapping table. Define roles in Desktop, test with <i>View as</i>, then assign users or groups in the Service (semantic model → Security).</p>"),
("X", "Implement dynamic RLS where each manager sees only their regions.",
 "<p>Create a table <code>SecUserRegion(UserEmail, RegionKey)</code> (preferably maintained in SQL). Keep it <b>disconnected</b> and hidden, and put this filter on DimRegion:</p>"
 + code("""-- Role "Regional Manager", filter on DimRegion
DimRegion[RegionKey]
    IN CALCULATETABLE (
        VALUES ( SecUserRegion[RegionKey] ),
        SecUserRegion[UserEmail] = USERPRINCIPALNAME ()
    )""") + "<p>Add a separate \"All Regions\" role with no filter for executives. Assign Entra ID <b>security groups</b> to roles rather than individuals.</p>"),
("X", "Does RLS apply to everyone in the workspace?",
 "<p><b>No. This is a common trap.</b> RLS applies only to users with the <b>Viewer</b> role, users who get access through an <b>App</b> or sharing, or users with read/build permission on the model. "
 "<b>Admin, Member and Contributor</b> have edit rights on the model and see all data. Give business users access through the App or Viewer role only.</p>"),
("X", "What is Object-Level Security (OLS)?",
 "<p>OLS hides entire <b>tables or columns</b> (for example Salary, Margin) from certain roles. It is defined in Tabular Editor/TMDL on the role. Visuals that use a secured object show an error to users without access, so design separate pages or reports. OLS and RLS can be combined in one role.</p>"),
("X", "Why is \"Publish to web\" dangerous? What should you use instead?",
 "<p>It creates a <b>public, unauthenticated</b> URL. Anyone with the link (and search engines) can see the data, and <b>RLS does not apply</b>. Only use it for truly public data. Admins should disable it or restrict it to a security group. "
 "Instead use <b>Embed (secure)</b> in SharePoint/Teams, <b>Apps</b>, or <b>Power BI Embedded</b> with an app-owns-data token.</p>"),
("X", "How do you secure the connection from Power BI to the database?",
 ul(["Dedicated <b>least-privilege</b> read-only login or Entra ID / service account, with <code>SELECT</code> on <code>rpt</code> views only.",
     "Gateway data source credentials are stored <b>encrypted</b>; only gateway admins manage them.",
     "Encrypted connections (TLS) to SQL; no credentials in PBIX/PBIP files committed to Git.",
     "For DirectQuery to Azure SQL, consider <b>SSO</b> (Entra ID) so database-level security applies per user.",
     "Restrict who can add data sources to the gateway."])),
("X", "What are sensitivity labels and how do they help?",
 "<p>Microsoft Purview <b>sensitivity labels</b> (Public, Internal, Confidential, Highly Confidential) are applied to models and reports. They are inherited by downstream content and <b>travel with exports</b> to Excel, PowerPoint and PDF, where encryption and protection apply. "
 "Combined with DLP policies, they detect and restrict sensitive data.</p>"),
("X", "Which tenant settings would you recommend a Power BI admin lock down?",
 ul(["Publish to web: disabled or restricted to a group.", "Export to Excel/CSV and download of .pbix: restricted for sensitive workspaces.",
     "External (guest) sharing: only approved groups.", "Workspace creation: only approved groups.",
     "Service principals and API access: only a security group.", "Certification and endorsement: only data owners can certify models."])),
("X", "How do you monitor who accessed or exported data?",
 "<p>Use the <b>Activity log / audit log</b> (Microsoft Purview, or the admin REST API <code>GetActivityEvents</code>) for views, exports, shares and permission changes. Also use the <b>Admin monitoring workspace</b> (Feature usage and adoption) and per-report <b>usage metrics</b>.</p>"),
("X", "How do you handle PII (personal data) in Power BI?",
 ul(["<b>Do not import PII you do not need.</b> Minimize at the source view.", "Mask or hash in SQL (for example the last 4 digits of a phone number); dynamic data masking for DB users.",
     "OLS to hide sensitive columns; RLS for row restrictions.", "Sensitivity labels + export restrictions; separate restricted workspaces.",
     "Comply with company policy and regulations (GDPR, DPDP Act in India): retention and right to erasure via upstream deletion and refresh."])),
("X", "Can a user bypass RLS using Analyze in Excel, export or building their own report?",
 "<p>No, provided they only have Viewer/App or Build permission. RLS is enforced <b>in the semantic model</b>, so Excel PivotTables, exports and new reports built on the model are all filtered. "
 "The bypass risks are giving them Contributor/Member/Admin rights, Publish to web, or copying data into an unsecured model.</p>"),
("X", "How does RLS work when embedding reports for external customers (app-owns-data)?",
 "<p>The application authenticates with a <b>service principal</b> and generates an <b>embed token</b> that passes an <b>effective identity</b> (username + role) to Power BI. The model's RLS role then filters rows using <code>USERNAME()</code> or <code>CUSTOMDATA()</code>. "
 "External users never sign in to Power BI themselves.</p>"),
("X", "What is a service principal and why use one?",
 "<p>An Entra ID app identity used for <b>automation</b> (refresh via API, deployments, CI/CD) and embedding. It avoids dependence on a person's account, which breaks when they leave, change their password or use MFA. It must be allowed in tenant settings and added to the workspace.</p>"),
]),
("Scenario-based (real project situations)", [
("S", "A manager says the Power BI revenue does not match the finance system. How do you handle it?",
 "<ol><li>Clarify the <b>definition and filters</b>: which date (order or invoice)? Gross or net? Returns, currency, cancelled orders? Same period and time zone?</li>"
 "<li>Reconcile layer by layer: source system → warehouse table (SQL) → <code>rpt</code> view → Power BI measure. Find where the difference appears.</li>"
 "<li>Check model issues: blank (unmatched) members, inactive relationships, bidirectional fan-out, RLS on your account, refresh time (stale data).</li>"
 "<li>Fix, document the agreed KPI definition in the KPI catalogue, and add a reconciliation test query to UAT.</li></ol>"),
("S", "Set up a daily 7 AM refresh from an on-premises SQL Server end to end.",
 "<p>Install a <b>standard-mode gateway</b> on an always-on server near the database → register it in the Service → add a SQL data source with a read-only account → map the semantic model to the gateway data source → "
 "set scheduled refresh at 7:00 in the correct <b>time zone</b>, after the ETL completes → configure failure notification emails to a distribution list → add a \"last refreshed\" card → document it in the runbook.</p>"),
("S", "Regional managers must see only their region; the CEO sees everything; HR must not see margin. Design the security.",
 "<p>Dynamic RLS on DimRegion with a mapping table (managers); an \"All\" role for the CEO and leadership group; <b>OLS</b> hiding the Margin columns and measures from the HR role; distribute via an App with audiences; assign Entra groups; "
 "keep all business users as Viewers; test each role with <i>View as</i>; label the model Confidential.</p>"),
("S", "The business wants one report for 5 countries with different currencies.",
 "<p>Store transactions in local currency plus a <b>daily FX rate table</b> (Date, Currency, Rate). Convert in ETL to a reporting currency (USD) for consolidated views, and/or provide a currency slicer with a measure that converts dynamically using the rate at transaction date. "
 "Use dynamic format strings for currency symbols. Agree on which rate to use (daily, month-average or budget rate) with finance.</p>"),
("S", "The requirement changes in the middle of a sprint. What do you do?",
 "<p>Assess impact (model, measures, timeline), discuss it with the product owner or business analyst, and agree whether it goes into the current sprint (swap scope) or the backlog. Update the requirement doc and KPI catalogue so the change is recorded. Avoid silently absorbing scope.</p>"),
("S", "How do you show \"Data last refreshed\" on the report?",
 "<p>Add a small query in Power Query: <code>= DateTime.LocalNow()</code> (or better, <code>DateTimeZone.UtcNow()</code> converted to the business time zone, since the Service runs in UTC) loaded as a one-row table. Display it in a card. "
 "Better still, show the warehouse <b>ETL load timestamp</b> from a control table, which tells users how fresh the data actually is.</p>"),
("S", "Users want to export 1 million rows from a table visual every day.",
 "<p>Exports from Power BI visuals are capped (around <b>150,000 rows to .xlsx</b> and <b>30,000 to .csv</b>). Understand the real need: often they need a filtered subset or a feed to another system. "
 "Options: a <b>paginated report</b> with parameters exported to Excel/CSV, Analyze in Excel, a direct read-only SQL view, or a scheduled export from the warehouse. Check data-protection policy before enabling bulk exports.</p>"),
("S", "You inherit an undocumented, slow report with 200 measures. Where do you start?",
 "<p>Back it up as .pbip into Git. Use <b>VertiPaq Analyzer</b> and the <b>Best Practice Analyzer</b> (Tabular Editor) to list issues. Check usage metrics to see which pages are used. Document the model (tables, measures, relationships). "
 "Fix the biggest wins first (unused columns, auto date/time, bidirectional relationships, slow visuals), then refactor measures into display folders and calculation groups, testing numbers before and after.</p>"),
]),
("Negative &amp; troubleshooting scenarios", [
("N", "Scheduled refresh failed overnight. What is your checklist?",
 ul(["Read the error in refresh history; check whether the schedule was <b>disabled</b> after 4 consecutive failures.",
     "<b>Gateway</b> offline or out of date? Server restarted? Service account password expired?",
     "<b>Data source credentials</b> expired or changed (OAuth tokens, password rotation)?",
     "<b>Schema change</b> upstream (column renamed/dropped)?",
     "<b>Timeout</b> (2 h / 5 h) or memory limits → incremental refresh or optimize queries.",
     "ETL did not finish or ran late → refresh after the pipeline, not on a fixed clock.",
     "Then: fix, run a manual refresh, notify users, and add monitoring and alerts."])),
("N", "A regional manager reports that they can see ALL regions despite RLS.",
 ul(["They are a <b>Member/Contributor/Admin</b> of the workspace. RLS does not apply to these roles; move them to Viewer or App access.",
     "The role filter sits on a table that does not filter the fact (wrong direction, or a disconnected table without TREATAS/IN logic).",
     "They are also in an \"All\" role. Roles combine with <b>OR</b> (most permissive wins).",
     "Report uses a different model without RLS, or they received an exported or Publish-to-web copy."])),
("N", "After RLS is deployed, a user sees a completely blank report.",
 ul(["They are not assigned to any role, so a Viewer with no role sees no data. Assign the role or group.",
     "<b>UPN mismatch</b>: the mapping table has the email address but <code>USERPRINCIPALNAME()</code> returns a different UPN, or guest users have a different UPN format. Compare in <i>View as</i>.",
     "Case or whitespace differences in the mapping table, or the mapping table was not refreshed.",
     "Bidirectional / security-filter settings removing everything."])),
("N", "The report owner left the company and refreshes stopped.",
 "<p>The model and data source credentials were tied to their account. A workspace admin should <b>Take over</b> the semantic model, re-enter credentials (use a service account or service principal), re-map the gateway, and update the gateway admins. "
 "Prevention: models owned by service identities, multiple gateway admins, documentation.</p>"),
("N", "DirectQuery visual errors with \"The resultset of a query to external data source has exceeded the maximum allowed size of 1,000,000 rows\".",
 "<p>The visual or measure forces the source to return more than 1M intermediate rows, usually from a high-cardinality table visual or an iterator over the fact. "
 "Aggregate in the visual, add filters, rewrite the measure so aggregation happens at the source, use aggregations or composite mode, or switch to Import. Premium allows changing the limit, but that only treats the symptom.</p>"),
("N", "You cannot publish because the model is too large.",
 "<p>Pro allows 1 GB per model. Reduce size (remove columns, reduce cardinality, aggregate history, disable auto date/time), use incremental refresh (the initial refresh then happens in the Service), "
 "or move to Premium/PPU/Fabric with the <b>large semantic model storage format</b>.</p>"),
("N", "A slicer does not filter one of the visuals.",
 ul(["<b>Edit interactions</b> is set to \"None\" for that visual.", "No relationship path, a disconnected table, or a relationship in the wrong direction.",
     "The visual's measure uses <code>ALL</code>/<code>REMOVEFILTERS</code> on that column.", "The slicer uses a different table/column than the one the visual relates to (for example the fact date instead of DimDate).",
     "Slicer sync settings across pages."])),
("N", "Refresh works in Desktop but fails in the Service.",
 ul(["The Service cannot reach local paths (<code>C:\\data\\file.csv</code>). Use a gateway with a UNC path, SharePoint/OneDrive or the database.",
     "The data source in the model does not <b>exactly match</b> the gateway data source (server name vs IP, FQDN, database name case).",
     "Credentials and privacy levels are not set in the Service.", "Unsupported functions in the Service (some custom connectors, R/Python need a personal gateway)."])),
("N", "Someone accidentally used \"Publish to web\" on a confidential report. What do you do?",
 "<ol><li>Immediately <b>delete the embed code</b> (Settings → Manage embed codes). A tenant admin can also see and delete all embed codes.</li>"
 "<li>Check the <b>audit log</b> to see when it was created and how widely it was accessed or shared.</li>"
 "<li>Follow the <b>security incident process</b>: inform the data owner or security team, and assess regulatory notification obligations.</li>"
 "<li>Prevent recurrence: restrict the Publish-to-web tenant setting, add sensitivity labels and train users.</li></ol>"),
("N", "Numbers changed after a refresh although nobody changed the report.",
 "<p>Late-arriving data, back-dated corrections or an SCD change in the source; incremental refresh not reloading changed history (configure <i>detect data changes</i> or a longer refresh window); duplicate loads in ETL; time zone shifts at the day boundary. Reconcile with SQL for the affected period.</p>"),
]),
("SQL &amp; ADF for the BI developer", [
("T", "Write SQL for the top 3 products by sales in each category.",
 code("""WITH s AS (
  SELECT p.Category, p.ProductName, SUM(f.SalesAmount) AS Sales,
         ROW_NUMBER() OVER (PARTITION BY p.Category ORDER BY SUM(f.SalesAmount) DESC) AS rn
  FROM dw.FactSales f JOIN dw.DimProduct p ON p.ProductKey = f.ProductKey
  GROUP BY p.Category, p.ProductName)
SELECT Category, ProductName, Sales FROM s WHERE rn <= 3;""")),
("T", "Write a reconciliation query to validate Power BI totals.",
 code("""-- Compare to the Power BI card filtered on the same month
SELECT d.[Year], d.[MonthName], SUM(f.SalesAmount) AS Sales, COUNT(*) AS Rows
FROM rpt.vw_FactSales f JOIN rpt.vw_DimDate d ON d.DateKey = f.OrderDateKey
WHERE d.[Year] = 2026
GROUP BY d.[Year], d.[MonthNumber], d.[MonthName] ORDER BY d.[MonthNumber];""") + "<p>Also check orphans: fact rows whose key does not exist in the dimension (LEFT JOIN … WHERE dim key IS NULL).</p>"),
("T", "Explain the ADF building blocks.",
 tbl(["Component", "Meaning"], [["Pipeline", "Logical group of activities (workflow)"], ["Activity", "A step: Copy, Data Flow, Stored Procedure, Web, Lookup, ForEach"],
     ["Linked service", "Connection string to a store (SQL, ADLS)"], ["Dataset", "Pointer to data within a linked service (table, file)"],
     ["Integration runtime", "Compute: Azure IR, or self-hosted IR for on-prem"], ["Trigger", "Schedule, tumbling window or event-based start"]])
 + "<p>As a BI developer you need this to understand data lineage and load timing, and to trigger a semantic model refresh after loads.</p>"),
("T", "What is the difference between a self-hosted integration runtime (ADF) and a Power BI gateway?",
 "<p>They solve the same kind of problem (cloud reaching on-prem data) for different services. The <b>self-hosted IR</b> lets ADF move data from on-prem. The <b>on-premises data gateway</b> lets Power BI, Power Apps and Fabric refresh or query on-prem sources. They are separate installations.</p>"),
]),
("Behavioural (with a sample answer structure)", [
("T", "Tell me about a dashboard you built end to end.",
 "<p>Use <b>STAR</b>: <i>Situation</i> (the business pain: monthly sales reporting took 3 days in Excel), <i>Task</i> (build an automated sales dashboard), "
 "<i>Action</i> (gathered KPIs, wrote SQL views, built a star schema, wrote DAX for YTD/YoY, added RLS and a daily refresh, ran UAT), <i>Result</i> (refresh is automatic, report time cut from 3 days to 0, 40 users adopted it). "
 "Your GitHub POCs (Doc 3) give you exactly this story.</p>"),
("T", "Two stakeholders disagree on how a KPI should be calculated. What do you do?",
 "<p>Bring both definitions with sample numbers, explain the difference neutrally, and ask the <b>KPI owner</b> (or the data governance lead) to decide. Document the decision in the KPI catalogue. If both are valid, show both with clear names (\"Revenue (gross)\", \"Revenue (net)\").</p>"),
]),
]


def build():
    body = []
    toc = "".join(f"<div><span>{i+1:02d}</span>{t} <span class='muted small'>({len(q)} Qs)</span></div>" for i, (t, q) in enumerate(QA))
    total = sum(len(q) for _, q in QA)
    counts = {k: sum(1 for _, qs in QA for (t, _, _) in qs if t == k) for k in TAGS}
    legend = "".join(f'<span class="tag {k}">{v} · {counts[k]}</span>' for k, v in TAGS.items())
    body.append(f'<section class="sec"><h2>How to use this question bank</h2>'
                f'<p class="lead">{total} questions grouped by topic. Each is tagged by type, so you can practise theory first, then real-world scenarios, failure cases and security.</p>'
                f'<div class="legend">{legend}</div><div class="toc">{toc}</div>'
                + callout("tip", "Interview technique",
                          ul(["Answer in three layers: <b>definition → how you would do it → a real example or pitfall</b>.",
                              "For scenarios, think out loud: clarify, diagnose layer by layer (source → SQL → model → DAX → visual → service), fix, then prevent.",
                              "Name the tools (Performance Analyzer, DAX Studio, Tabular Editor, gateway, deployment pipelines). This signals hands-on experience.",
                              "Point to your GitHub POCs for each claim."]))
                + "</section>")
    n = 0
    for i, (title, qs) in enumerate(QA):
        items = []
        for tag, q, a in qs:
            n += 1
            items.append(f'<div class="qa"><div class="q"><span class="n">Q{n}</span><span>{q}</span><span class="tag {tag}">{TAGS[tag]}</span></div><div class="a">{a}</div></div>')
        body.append(sec(f"{i+1:02d}", title, "".join(items), brk=(i == 0)))
    body.append(sec("✓", "Last-week revision checklist", tbl(["Area", "Can you…"], [
        ["Architecture", "Draw the raw-data → business flow from memory and explain where you fit"],
        ["Connectivity", "Explain Import vs DirectQuery vs Composite with a decision rule; explain query folding"],
        ["Modeling", "Design a star schema for a given business case; explain grain, role-playing dates, SCD2"],
        ["DAX", "Write CALCULATE, YTD, PY, YoY %, running total, rank, % of total without notes"],
        ["Service", "Explain gateway, refresh limits, incremental refresh, apps, deployment pipelines"],
        ["Security", "Implement dynamic RLS, explain the workspace-role trap, OLS, Publish-to-web risk, labels"],
        ["Performance", "Walk through the Performance Analyzer → DAX Studio → VertiPaq workflow"],
        ["Troubleshooting", "Diagnose refresh failure, blank RLS, number mismatch, (Blank) category"],
        ["Portfolio", "Demo 2–3 POCs from GitHub in under 5 minutes each"]])))
    cov = cover("Power BI Developer Guide · Document 2 of 3", "Interview<br>Questions &amp; Answers",
                f"{total} questions with answers covering theory, real-project scenarios, negative and troubleshooting cases, and security and governance.",
                ["Theory", "Scenario-based", "Negative cases", "Security &amp; RLS", "DAX code", "SQL &amp; ADF"],
                "Hands-on learning portfolio · <b>Edition: December 2026</b>")
    return page("Interview Q&A", "Power BI Developer Guide · Interview Q&A", cov, "".join(body))
