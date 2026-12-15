# POC 02: Power Query Shaping and Query Folding

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Beginner | 4–5 hours | POC 00, POC 01 | `powerbi/poc02-power-query/` with clean queries, a custom function and a folding analysis |

## 1. Business requirement

> Finance sends budgets as **one CSV per year, months as columns**. Customer data has inconsistent text. Build clean, reusable queries in Power Query, and prove that the heavy SQL work runs **in the database** (folding).

**Acceptance criteria:** a long-format budget table with a real date column, clean customer text, a reusable cleaning function, a folding check documented for the SQL queries, and staging queries not loaded to the model.

## 2. Prepare the source files

Split the budget into one file per year to simulate monthly drops from Finance:

```powershell
python -c "import pandas as pd, pathlib; b=pd.read_csv('data/raw/budget_wide.csv'); d=pathlib.Path('data/raw/budget'); d.mkdir(exist_ok=True); [g.to_csv(d/f'budget_{y}.csv', index=False) for y,g in b.groupby('Year')]"
```

You now have `data/raw/budget/budget_2023.csv` … `budget_2026.csv`.

## 3. Step by step

### Step 1: Parameter for the file path

Create a parameter `pRawFolder` (Text) = full path to `data\raw\`, for example `C:\repos\powerbi-developer-guide\data\raw\`.

### Step 2: Combine a folder of files (Append)

New blank query `stg_BudgetFiles` → Advanced Editor:

```powerquery
let
    Files    = Folder.Files(pRawFolder & "budget"),
    CsvOnly  = Table.SelectRows(Files, each [Extension] = ".csv"),
    Parsed   = Table.AddColumn(CsvOnly, "Data", each
                 Table.PromoteHeaders(
                   Csv.Document([Content], [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
                   [PromoteAllScalars = true])),
    Combined = Table.Combine(Parsed[Data])          // APPEND: stacks all yearly files
in
    Combined
```

Right-click `stg_BudgetFiles` → untick **Enable load** (it's a staging query).

### Step 3: Unpivot and build a date (wide → long)

New query `Budget`:

```powerquery
let
    Source    = stg_BudgetFiles,
    Typed     = Table.TransformColumnTypes(Source, {{"Year", Int64.Type}}),
    Unpivoted = Table.UnpivotOtherColumns(Typed, {"StoreID", "Category", "Year"}, "MonthShort", "BudgetText"),
    Months    = {"Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"},
    MonthNo   = Table.AddColumn(Unpivoted, "MonthNumber", each List.PositionOf(Months, [MonthShort]) + 1, Int64.Type),
    MonthDate = Table.AddColumn(MonthNo, "MonthStart", each #date([Year], [MonthNumber], 1), type date),
    Amount    = Table.TransformColumnTypes(MonthDate, {{"BudgetText", type number}}, "en-US"),
    Renamed   = Table.RenameColumns(Amount, {{"BudgetText", "BudgetAmount"}}),
    Final     = Table.SelectColumns(Renamed, {"StoreID", "Category", "MonthStart", "BudgetAmount"})
in
    Final
```

> [!NOTE]
> Passing a **culture** (`"en-US"`) to type conversions makes number and date parsing independent of the PC's regional settings. Without it, a file can refresh fine on your laptop and fail on a gateway server set to another locale.

### Step 4: Merge (join) to get the region

```powerquery
// query: stg_Stores (Enable load = off)
let
    Source = Sql.Database(pServer, pDatabase),
    Stores = Source{[Schema = "rpt", Item = "vw_DimStore"]}[Data],
    Cols   = Table.SelectColumns(Stores, {"StoreID", "Region"})
in
    Cols
```

Add to the `Budget` query, before `Final`:

```powerquery
    Merged   = Table.NestedJoin(Renamed, {"StoreID"}, stg_Stores, {"StoreID"}, "Store", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Merged, "Store", {"Region"}),
    Final    = Table.SelectColumns(Expanded, {"StoreID", "Region", "Category", "MonthStart", "BudgetAmount"})
```

> [!WARNING]
> This merge combines a **file** source with a **SQL** source. If you get *Formula.Firewall: Query 'Budget' references other queries…*, set both sources' privacy levels to **Organizational** (File → Options → Data source settings → Edit permissions). Never choose *Ignore privacy levels* for sensitive data.

### Step 5: Reusable cleaning function

New blank query named `fnCleanText`:

```powerquery
(t as table, columns as list) as table =>
let
    Trimmed = Table.TransformColumns(t, List.Transform(columns, each {_, Text.Trim, type text})),
    Cleaned = Table.TransformColumns(Trimmed, List.Transform(columns, each {_, Text.Clean, type text}))
in
    Cleaned
```

Use it on the raw customers CSV:

```powerquery
// query: Customers_FromCsv
let
    Csv      = Csv.Document(File.Contents(pRawFolder & "customers.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers  = Table.PromoteHeaders(Csv, [PromoteAllScalars = true]),
    Clean    = fnCleanText(Headers, {"CustomerID", "CustomerName", "Segment", "City"}),
    Proper   = Table.TransformColumns(Clean, {{"Segment", Text.Proper, type text}}),   // "small business" -> "Small Business"
    Distinct = Table.Distinct(Proper, {"CustomerID"})
in
    Distinct
```

Turn on **View → Column quality / Column distribution / Column profile** and switch the profiling to *based on entire data set* (bottom-left of the status bar). Screenshot the `Segment` distribution before and after cleaning.

### Step 6: Query folding lab (the important part)

Create query `Sales_Folding`:

```powerquery
let
    Source   = Sql.Database(pServer, pDatabase),
    Sales    = Source{[Schema = "rpt", Item = "vw_FactSales"]}[Data],
    Filtered = Table.SelectRows(Sales, each [OrderDate] >= #datetime(2026, 1, 1, 0, 0, 0)),   // folds -> WHERE
    Columns  = Table.SelectColumns(Filtered, {"StoreKey", "ProductKey", "SalesAmount"}),       // folds -> SELECT list
    Grouped  = Table.Group(Columns, {"StoreKey"},
                 {{"Sales", each List.Sum([SalesAmount]), type number}}),                       // folds -> GROUP BY
    Indexed  = Table.AddIndexColumn(Grouped, "Rank", 1, 1, Int64.Type)                          // breaks folding
in
    Indexed
```

For each step, right-click → **View Native Query** and also look at the folding indicator icons beside the steps. Record the results:

| Step | Folds? | Native SQL fragment |
|---|---|---|
| Filtered | ✅ | `WHERE [OrderDate] >= '2026-01-01'` |
| Columns | ✅ | `SELECT [StoreKey], [ProductKey], [SalesAmount]` |
| Grouped | ✅ | `GROUP BY [StoreKey]` |
| Indexed | ❌ | *View Native Query* greyed out |

Then **move the non-folding step last** (it already is) and explain why order matters: everything after a non-folding step runs in the Power BI engine on all rows returned.

Use **Tools → Start Diagnostics**, refresh the query, then **Stop Diagnostics**. Open the generated `Diagnostics_Detailed` query and filter `Data Source Query` to see the exact SQL sent.

### Step 7: Load settings

| Query | Enable load | Why |
|---|---|---|
| `stg_BudgetFiles`, `stg_Stores` | Off | Intermediate only |
| `fnCleanText` | n/a (function) | |
| `Budget`, `Customers_FromCsv` | On | Used in the model |
| `Sales_Folding` | Off after the lab | Experiment only |

## 4. Common Power Query functions cheat sheet

| Task | Function |
|---|---|
| Change types with culture | `Table.TransformColumnTypes(t, {{"Col", type number}}, "en-US")` |
| Replace values | `Table.ReplaceValue(t, "old", "new", Replacer.ReplaceText, {"Col"})` |
| Conditional column | `Table.AddColumn(t, "Band", each if [Amount] > 1000 then "High" else "Low", type text)` |
| Merge (join) | `Table.NestedJoin` + `Table.ExpandTableColumn` |
| Append (union) | `Table.Combine({t1, t2})` |
| Unpivot / pivot | `Table.UnpivotOtherColumns` / `Table.Pivot` |
| Group by | `Table.Group(t, {"Key"}, {{"Sum", each List.Sum([Amount]), type number}})` |
| Remove duplicates | `Table.Distinct(t, {"Key"})` |
| Error rows | `Table.SelectRowsWithErrors(t)` / `Table.RemoveRowsWithErrors(t)` |

## 5. Troubleshooting

| Symptom | Fix |
|---|---|
| `DataFormat.Error: We couldn't convert to Number` | Wrong culture or stray text. Use `Table.SelectRowsWithErrors` to find the rows, and add the culture argument. |
| Refresh slow after adding a step | Check folding. Move the non-folding step later, or push the logic into a SQL view. |
| Folder query breaks when a new file arrives | The new file has a different header. Validate the column names, or use `Table.Combine` with an explicit column list. |
| Changed Type step fails after the source changes | Remove the automatic "Changed Type" and type only the columns you keep. |

## 6. Interview questions

1. **What is query folding and how do you check it?** Steps are translated to native SQL. Check with View Native Query, the step indicators or Query Diagnostics. It's essential for performance and incremental refresh.
2. **Name steps that break folding.** Index columns, many custom M functions, merges across different sources, `Table.Buffer`, and some text and date functions.
3. **Merge vs Append?** A join adds columns; a union adds rows.
4. **What causes Formula.Firewall errors and how do you fix them?** Mixing privacy levels within one query. Set correct levels or separate queries. Never ignore levels with sensitive data.
5. **Negative case: refresh works on your PC but fails on the gateway with a number conversion error. Why?** A locale difference. Use explicit cultures in type conversions.

## 7. Done checklist and commit

- [ ] Budget is long format with a `MonthStart` date and Region
- [ ] Function `fnCleanText` used, with profiling screenshots before and after
- [ ] Folding table filled in, plus a Diagnostics screenshot
- [ ] Staging queries have load disabled

```powershell
git add powerbi/poc02-* screenshots/poc02-* docs
git commit -m "POC 02: Power Query shaping (append, unpivot, merge, custom function) and folding analysis"
```
