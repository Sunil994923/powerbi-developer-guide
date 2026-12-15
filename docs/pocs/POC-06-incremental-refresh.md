# POC 06: Incremental Refresh

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Intermediate | 4–6 hours | POC 03 model; Power BI Service account for the final part | Model with an incremental refresh policy, folding proof, refresh-time comparison |

## 1. Business requirement

> Sales grows every day; a full refresh of all history takes too long and loads the database at night. Refresh only **recent days**, keep **history** untouched, and keep the Desktop file small.

## 2. How it works

```text
 Policy: store 4 years, refresh last 10 days
 ┌───────────────── Historical partitions (NOT refreshed) ─────────────────┐┌─ refreshed ─┐
 │ 2023 │ 2024 │ 2025 │ Q1-26 │ Q2-26 │ Q3-26 │ Oct-26 │ Nov 1..20 2026     ││ Nov 21..30  │
 └──────────────────────────────────────────────────────────────────────────┘└─────────────┘
 Power BI generates partitions and, on each refresh, sends SQL only for the refresh window:
   SELECT … FROM rpt.vw_FactSales WHERE OrderDate >= '2026-11-21' AND OrderDate < '2026-12-01'
```

Requirements: the source must **fold** (SQL Server does), and you need two parameters named exactly `RangeStart` and `RangeEnd` of type **Date/Time**. Incremental refresh works on **Pro**. Real-time hybrid tables need Premium/PPU/Fabric.

## 3. Step by step

### Step 1: Make the fact big

```powershell
python etl/generate_data.py --rows 5000000
python etl/load_to_sql.py          # several minutes
```

### Step 2: Baseline full-refresh time

Open the POC 03 model (save a copy to `powerbi/poc06-incremental/`) → **Home → Refresh** and time it (note it in the results table). Also note the file size.

### Step 3: Create the parameters

Power Query → Manage parameters:

| Name | Type | Current value (Desktop only) |
|---|---|---|
| `RangeStart` | Date/Time | `01-10-2026 00:00:00` |
| `RangeEnd` | Date/Time | `01-11-2026 00:00:00` |

> [!TIP]
> In Desktop, the values decide **how much data your local file loads**. One month keeps development fast. The Service replaces them per partition after you publish.

### Step 4: Filter the fact so the filter folds

In the `Sales` query, add a step right after the navigation step:

```powerquery
let
    Source   = Sql.Database(pServer, pDatabase),
    Sales    = Source{[Schema = "rpt", Item = "vw_FactSales"]}[Data],
    Filtered = Table.SelectRows(Sales, each [OrderDate] >= RangeStart and [OrderDate] < RangeEnd),
    Removed  = Table.RemoveColumns(Filtered, {"OrderLine"})
in
    Removed
```

Right-click `Filtered` → **View Native Query**. You must see:

```sql
where [_].[OrderDate] >= convert(datetime2, '2026-10-01 00:00:00') and [_].[OrderDate] < convert(datetime2, '2026-11-01 00:00:00')
```

> [!WARNING]
> Use `>=` on one boundary and `<` on the other. Using `>=` and `<=` double-counts rows that sit exactly on a partition boundary.

**Alternative when the fact only has an integer date key** (common in warehouses): convert the parameters, not the column, so it still folds.

```powerquery
// query: fnDateKey
(d as datetime) as number => Date.Year(d) * 10000 + Date.Month(d) * 100 + Date.Day(d)

// in the Sales query
Filtered = Table.SelectRows(Sales, each [OrderDateKey] >= fnDateKey(RangeStart) and [OrderDateKey] < fnDateKey(RangeEnd))
```

### Step 5: Define the policy

Close & Apply → in the Data pane right-click `Sales` → **Incremental refresh**:

| Setting | Value | Why |
|---|---|---|
| Archive data starting | **4 Years** before refresh date | Data starts in 2023 |
| Incrementally refresh data starting | **10 Days** before refresh date | Late-arriving corrections usually land within days |
| Get the latest data in real time with DirectQuery | Off | Needs Premium |
| Only refresh complete days | On | Avoids half-day partitions |
| Detect data changes | Optional: column `LoadedAt` | See the note |

> [!NOTE]
> **Detect data changes** re-refreshes a partition only when `MAX(LoadedAt)` in it changed. Our POC 00 ETL truncates and reloads everything, so `LoadedAt` changes for all rows and every partition refreshes. That's a good discussion point: incremental refresh in Power BI pays off fully only when the **ETL is incremental too**.

### Step 6: Publish and refresh in the Service

1. Publish to your workspace (POC 08 explains workspaces and the gateway; on-prem SQL needs a gateway even for this test).
2. The **first** refresh in the Service loads everything and builds the partitions, so it's slow.
3. Trigger a **second** refresh and compare the durations (semantic model → **Refresh history**).
4. Optional (Premium/PPU workspace only): SSMS → connect to the **XMLA endpoint** `powerbi://api.powerbi.com/v1.0/myorg/<workspace>` → expand the table → **Partitions** to see the yearly, quarterly, monthly and daily partitions.

### Step 7: Results table

| Measurement | Value |
|---|---|
| Rows in fact | 5,000,000 |
| Desktop full refresh before (all data) | |
| Desktop refresh after (1-month window) | |
| `.pbix` size before / after | |
| Service: first refresh | |
| Service: second (incremental) refresh | |
| SQL captured in XEvent Profiler during incremental refresh | paste the `WHERE` clause |

## 4. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| "Unable to confirm if the M query can be folded" warning | A step before the filter breaks folding. Move the filter directly after navigation. |
| Duplicate rows after refresh | Boundary written as `<=`. Use `<` for `RangeEnd`. |
| Parameters don't appear in the policy dialog | Wrong names or types. They must be exactly `RangeStart`/`RangeEnd` and **Date/Time**. |
| Can't download the `.pbix` from the Service after publish | Expected with incremental refresh. Keep the `.pbip` in Git as the source of truth. |
| Historical corrections not visible | They're outside the refresh window. Do a full refresh of that partition (XMLA) or widen the window temporarily. |

## 5. Interview questions

1. **Explain incremental refresh and its prerequisites.** `RangeStart`/`RangeEnd`, a folding filter, the policy, and partitions created in the Service.
2. **Why must the query fold?** Otherwise every partition pulls the full table and filters locally, which defeats the purpose.
3. **What does "detect data changes" do and when is it useless?**
4. **How do you handle late-arriving data older than the refresh window?**
5. **Negative case: the incremental model shows duplicates on the 1st of each month. Why?** Inclusive boundaries on both sides.

## 6. Done checklist and commit

- [ ] Native query shows the `WHERE` with the RangeStart/RangeEnd values
- [ ] Policy configured; results table filled in
- [ ] Screenshots: policy dialog, refresh history, partitions (if XMLA is available)

```powershell
git add powerbi/poc06-* screenshots/poc06-* docs
git commit -m "POC 06: incremental refresh on 5M-row fact (folding filter, policy, refresh-time comparison)"
```
