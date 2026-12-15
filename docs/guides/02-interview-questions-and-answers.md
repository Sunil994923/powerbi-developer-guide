# Interview Questions & Answers

*Power BI Developer Guide · Document 2 of 3*

94 questions with answers covering theory, real-project scenarios, negative and troubleshooting cases, and security and governance.

`Theory` · `Scenario-based` · `Negative cases` · `Security & RLS` · `DAX code` · `SQL & ADF`

---

## How to use this question bank

94 questions grouped by topic. Each is tagged by type, so you can practise theory first, then real-world scenarios, failure cases and security.

`Theory · 49` · `Scenario · 14` · `Negative · 18` · `Security · 13`

- **01** Fundamentals & architecture (6 Qs)
- **02** Data connectivity & Power Query (7 Qs)
- **03** Data modeling (11 Qs)
- **04** DAX (15 Qs)
- **05** Visualization & requirements (6 Qs)
- **06** Power BI Service, refresh & deployment (8 Qs)
- **07** Performance (4 Qs)
- **08** Security & governance (13 Qs)
- **09** Scenario-based (real project situations) (8 Qs)
- **10** Negative & troubleshooting scenarios (10 Qs)
- **11** SQL & ADF for the BI developer (4 Qs)
- **12** Behavioural (with a sample answer structure) (2 Qs)

> **Interview technique**
>
> - Answer in three layers: **definition → how you would do it → a real example or pitfall**.
> - For scenarios, think out loud: clarify, diagnose layer by layer (source → SQL → model → DAX → visual → service), fix, then prevent.
> - Name the tools (Performance Analyzer, DAX Studio, Tabular Editor, gateway, deployment pipelines). This signals hands-on experience.
> - Point to your GitHub POCs for each claim.

## 01. Fundamentals & architecture

### Q1. What are the main components of the Power BI ecosystem?
`Theory`

- **Power BI Desktop**: free Windows authoring tool (Power Query, model, DAX, report).
- **Power BI Service** (app.powerbi.com): publish, share, refresh, secure, collaborate.
- **Mobile apps**: phone/tablet consumption.
- **On-premises data gateway**: lets the cloud refresh or query on-prem sources.
- **Report Builder / paginated reports**: pixel-perfect printable reports.
- **Power BI Report Server**: on-premises hosting option. Power BI is also the reporting layer of **Microsoft Fabric**.

### Q2. Explain the end-to-end flow from raw data to a business user.
`Theory`

Sources (ERP, CRM, files) → ingestion/ETL (ADF) into a lake → cleaned and curated into a warehouse star schema → reporting views → Power BI connects (Import/DirectQuery) → Power Query shaping → semantic model + DAX → report → published to a workspace → gateway + scheduled refresh → RLS → shared via App/Teams/subscriptions → users decide and raise new requirements.

### Q3. Difference between a report, a dashboard, a semantic model and an app?
`Theory`

| Item | What it is |
|---|---|
| Semantic model | Data + relationships + measures + security (formerly "dataset") |
| Report | Multi-page interactive visuals built on one semantic model |
| Dashboard | Single canvas (Service only) of tiles pinned from one or more reports; supports alerts |
| App | Packaged, read-only bundle of reports/dashboards from a workspace for end users |

### Q4. How does the role of a Power BI developer differ from a data engineer and a data analyst?
`Theory`

**Data engineer**: moves and transforms data (pipelines, lake, warehouse). **Power BI developer**: builds semantic models, DAX, reports, security and deployment. **Data analyst**: uses reports and data to answer business questions. In smaller teams the BI developer also writes SQL views and does analysis.

### Q5. Explain Power BI licensing at a high level.
`Theory`

- **Free**: author in Desktop or My workspace; cannot share.
- **Pro**: publish, share, collaborate; 1 GB per model; 8 scheduled refreshes/day.
- **Premium Per User (PPU)**: Premium features (larger models, 48 refreshes/day, deployment pipelines), but every viewer also needs PPU.
- **Capacity (Premium / Fabric F-SKU)**: dedicated compute. On F64 and above, free-licensed users can view content.

### Q6. What is Microsoft Fabric and how does it affect a Power BI developer?
`Theory`

Fabric is a SaaS analytics platform that unifies data engineering (pipelines, notebooks), the lakehouse/warehouse (OneLake) and Power BI. For BI developers it adds **Direct Lake** mode, Git integration for workspaces and Dataflows Gen2, so the role is moving toward analytics engineering.

## 02. Data connectivity & Power Query

### Q7. Compare Import, DirectQuery, Live connection, Composite and Direct Lake.
`Theory`

| Mode | Key point |
|---|---|
| Import | Copy into VertiPaq; fastest; refreshed on a schedule; size-limited |
| DirectQuery | Query source on every interaction; fresh; slower; DB load; 1M-row intermediate result limit |
| Live connection | Connect to an existing published model or SSAS; no local modeling |
| Composite | Mix Import + DirectQuery (Dual storage, aggregations) |
| Direct Lake | Fabric only; reads Delta tables in OneLake directly with near-Import speed |

### Q8. Why connect Power BI to SQL views instead of base tables?
`Theory`

- A **stable contract**: table changes do not break reports.
- Business-friendly column names and pre-applied filters (only active records, last 3 years).
- Security: grant `SELECT` on the `rpt` schema only.
- Business logic is centralized and reused by other tools, and keeps folding simple.

### Q9. What is query folding and why does it matter?
`Theory`

Query folding means Power Query converts your steps into a single native SQL query so the **database** filters and aggregates instead of the Power BI engine. It is faster, uses less memory, and is **required for incremental refresh**. Check it by right-clicking a step → *View Native Query* (or the folding indicators). Steps that often break folding: adding an index column, some custom M functions, merging sources from different systems, `Table.Buffer`. Put folding steps first.

### Q10. Merge vs Append in Power Query?
`Theory`

**Merge** = join (adds columns from another table on a key; like SQL JOIN). **Append** = union (stacks rows of tables with the same structure; like SQL UNION ALL).

### Q11. How do you use parameters in Power Query?
`Theory`

Create parameters such as `pServer` and `pDatabase` and reference them in `Sql.Database(pServer, pDatabase)`. You can then switch Dev/Test/Prod in the Service (dataset settings or deployment rules) without editing code. Incremental refresh also depends on two reserved datetime parameters, `RangeStart` and `RangeEnd`.

### Q12. You see "Formula.Firewall: Query references other queries or steps…". What is it and how do you fix it?
`Negative`

It is the **data privacy firewall**. Power Query blocks combining sources with different privacy levels in one query, to prevent data leaking from one source into another (for example, sending private values to a web API). Fix: set correct privacy levels (Organizational for internal sources), restructure into separate staging queries that are then combined, or, in Desktop only and when you understand the risk, ignore privacy levels. Never ignore them for sensitive data.

### Q13. Refresh fails with "The column 'CustName' of the table wasn't found". What happened and how do you prevent it?
`Negative`

Upstream renamed or dropped a column, and a hard-coded step (often *Changed Type* or *Renamed Columns*) refers to it. Fix the step to the new name, then validate visuals and measures. Prevent it with reporting **views as a contract**, a schema change process with data engineering, removing the automatic "Changed Type" over all columns, and `Table.SelectColumns(..., MissingField.UseNull)` where appropriate.

## 03. Data modeling

### Q14. Star schema vs snowflake: why is star preferred in Power BI?
`Theory`

A star schema has one fact table surrounded by **denormalized** dimensions with single 1-to-many relationships. Filters propagate simply, DAX is easier, compression is better and visuals are faster. A snowflake normalizes dimensions into chains (Product → Subcategory → Category), which adds relationships and complexity. Flatten them in SQL or Power Query.

### Q15. What is grain and what types of fact tables exist?
`Theory`

**Grain** = what one fact row represents (one row per order line per day). Define it first. Types: **transaction** (each event), **periodic snapshot** (stock level per day), **accumulating snapshot** (order pipeline with milestone dates). Facts can be additive (amount), semi-additive (balance, which cannot be summed across time) or non-additive (ratios, which must be computed as measures).

### Q16. Explain cardinality and cross-filter direction. Why avoid bidirectional filters?
`Theory`

Cardinality: one-to-many (ideal), one-to-one, many-to-many. Cross-filter direction: **single** (dimension filters fact) or **both**. Bidirectional filters can create **ambiguous paths**, unexpected results, slower queries and RLS leakage risks. Use them sparingly, or enable them inside a measure with `CROSSFILTER()` only where needed.

### Q17. What are active and inactive relationships? How do you handle role-playing dimensions?
`Theory`

Only one active relationship can exist between two tables. A fact with OrderDate and ShipDate both related to DimDate has one active and one inactive (dotted) relationship. Use the inactive one in a measure:

```
Sales by Ship Date =
CALCULATE ( [Total Sales], USERELATIONSHIP ( FactSales[ShipDateKey], DimDate[DateKey] ) )
```

Alternative: import the date dimension twice (Order Date, Ship Date) when users need to slice by both at once.

### Q18. Why do you need a dedicated date table?
`Theory`

- Time-intelligence functions need a **continuous** date range with no gaps, marked as a date table.
- One shared calendar for all facts, with fiscal year, week, month-name sort order and holidays.
- Turn off *Auto date/time* (File → Options), which creates hidden date tables for each date column and bloats the model.

### Q19. Calculated column vs measure?
`Theory`

|  | Calculated column | Measure |
|---|---|---|
| Computed | At refresh, row by row | At query time, in filter context |
| Stored | Yes (uses memory) | No |
| Use for | Slicing / grouping / relationships | Aggregations, KPIs, ratios |
| Example | Age band, Full name | Total Sales, Margin %, YoY |

Rule: if it aggregates, make it a measure. Prefer creating columns in SQL or Power Query over DAX calculated columns.

### Q20. How are slowly changing dimensions (SCD Type 2) handled in Power BI?
`Theory`

The warehouse keeps history rows with a **surrogate key**, ValidFrom/ValidTo and an IsCurrent flag. The fact stores the surrogate key that was valid at transaction time. Power BI relates on the surrogate key, so sales are shown against the attribute values at that time (for example, the customer's region then). Use the business key and IsCurrent when users want "as is today" views.

### Q21. Sales is at day/product grain but the budget is at month/category grain. How do you model Actual vs Budget?
`Scenario`

Do not relate budget directly to the product-level dimension. Options: (1) relate Budget to **shared dimensions at its grain** (a Category dimension and DimDate on month-start date) and keep visuals at month/category level; (2) use `TREATAS` to apply filters virtually; (3) allocate the budget down to day/product in ETL if the business agrees on an allocation rule. Make Budget measures return BLANK below their grain with `ISINSCOPE`.

### Q22. A visual shows a "(Blank)" category with values. Why?
`Negative`

A **referential integrity** issue: fact rows have keys that do not exist in the dimension (late-arriving dimension, bad data, -1 keys). Power BI adds a virtual blank row. Fix it upstream with an "Unknown" member (key -1) in each dimension and correct the ETL lookups. Find the culprits with a left anti join in SQL.

### Q23. You get "You can't create a relationship… column must have unique values". What do you do?
`Negative`

The dimension key has **duplicates** (or blanks), often from duplicated source rows, trailing spaces, or SCD history keyed on the business key. Find them with `SELECT key, COUNT(*) … HAVING COUNT(*)>1`, fix them in SQL or ETL or switch to the surrogate key. Do not paper over it with a many-to-many relationship.

### Q24. After adding a relationship, totals suddenly doubled. Why?
`Negative`

A **fan-out**: the join path is many-to-many or goes through a bridge or bidirectional relationship, so fact rows get matched multiple times, or a measure iterates a table that now has duplicates. Check grain, remove bidirectional filters, validate dimension uniqueness and reconcile with a SQL total.

## 04. DAX

### Q25. Explain row context, filter context and context transition.
`Theory`

**Filter context**: filters from slicers, visual axes, page/report filters and CALCULATE that restrict which rows are visible. **Row context**: the "current row" during iteration (calculated columns, SUMX, FILTER). It does **not** filter by itself. **Context transition**: CALCULATE (and every measure reference) turns the current row context into an equivalent filter context.

### Q26. What does CALCULATE do?
`Theory`

It evaluates an expression in a **modified filter context**: it adds, overrides or removes filters, then evaluates. It is the most important DAX function.

```
West Sales = CALCULATE ( [Total Sales], DimRegion[Region] = "West" )
Sales All Regions = CALCULATE ( [Total Sales], REMOVEFILTERS ( DimRegion ) )
```

### Q27. SUM vs SUMX: when do you need an iterator?
`Theory`

`SUM` aggregates one column. `SUMX` iterates a table and evaluates an expression per row, which you need when the calculation is row-level (Qty × Price) or when totals must be the sum of per-group results.

```
Revenue = SUMX ( FactSales, FactSales[Qty] * FactSales[UnitPrice] )
```

### Q28. ALL vs ALLEXCEPT vs ALLSELECTED vs REMOVEFILTERS?
`Theory`

- `ALL(T or col)`: ignore all filters on that table/column (also a table function).
- `REMOVEFILTERS`: same as ALL but only as a CALCULATE modifier; clearer intent.
- `ALLEXCEPT(T, col)`: remove all filters on T except the listed columns.
- `ALLSELECTED`: remove filters from the visual but keep slicer/page selections. Used for "% of visible total".

### Q29. Write YTD, previous year and YoY % measures.
`Theory`

```
Total Sales = SUM ( FactSales[SalesAmount] )
Sales YTD   = TOTALYTD ( [Total Sales], DimDate[Date] )        -- add "6/30" for a fiscal year ending June
Sales PY    = CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
Sales YoY % = DIVIDE ( [Total Sales] - [Sales PY], [Sales PY] )
```

These require a marked, continuous date table.

### Q30. Why use variables (VAR) in DAX?
`Theory`

Readability, evaluation once (performance), and easier debugging (return an intermediate VAR). A variable is evaluated in the context where it is **defined**, not where it is used.

### Q31. DIVIDE() vs the / operator?
`Theory`

`DIVIDE(a, b, alt)` safely handles division by zero or blank and returns BLANK (or an alternate result). The `/` operator returns an error or infinity. Use DIVIDE for ratios.

### Q32. Boolean filter vs FILTER() vs KEEPFILTERS in CALCULATE?
`Theory`

A boolean filter `Product[Color]="Red"` is shorthand for `FILTER(ALL(Product[Color]), …)`, so it **overrides** existing filters on that column. `KEEPFILTERS` intersects with the existing filter instead. Use `FILTER` over a table only when you need conditions across columns or measures, and filter columns rather than whole tables for performance.

### Q33. Show the Top 5 products by sales, respecting slicers.
`Scenario`

```
Product Rank = RANKX ( ALLSELECTED ( DimProduct[ProductName] ), [Total Sales], , DESC, DENSE )
Top5 Sales   = IF ( [Product Rank] <= 5, [Total Sales] )
```

Or use the visual-level *Top N* filter. For a "Top 5 + Others" layout, add a disconnected table holding the product names plus an "Others" row and a measure that switches on it.

### Q34. Write a running total measure.
`Scenario`

```
Running Total =
VAR MaxDate = MAX ( DimDate[Date] )
RETURN CALCULATE ( [Total Sales], DimDate[Date] <= MaxDate, REMOVEFILTERS ( DimDate ) )
```

### Q35. The measure total row does not equal the sum of the rows. Is it a bug?
`Negative`

No. The total is evaluated in its own filter context (all rows), not as a sum of the rows. For non-additive logic (thresholds, MAX, distinct counts, ratios) the results differ. If the business wants the sum of the row results:

```
Bonus (sum of rows) = SUMX ( VALUES ( DimEmployee[EmployeeKey] ), [Bonus] )
```

### Q36. What are calculation groups and field parameters?
`Theory`

**Calculation groups** apply reusable logic (YTD, PY, YoY) to any measure using `SELECTEDMEASURE()`, so you avoid writing 3 × N measures. You can create them in Desktop's model view or Tabular Editor. **Field parameters** let users switch the measure or dimension shown in a visual from a slicer.

### Q37. What are SELECTEDVALUE and HASONEVALUE used for?
`Theory`

`SELECTEDVALUE(col, alt)` returns the value when exactly one is in context, otherwise the alternate. Use it for dynamic titles (`"Sales for " & SELECTEDVALUE(DimRegion[Region], "All regions")`) and for what-if parameters.

### Q38. Time-intelligence measures return blank or wrong values. What do you check?
`Negative`

- The date table is **marked as a date table** and is continuous (full years, no gaps).
- The relationship goes from DimDate to the fact on the right key, and is active.
- The visual uses DimDate columns, not the fact's date column or an auto date hierarchy.
- The date column has no time portion, and the fiscal year-end parameter is correct.

### Q39. "A circular dependency was detected". Why?
`Negative`

Usually calculated columns in the same table reference each other through CALCULATE (context transition makes each depend on all columns), or a calculated table depends on a relationship that depends on it. Move logic to SQL/Power Query, use measures instead, or restrict dependencies with `ALLEXCEPT` or `REMOVEFILTERS`.

## 05. Visualization & requirements

### Q40. How do you gather requirements for a new dashboard?
`Theory`

- **Audience and decisions**: who uses it, and which decision does it support?
- **KPIs with exact definitions**: is revenue gross or net? Which date (order or invoice)? Are returns included?
- **Grain and history**: daily or monthly? How many years?
- **Slicers / filters, drill paths, comparisons**: vs target, vs last year.
- **Refresh frequency and latency**, **security** (who sees what), **devices** (mobile?), **export needs**.
- Then build a **wireframe** and get sign-off before development.

### Q41. How do you choose the right visual?
`Theory`

| Question | Visual |
|---|---|
| Compare categories | Bar/column (sorted) |
| Trend over time | Line / area |
| Part of whole (few parts) | Stacked bar, donut ≤ 5 slices |
| Single KPI vs target | Card, KPI visual, gauge (sparingly) |
| Distribution | Histogram, box plot |
| Relationship | Scatter |
| Detail / lookup | Table / matrix with conditional formatting |
| Geography | Filled/bubble map (only if location matters) |

Avoid 3D charts, crowded pies and decoration that does not carry data.

### Q42. Drill-down vs drill-through vs report-page tooltip vs bookmarks?
`Theory`

- **Drill-down**: move within a hierarchy in the same visual (Year → Quarter → Month).
- **Drill-through**: right-click to a detail page filtered to the selected item (customer detail).
- **Tooltip page**: a mini report shown on hover.
- **Bookmarks**: saved states for toggles, guided stories and show/hide panels.

### Q43. A stakeholder wants 40 visuals on one page. How do you respond?
`Scenario`

Ask which decisions the page must support, then propose a **layered design**: an overview page with 5–8 key visuals (KPIs on top, trends, main breakdowns), with drill-through and tooltip pages for detail. Explain the cost: each visual runs its own query, so 40 visuals make the page slow and hard to read. Show a quick prototype of both versions to agree.

### Q44. What report design best practices do you follow?
`Theory`

- Z-pattern layout: KPIs top-left, then trends, then detail.
- Consistent theme (JSON), fonts, number formats and units (K/M).
- Accessibility: sufficient contrast, do not rely on color alone, alt text, logical tab order.
- Clear titles that state the insight, and a "last refreshed" timestamp.
- A mobile layout for key pages.

### Q45. When would you use a paginated report instead of a Power BI report?
`Theory`

When the output must be **printed or exported** pixel-perfect across many pages: invoices, statements, regulatory reports, or long row-level lists with export to PDF/Excel. Power BI reports are for interactive exploration.

## 06. Power BI Service, refresh & deployment

### Q46. What workspace roles exist and what can each do?
`Theory`

| Role | Can |
|---|---|
| Admin | Everything incl. manage access, delete workspace |
| Member | Publish, edit, share, add Contributors/Viewers, publish App |
| Contributor | Create/edit/publish content, schedule refresh; cannot manage access |
| Viewer | View only; **RLS applies** |

### Q47. What is the on-premises data gateway? Standard vs personal mode?
`Theory`

A Windows service that securely relays queries and refreshes between the Power BI Service and on-prem sources (SQL Server, file shares) using outbound connections only. **Standard** mode: shared by many users, supports Import + DirectQuery, centrally managed (use this in companies). **Personal** mode: single user, Import only, not for production. Cloud sources such as Azure SQL usually need no gateway unless they sit behind a private network.

### Q48. What are the scheduled refresh limits and timeouts?
`Theory`

Pro (shared capacity): up to **8** scheduled refreshes/day, **2-hour** timeout. Premium/PPU/Fabric: up to **48**/day, **5-hour** timeout. Power BI **disables a schedule after 4 consecutive failures** and pauses refresh on models nobody has visited for two months.

### Q49. How do you configure incremental refresh?
`Theory`

1. Create datetime parameters `RangeStart` and `RangeEnd`.
2. Filter the fact's date column: `[OrderDate] >= RangeStart and [OrderDate] < RangeEnd`. The query must **fold**.
3. Define the policy: archive (for example 5 years), refresh (for example last 10 days), optionally *detect data changes* and *only refresh complete days*.
4. Publish. The Service creates partitions, and later refreshes only reload recent partitions.

It is available on Pro. Hybrid tables (real-time DirectQuery partition) need Premium/Fabric.

### Q50. How do you promote content Dev → Test → Prod and use version control?
`Theory`

**Deployment pipelines** (Premium/PPU/Fabric) compare stages and deploy, with **deployment rules** that switch parameters or data sources per stage. For source control, save as **.pbip** (TMDL + JSON) in Git, or use **Fabric Git integration** on workspaces. Automate with Azure DevOps or GitHub Actions using the REST APIs or a service principal.

### Q51. Why publish an App instead of sharing reports one by one?
`Theory`

Apps give users a curated, read-only, navigable experience. You can update and test content in the workspace before pushing to users. **Audiences** show different content to different groups, and access is managed in one place. Individual sharing is hard to govern.

### Q52. What are dataflows and when do you use them?
`Theory`

Dataflows (Gen1 in Power BI, Gen2 in Fabric) are Power Query running in the Service. They store reusable, cleaned entities (Date, Customer) once so many semantic models can reuse them. Use them when there is no warehouse layer or when logic must be shared across many models.

### Q53. How would you automatically refresh the semantic model right after the ADF pipeline finishes loading?
`Scenario`

Instead of guessing a schedule time, add a final step to the pipeline: a **Web activity** that calls the Power BI REST API `POST …/datasets/{id}/refreshes` authenticated by a **service principal / managed identity** with workspace access. In Fabric pipelines, use the built-in **Semantic model refresh** activity. Add failure alerts to the pipeline.

## 07. Performance

### Q54. Users complain a report page takes 20 seconds to load. Walk through your diagnosis.
`Scenario`

1. **Performance Analyzer** in Desktop: find which visuals are slow and whether DAX query or visual rendering time dominates.
2. Copy the query to **DAX Studio**: check server timings (Formula Engine vs Storage Engine) and query plans.
3. **VertiPaq Analyzer**: find large, high-cardinality columns and remove or reduce them.
4. Fixes: reduce visuals per page; replace complex iterators/FILTER(table) with column filters and variables; remove bidirectional and many-to-many relationships; star schema; integer keys; disable auto date/time; pre-aggregate in SQL; aggregations or composite models; incremental refresh.
5. For DirectQuery, also check source indexes and query reduction options (Apply button on slicers).

### Q55. How does VertiPaq compression work and what reduces model size?
`Theory`

Columnar storage with dictionary encoding, value encoding and run-length encoding. Size depends mostly on **column cardinality**. Reduce it by removing unused columns, splitting datetime into date and time, rounding decimals, avoiding high-cardinality text (GUIDs, comments), using integer surrogate keys, and dropping calculated columns in favour of upstream logic.

### Q56. What are aggregations in Power BI?
`Theory`

Smaller pre-summarized Import tables (for example sales by day and product category) that sit alongside a large DirectQuery fact. Power BI automatically answers queries at the aggregated grain from memory and only goes to DirectQuery for detail, giving speed with full detail on demand.

### Q57. Give tips for DirectQuery performance.
`Theory`

- Proper indexes / columnstore on the source; views without heavy logic.
- Keep measures simple and avoid complex iterators.
- Limit visuals per page; use query reduction (Apply buttons).
- Use the Dual storage mode for dimensions; assume referential integrity on relationships when it is guaranteed.
- Consider aggregations or composite models.

## 08. Security & governance

### Q58. What is Row-Level Security? Static vs dynamic?
`Security`

RLS restricts **which rows** a user sees through roles with DAX filter expressions. **Static**: one role per value (`[Region] = "West"`), so users are assigned to roles manually; this is simple but does not scale. **Dynamic**: a single role that filters based on the signed-in user via `USERPRINCIPALNAME()` and a security mapping table. Define roles in Desktop, test with *View as*, then assign users or groups in the Service (semantic model → Security).

### Q59. Implement dynamic RLS where each manager sees only their regions.
`Security`

Create a table `SecUserRegion(UserEmail, RegionKey)` (preferably maintained in SQL). Keep it **disconnected** and hidden, and put this filter on DimRegion:

```
-- Role "Regional Manager", filter on DimRegion
DimRegion[RegionKey]
    IN CALCULATETABLE (
        VALUES ( SecUserRegion[RegionKey] ),
        SecUserRegion[UserEmail] = USERPRINCIPALNAME ()
    )
```

Add a separate "All Regions" role with no filter for executives. Assign Entra ID **security groups** to roles rather than individuals.

### Q60. Does RLS apply to everyone in the workspace?
`Security`

**No. This is a common trap.** RLS applies only to users with the **Viewer** role, users who get access through an **App** or sharing, or users with read/build permission on the model. **Admin, Member and Contributor** have edit rights on the model and see all data. Give business users access through the App or Viewer role only.

### Q61. What is Object-Level Security (OLS)?
`Security`

OLS hides entire **tables or columns** (for example Salary, Margin) from certain roles. It is defined in Tabular Editor/TMDL on the role. Visuals that use a secured object show an error to users without access, so design separate pages or reports. OLS and RLS can be combined in one role.

### Q62. Why is "Publish to web" dangerous? What should you use instead?
`Security`

It creates a **public, unauthenticated** URL. Anyone with the link (and search engines) can see the data, and **RLS does not apply**. Only use it for truly public data. Admins should disable it or restrict it to a security group. Instead use **Embed (secure)** in SharePoint/Teams, **Apps**, or **Power BI Embedded** with an app-owns-data token.

### Q63. How do you secure the connection from Power BI to the database?
`Security`

- Dedicated **least-privilege** read-only login or Entra ID / service account, with `SELECT` on `rpt` views only.
- Gateway data source credentials are stored **encrypted**; only gateway admins manage them.
- Encrypted connections (TLS) to SQL; no credentials in PBIX/PBIP files committed to Git.
- For DirectQuery to Azure SQL, consider **SSO** (Entra ID) so database-level security applies per user.
- Restrict who can add data sources to the gateway.

### Q64. What are sensitivity labels and how do they help?
`Security`

Microsoft Purview **sensitivity labels** (Public, Internal, Confidential, Highly Confidential) are applied to models and reports. They are inherited by downstream content and **travel with exports** to Excel, PowerPoint and PDF, where encryption and protection apply. Combined with DLP policies, they detect and restrict sensitive data.

### Q65. Which tenant settings would you recommend a Power BI admin lock down?
`Security`

- Publish to web: disabled or restricted to a group.
- Export to Excel/CSV and download of .pbix: restricted for sensitive workspaces.
- External (guest) sharing: only approved groups.
- Workspace creation: only approved groups.
- Service principals and API access: only a security group.
- Certification and endorsement: only data owners can certify models.

### Q66. How do you monitor who accessed or exported data?
`Security`

Use the **Activity log / audit log** (Microsoft Purview, or the admin REST API `GetActivityEvents`) for views, exports, shares and permission changes. Also use the **Admin monitoring workspace** (Feature usage and adoption) and per-report **usage metrics**.

### Q67. How do you handle PII (personal data) in Power BI?
`Security`

- **Do not import PII you do not need.** Minimize at the source view.
- Mask or hash in SQL (for example the last 4 digits of a phone number); dynamic data masking for DB users.
- OLS to hide sensitive columns; RLS for row restrictions.
- Sensitivity labels + export restrictions; separate restricted workspaces.
- Comply with company policy and regulations (GDPR, DPDP Act in India): retention and right to erasure via upstream deletion and refresh.

### Q68. Can a user bypass RLS using Analyze in Excel, export or building their own report?
`Security`

No, provided they only have Viewer/App or Build permission. RLS is enforced **in the semantic model**, so Excel PivotTables, exports and new reports built on the model are all filtered. The bypass risks are giving them Contributor/Member/Admin rights, Publish to web, or copying data into an unsecured model.

### Q69. How does RLS work when embedding reports for external customers (app-owns-data)?
`Security`

The application authenticates with a **service principal** and generates an **embed token** that passes an **effective identity** (username + role) to Power BI. The model's RLS role then filters rows using `USERNAME()` or `CUSTOMDATA()`. External users never sign in to Power BI themselves.

### Q70. What is a service principal and why use one?
`Security`

An Entra ID app identity used for **automation** (refresh via API, deployments, CI/CD) and embedding. It avoids dependence on a person's account, which breaks when they leave, change their password or use MFA. It must be allowed in tenant settings and added to the workspace.

## 09. Scenario-based (real project situations)

### Q71. A manager says the Power BI revenue does not match the finance system. How do you handle it?
`Scenario`

1. Clarify the **definition and filters**: which date (order or invoice)? Gross or net? Returns, currency, cancelled orders? Same period and time zone?
2. Reconcile layer by layer: source system → warehouse table (SQL) → `rpt` view → Power BI measure. Find where the difference appears.
3. Check model issues: blank (unmatched) members, inactive relationships, bidirectional fan-out, RLS on your account, refresh time (stale data).
4. Fix, document the agreed KPI definition in the KPI catalogue, and add a reconciliation test query to UAT.

### Q72. Set up a daily 7 AM refresh from an on-premises SQL Server end to end.
`Scenario`

Install a **standard-mode gateway** on an always-on server near the database → register it in the Service → add a SQL data source with a read-only account → map the semantic model to the gateway data source → set scheduled refresh at 7:00 in the correct **time zone**, after the ETL completes → configure failure notification emails to a distribution list → add a "last refreshed" card → document it in the runbook.

### Q73. Regional managers must see only their region; the CEO sees everything; HR must not see margin. Design the security.
`Scenario`

Dynamic RLS on DimRegion with a mapping table (managers); an "All" role for the CEO and leadership group; **OLS** hiding the Margin columns and measures from the HR role; distribute via an App with audiences; assign Entra groups; keep all business users as Viewers; test each role with *View as*; label the model Confidential.

### Q74. The business wants one report for 5 countries with different currencies.
`Scenario`

Store transactions in local currency plus a **daily FX rate table** (Date, Currency, Rate). Convert in ETL to a reporting currency (USD) for consolidated views, and/or provide a currency slicer with a measure that converts dynamically using the rate at transaction date. Use dynamic format strings for currency symbols. Agree on which rate to use (daily, month-average or budget rate) with finance.

### Q75. The requirement changes in the middle of a sprint. What do you do?
`Scenario`

Assess impact (model, measures, timeline), discuss it with the product owner or business analyst, and agree whether it goes into the current sprint (swap scope) or the backlog. Update the requirement doc and KPI catalogue so the change is recorded. Avoid silently absorbing scope.

### Q76. How do you show "Data last refreshed" on the report?
`Scenario`

Add a small query in Power Query: `= DateTime.LocalNow()` (or better, `DateTimeZone.UtcNow()` converted to the business time zone, since the Service runs in UTC) loaded as a one-row table. Display it in a card. Better still, show the warehouse **ETL load timestamp** from a control table, which tells users how fresh the data actually is.

### Q77. Users want to export 1 million rows from a table visual every day.
`Scenario`

Exports from Power BI visuals are capped (around **150,000 rows to .xlsx** and **30,000 to .csv**). Understand the real need: often they need a filtered subset or a feed to another system. Options: a **paginated report** with parameters exported to Excel/CSV, Analyze in Excel, a direct read-only SQL view, or a scheduled export from the warehouse. Check data-protection policy before enabling bulk exports.

### Q78. You inherit an undocumented, slow report with 200 measures. Where do you start?
`Scenario`

Back it up as .pbip into Git. Use **VertiPaq Analyzer** and the **Best Practice Analyzer** (Tabular Editor) to list issues. Check usage metrics to see which pages are used. Document the model (tables, measures, relationships). Fix the biggest wins first (unused columns, auto date/time, bidirectional relationships, slow visuals), then refactor measures into display folders and calculation groups, testing numbers before and after.

## 10. Negative & troubleshooting scenarios

### Q79. Scheduled refresh failed overnight. What is your checklist?
`Negative`

- Read the error in refresh history; check whether the schedule was **disabled** after 4 consecutive failures.
- **Gateway** offline or out of date? Server restarted? Service account password expired?
- **Data source credentials** expired or changed (OAuth tokens, password rotation)?
- **Schema change** upstream (column renamed/dropped)?
- **Timeout** (2 h / 5 h) or memory limits → incremental refresh or optimize queries.
- ETL did not finish or ran late → refresh after the pipeline, not on a fixed clock.
- Then: fix, run a manual refresh, notify users, and add monitoring and alerts.

### Q80. A regional manager reports that they can see ALL regions despite RLS.
`Negative`

- They are a **Member/Contributor/Admin** of the workspace. RLS does not apply to these roles; move them to Viewer or App access.
- The role filter sits on a table that does not filter the fact (wrong direction, or a disconnected table without TREATAS/IN logic).
- They are also in an "All" role. Roles combine with **OR** (most permissive wins).
- Report uses a different model without RLS, or they received an exported or Publish-to-web copy.

### Q81. After RLS is deployed, a user sees a completely blank report.
`Negative`

- They are not assigned to any role, so a Viewer with no role sees no data. Assign the role or group.
- **UPN mismatch**: the mapping table has the email address but `USERPRINCIPALNAME()` returns a different UPN, or guest users have a different UPN format. Compare in *View as*.
- Case or whitespace differences in the mapping table, or the mapping table was not refreshed.
- Bidirectional / security-filter settings removing everything.

### Q82. The report owner left the company and refreshes stopped.
`Negative`

The model and data source credentials were tied to their account. A workspace admin should **Take over** the semantic model, re-enter credentials (use a service account or service principal), re-map the gateway, and update the gateway admins. Prevention: models owned by service identities, multiple gateway admins, documentation.

### Q83. DirectQuery visual errors with "The resultset of a query to external data source has exceeded the maximum allowed size of 1,000,000 rows".
`Negative`

The visual or measure forces the source to return more than 1M intermediate rows, usually from a high-cardinality table visual or an iterator over the fact. Aggregate in the visual, add filters, rewrite the measure so aggregation happens at the source, use aggregations or composite mode, or switch to Import. Premium allows changing the limit, but that only treats the symptom.

### Q84. You cannot publish because the model is too large.
`Negative`

Pro allows 1 GB per model. Reduce size (remove columns, reduce cardinality, aggregate history, disable auto date/time), use incremental refresh (the initial refresh then happens in the Service), or move to Premium/PPU/Fabric with the **large semantic model storage format**.

### Q85. A slicer does not filter one of the visuals.
`Negative`

- **Edit interactions** is set to "None" for that visual.
- No relationship path, a disconnected table, or a relationship in the wrong direction.
- The visual's measure uses `ALL`/`REMOVEFILTERS` on that column.
- The slicer uses a different table/column than the one the visual relates to (for example the fact date instead of DimDate).
- Slicer sync settings across pages.

### Q86. Refresh works in Desktop but fails in the Service.
`Negative`

- The Service cannot reach local paths (`C:\data\file.csv`). Use a gateway with a UNC path, SharePoint/OneDrive or the database.
- The data source in the model does not **exactly match** the gateway data source (server name vs IP, FQDN, database name case).
- Credentials and privacy levels are not set in the Service.
- Unsupported functions in the Service (some custom connectors, R/Python need a personal gateway).

### Q87. Someone accidentally used "Publish to web" on a confidential report. What do you do?
`Negative`

1. Immediately **delete the embed code** (Settings → Manage embed codes). A tenant admin can also see and delete all embed codes.
2. Check the **audit log** to see when it was created and how widely it was accessed or shared.
3. Follow the **security incident process**: inform the data owner or security team, and assess regulatory notification obligations.
4. Prevent recurrence: restrict the Publish-to-web tenant setting, add sensitivity labels and train users.

### Q88. Numbers changed after a refresh although nobody changed the report.
`Negative`

Late-arriving data, back-dated corrections or an SCD change in the source; incremental refresh not reloading changed history (configure *detect data changes* or a longer refresh window); duplicate loads in ETL; time zone shifts at the day boundary. Reconcile with SQL for the affected period.

## 11. SQL & ADF for the BI developer

### Q89. Write SQL for the top 3 products by sales in each category.
`Theory`

```
WITH s AS (
  SELECT p.Category, p.ProductName, SUM(f.SalesAmount) AS Sales,
         ROW_NUMBER() OVER (PARTITION BY p.Category ORDER BY SUM(f.SalesAmount) DESC) AS rn
  FROM dw.FactSales f JOIN dw.DimProduct p ON p.ProductKey = f.ProductKey
  GROUP BY p.Category, p.ProductName)
SELECT Category, ProductName, Sales FROM s WHERE rn <= 3;
```

### Q90. Write a reconciliation query to validate Power BI totals.
`Theory`

```
-- Compare to the Power BI card filtered on the same month
SELECT d.[Year], d.[MonthName], SUM(f.SalesAmount) AS Sales, COUNT(*) AS Rows
FROM rpt.vw_FactSales f JOIN rpt.vw_DimDate d ON d.DateKey = f.OrderDateKey
WHERE d.[Year] = 2026
GROUP BY d.[Year], d.[MonthNumber], d.[MonthName] ORDER BY d.[MonthNumber];
```

Also check orphans: fact rows whose key does not exist in the dimension (LEFT JOIN … WHERE dim key IS NULL).

### Q91. Explain the ADF building blocks.
`Theory`

| Component | Meaning |
|---|---|
| Pipeline | Logical group of activities (workflow) |
| Activity | A step: Copy, Data Flow, Stored Procedure, Web, Lookup, ForEach |
| Linked service | Connection string to a store (SQL, ADLS) |
| Dataset | Pointer to data within a linked service (table, file) |
| Integration runtime | Compute: Azure IR, or self-hosted IR for on-prem |
| Trigger | Schedule, tumbling window or event-based start |

As a BI developer you need this to understand data lineage and load timing, and to trigger a semantic model refresh after loads.

### Q92. What is the difference between a self-hosted integration runtime (ADF) and a Power BI gateway?
`Theory`

They solve the same kind of problem (cloud reaching on-prem data) for different services. The **self-hosted IR** lets ADF move data from on-prem. The **on-premises data gateway** lets Power BI, Power Apps and Fabric refresh or query on-prem sources. They are separate installations.

## 12. Behavioural (with a sample answer structure)

### Q93. Tell me about a dashboard you built end to end.
`Theory`

Use **STAR**: *Situation* (the business pain: monthly sales reporting took 3 days in Excel), *Task* (build an automated sales dashboard), *Action* (gathered KPIs, wrote SQL views, built a star schema, wrote DAX for YTD/YoY, added RLS and a daily refresh, ran UAT), *Result* (refresh is automatic, report time cut from 3 days to 0, 40 users adopted it). Your GitHub POCs (Doc 3) give you exactly this story.

### Q94. Two stakeholders disagree on how a KPI should be calculated. What do you do?
`Theory`

Bring both definitions with sample numbers, explain the difference neutrally, and ask the **KPI owner** (or the data governance lead) to decide. Document the decision in the KPI catalogue. If both are valid, show both with clear names ("Revenue (gross)", "Revenue (net)").

## ✓. Last-week revision checklist

| Area | Can you… |
|---|---|
| Architecture | Draw the raw-data → business flow from memory and explain where you fit |
| Connectivity | Explain Import vs DirectQuery vs Composite with a decision rule; explain query folding |
| Modeling | Design a star schema for a given business case; explain grain, role-playing dates, SCD2 |
| DAX | Write CALCULATE, YTD, PY, YoY %, running total, rank, % of total without notes |
| Service | Explain gateway, refresh limits, incremental refresh, apps, deployment pipelines |
| Security | Implement dynamic RLS, explain the workspace-role trap, OLS, Publish-to-web risk, labels |
| Performance | Walk through the Performance Analyzer → DAX Studio → VertiPaq workflow |
| Troubleshooting | Diagnose refresh failure, blank RLS, number mismatch, (Blank) category |
| Portfolio | Demo 2–3 POCs from GitHub in under 5 minutes each |

---
*This Markdown file mirrors the PDF of the same name in `pdf/guides/`.*
