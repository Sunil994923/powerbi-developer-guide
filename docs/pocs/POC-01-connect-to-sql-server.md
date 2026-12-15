# POC 01: Connect Power BI to SQL Server and Compare Connection Modes

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Beginner | 3–4 hours | POC 00 (RetailDW loaded) | Three `.pbip` files (Import, DirectQuery, native SQL) and a comparison table |

## 1. Business requirement

> Sales leadership wants a first look at the new warehouse: **total sales, orders and sales by region and month**. IT asks which connection mode Power BI should use, with evidence.

**Acceptance criteria**

- Same 3 visuals built in Import, DirectQuery and native SQL modes.
- Server and database are **parameters**, not hard-coded.
- Numbers match SQL exactly.
- A documented comparison of size, speed and limitations.

## 2. Architecture

```text
                      ┌───────────── Import ─────────────┐
 RetailDW.rpt.vw_*  ──┼──── DirectQuery (live SQL) ──────┼──►  Power BI Desktop  ──►  3 visuals
 (pbi_reader login)   └── Native query (your own SQL) ───┘
```

## 3. Step by step

### Step 1: Create parameters (do this first in every POC)

Power BI Desktop → **Transform data** → Power Query Editor → **Manage Parameters → New**:

| Name | Type | Current value |
|---|---|---|
| `pServer` | Text | `localhost` |
| `pDatabase` | Text | `RetailDW` |

### Step 2: Connect with Import mode

**Home → Get data → SQL Server**. Server `localhost`, Database `RetailDW`, **Data Connectivity mode: Import**. Credentials: **Database** tab → `pbi_reader` (or Windows). Select `rpt.vw_FactSales`, `rpt.vw_DimDate` and `rpt.vw_DimStore` → **Transform Data**.

Then make each query use the parameters. Open **Advanced Editor** for `vw_FactSales` and change the source:

```powerquery
let
    Source    = Sql.Database(pServer, pDatabase),
    FactSales = Source{[Schema = "rpt", Item = "vw_FactSales"]}[Data],
    // keep only what the report needs: less memory, faster refresh
    Selected  = Table.SelectColumns(FactSales,
                  {"OrderID", "OrderDateKey", "StoreKey", "Quantity", "SalesAmount"})
in
    Selected
```

Rename the queries to `Sales`, `Date` and `Store`, then **Close & Apply**.

> [!TIP]
> Right-click the `Selected` step → **View Native Query**. You'll see a `SELECT` with only the 5 columns. This is **query folding**: Power Query turned your step into SQL. POC 02 covers it in depth.

### Step 3: Relationships and measures

Model view: `Date[DateKey]` 1→* `Sales[OrderDateKey]` and `Store[StoreKey]` 1→* `Sales[StoreKey]`. Both single direction.

```dax
Total Sales = SUM ( Sales[SalesAmount] )
Orders      = DISTINCTCOUNT ( Sales[OrderID] )
```

### Step 4: Build the 3 visuals

| Visual | Fields |
|---|---|
| Card × 2 | `[Total Sales]`, `[Orders]` |
| Clustered bar | Axis `Store[Region]`, value `[Total Sales]` |
| Line chart | Axis `Date[YearMonth]`, value `[Total Sales]` |

Save as **File → Save as → Power BI project (.pbip)** → `powerbi/poc01-import/`.

### Step 5: Same report in DirectQuery

Save a copy as `powerbi/poc01-directquery/`. The simplest way to switch is to build fresh: new file → Get data → SQL Server → **DirectQuery** → the same 3 views, same relationships and measures.

Then watch the SQL that Power BI sends:

1. In SSMS: **Object Explorer → Management → Extended Events → Sessions**, or use **XEvent Profiler → TSQL** (right-click → *Launch Session*).
2. Click a bar in the report. A new `SELECT … GROUP BY …` appears for **every** visual interaction.

### Step 6: Native SQL query version

Get data → SQL Server → **Advanced options → SQL statement**:

```sql
SELECT d.[Year], d.MonthNumber, d.YearMonth, s.Region,
       SUM(f.SalesAmount) AS SalesAmount,
       COUNT(DISTINCT f.OrderID) AS Orders
FROM rpt.vw_FactSales f
JOIN rpt.vw_DimDate  d ON d.DateKey  = f.OrderDateKey
JOIN rpt.vw_DimStore s ON s.StoreKey = f.StoreKey
GROUP BY d.[Year], d.MonthNumber, d.YearMonth, s.Region;
```

Generated M:

```powerquery
let
    Source = Sql.Database(pServer, pDatabase,
             [Query = "SELECT d.[Year], d.MonthNumber, ... GROUP BY ..."])
in
    Source
```

> [!WARNING]
> Pre-aggregated SQL is small and fast, but **Orders can't be re-aggregated**. Summing distinct order counts across months over-counts customers' repeat orders, and you can't slice by any column you didn't select. Also, steps added after a native query **don't fold** unless you use `Value.NativeQuery(Source, "...", null, [EnableFolding = true])`. Prefer views.

### Step 7: Validate against SQL

```sql
SELECT SUM(SalesAmount) AS TotalSales, COUNT(DISTINCT OrderID) AS Orders FROM rpt.vw_FactSales;
SELECT s.Region, SUM(f.SalesAmount) AS Sales
FROM rpt.vw_FactSales f JOIN rpt.vw_DimStore s ON s.StoreKey = f.StoreKey
GROUP BY s.Region ORDER BY Sales DESC;
```

The cards and bar chart must match to the rupee.

### Step 8: Measure and record

Use **View → Performance analyzer → Start recording → Refresh visuals** in each file, then fill in:

| Metric | Import | DirectQuery | Native SQL (Import) |
|---|---|---|---|
| `.pbip` folder / `.pbix` size | | | |
| Refresh time (Home → Refresh) | | n/a | |
| Line chart "DAX query" ms | | | |
| Line chart "Direct query" ms | n/a | | n/a |
| Can add calculated column with `RELATED`? | Yes | Limited | Yes |
| Can use all Power Query transforms? | Yes | Only foldable ones | Yes |
| Data freshness | Last refresh | Live | Last refresh |

## 4. Decision rule to write in your README

| Use | When |
|---|---|
| **Import** (default) | Data fits in memory (Pro: 1 GB per model after compression) and hourly or daily freshness is enough |
| **DirectQuery** | Data is too large, near-real-time is needed, or security must be enforced in the database |
| **Composite** | Large facts plus fast summaries (POC 10) |
| **Native SQL** | Rarely. Prefer creating a view in the database instead |

## 5. Troubleshooting

| Symptom | Fix |
|---|---|
| "We couldn't connect… encryption" prompt | Choose **OK** to connect unencrypted locally, or install a trusted certificate. Use encryption in production. |
| "Login failed for user 'pbi_reader'" | Mixed-mode authentication is off, or the password is wrong (POC 00 step 5). File → Options → **Data source settings** → Edit permissions → re-enter. |
| DirectQuery: "This step results in a query that is not supported" | The transform can't be converted to SQL. Do it in the view instead. |
| Numbers differ from SQL | Check the relationship direction and that you used `rpt` views in both places. Check for an accidental filter in the filter pane. |

## 6. Interview questions

1. **Import vs DirectQuery: how do you decide?** Give data size, freshness, performance, DAX/M limits, source load and security, then state your default (Import) and the exceptions.
2. **What is a parameter in Power Query used for?** Switching server or database across Dev/Test/Prod, deployment rules, incremental refresh (`RangeStart`/`RangeEnd`), and reusable paths.
3. **Why connect to views rather than tables?** A stable contract, least privilege, business naming, and logic centralised in SQL.
4. **What happens in the database when a user clicks a slicer in a DirectQuery report?** Each affected visual sends one or more SQL queries. Show the Extended Events trace from step 5.
5. **Negative case: native query results don't add up when sliced. Why?** Non-additive pre-aggregations such as distinct counts and ratios. Aggregate at query time in DAX instead.

## 7. Done checklist and commit

- [ ] 3 `.pbip` projects saved under `powerbi/poc01-*`
- [ ] Comparison table filled in, with screenshots of the Performance Analyzer and the XEvent trace
- [ ] SQL validation results pasted in the README

```powershell
git add powerbi/poc01-* screenshots/poc01-* docs
git commit -m "POC 01: SQL Server connection modes compared (Import vs DirectQuery vs native SQL)"
```
