# POC 03: Star-Schema Data Model

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Beginner → Intermediate | 4–5 hours | POC 00–02 | `powerbi/poc03-model/`, the base semantic model reused by POCs 04–11 |

## 1. Business requirement

> Build one trusted model for **Sales and Budget** that supports slicing by date (order and ship), product, customer, store and region, with correct totals and no ambiguous filters.

## 2. Target model

```text
  DIMENSIONS (one side)                         FACTS (many side)

  Customer ──────────────(1:*)─────────────┐
  Date ───── OrderDateKey (active) ────────┤
  Date ┄┄┄┄┄ ShipDateKey (INACTIVE) ┄┄┄┄┄┄┄┼──►  SALES   (one row per order line)
  Product ───────────────(1:*)─────────────┤
  Store ─────────────────(1:*)─────────────┘

  Category ──(1:*)──► Product                     (Category filters Sales through Product)

  Store ─────────────────(1:*)─────────────┐
  Category ──────────────(1:*)─────────────┼──►  BUDGET  (one row per month x store x category)
  Date ───── MonthDateKey (1st of month) ──┘

  Hidden helper tables (no relationships): SecUserRegion (POC 07), LastLoad
```

## 3. Step by step

### Step 1: Import the tables (Import mode, parameters from POC 01)

| Query name | Source view | Notes |
|---|---|---|
| `Sales` | `rpt.vw_FactSales` | Remove `OrderLine` and `LoadedAt` (not needed yet) |
| `Budget` | `rpt.vw_FactBudget` | |
| `Date` | `rpt.vw_DimDate` | |
| `Product` | `rpt.vw_DimProduct` | |
| `Category` | `rpt.vw_DimCategory` | Conformed dimension for Sales and Budget |
| `Customer` | `rpt.vw_DimCustomer` | |
| `Store` | `rpt.vw_DimStore` | Region is denormalised here (star, not snowflake) |
| `LastLoad` | `rpt.vw_LastLoad` | 1 row, for "data as of" |

### Step 2: Turn off auto date/time

**File → Options and settings → Options → Current file → Data load →** untick **Auto date/time**. Otherwise Power BI creates a hidden date table for every date column, which bloats the model and confuses time intelligence.

### Step 3: Relationships

Model view → **Manage relationships**. Delete any auto-detected ones, then create:

| From (many) | To (one) | Cardinality | Cross filter | Active |
|---|---|---|---|---|
| `Sales[OrderDateKey]` | `Date[DateKey]` | * : 1 | Single | ✅ |
| `Sales[ShipDateKey]` | `Date[DateKey]` | * : 1 | Single | ❌ (inactive) |
| `Sales[ProductKey]` | `Product[ProductKey]` | * : 1 | Single | ✅ |
| `Sales[CustomerKey]` | `Customer[CustomerKey]` | * : 1 | Single | ✅ |
| `Sales[StoreKey]` | `Store[StoreKey]` | * : 1 | Single | ✅ |
| `Product[Category]` | `Category[Category]` | * : 1 | Single | ✅ |
| `Budget[Category]` | `Category[Category]` | * : 1 | Single | ✅ |
| `Budget[StoreKey]` | `Store[StoreKey]` | * : 1 | Single | ✅ |
| `Budget[MonthDateKey]` | `Date[DateKey]` | * : 1 | Single | ✅ |

> [!IMPORTANT]
> **Why is there a separate `Category` table?** Budget exists at *category* grain, not product grain. Relating Budget to `Product` would be many-to-many. A shared (conformed) `Category` dimension lets one Category slicer filter both Sales (via Product) and Budget. This is the standard pattern for facts at different grains.

### Step 4: Mark the date table and sort columns

1. Select `Date` → **Table tools → Mark as date table** → date column `Date[Date]`.
2. Sort by column (Column tools → **Sort by column**):

| Column | Sort by |
|---|---|
| `Date[MonthName]`, `Date[MonthShort]` | `Date[MonthNumber]` |
| `Date[DayName]` | `Date[DayOfWeek]` |
| `Date[Quarter]` | `Date[QuarterNumber]` |

### Step 5: Hierarchies, hiding and formatting

- **Hierarchies:** Date: `Year → Quarter → MonthName → Date`. Product: `Category → Subcategory → ProductName`.
- **Hide** all key columns (`*Key`, `MonthDateKey`) and the raw numeric columns in `Sales` that measures replace (`SalesAmount`, `CostAmount`, `Quantity`, `UnitPrice`, `Discount`). Users should use measures (POC 04).
- **Summarize by → Don't summarize** for `Date[Year]`, `Date[MonthNumber]` and `Date[YearMonth]`.
- **Data category:** `Store[City]`, `Customer[City]` → *City*; `Store[Region]` → *State or Province* (helps maps).
- Create an empty table for measures: **Home → Enter data** → name it `_Measures`, delete the column after adding the first measure. Measures then sit in one place at the top of the field list.

### Step 6: Grain-safe base measures (more in POC 04)

```dax
Total Sales  = SUM ( Sales[SalesAmount] )
Total Budget = SUM ( Budget[BudgetAmount] )

-- Budget exists only per month x store x category: hide it below that grain
Budget (safe) =
IF (
    ISINSCOPE ( 'Date'[Date] ) || ISINSCOPE ( Product[ProductName] ) || ISINSCOPE ( Product[Subcategory] ),
    BLANK (),
    [Total Budget]
)

Sales by Ship Date =
CALCULATE ( [Total Sales], USERELATIONSHIP ( Sales[ShipDateKey], 'Date'[DateKey] ) )

Data As Of = "Data as of " & FORMAT ( MAX ( LastLoad[LastLoadedAt] ), "dd-mmm-yyyy hh:nn" )
```

### Step 7: Test the model with a DAX query

**DAX query view** (left toolbar) → run:

```dax
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Year],
    Category[Category],
    "Sales",  [Total Sales],
    "Budget", [Budget (safe)],
    "Ship",   [Sales by Ship Date]
)
ORDER BY 'Date'[Year], Category[Category]
```

Compare with SQL:

```sql
SELECT d.[Year], p.Category, SUM(f.SalesAmount) AS Sales
FROM rpt.vw_FactSales f
JOIN rpt.vw_DimDate d    ON d.DateKey = f.OrderDateKey
JOIN rpt.vw_DimProduct p ON p.ProductKey = f.ProductKey
GROUP BY d.[Year], p.Category ORDER BY 1, 2;
```

You'll see an **"Unknown"** category with a small amount. These are the `P9999` orphan lines, mapped to member -1 by the ETL instead of disappearing.

### Step 8: Document the model automatically

DAX query view:

```dax
EVALUATE INFO.VIEW.RELATIONSHIPS ()
EVALUATE INFO.VIEW.COLUMNS ()
```

Copy the results into `docs/data-dictionary.md`. (Older Desktop versions: use Tabular Editor → *Export* or DAX Studio → *View Metrics*.)

### Step 9: Check the model size

**External tools → DAX Studio → Advanced → View Metrics** (VertiPaq Analyzer). Note the total size and the top 5 columns by size. `OrderID` (high-cardinality text) is usually the largest. Write down why.

## 4. Experiments that teach

| Experiment | What you'll observe | Lesson |
|---|---|---|
| Set `Sales → Product` to **Both** directions, then add `Budget → Store` filters | A warning about ambiguous paths, or unexpected numbers | Bidirectional filters create ambiguity. Keep them single. |
| Relate `Budget` directly to `Product[Category]` | Power BI forces many-to-many | Facts at different grains need a shared dimension |
| Remove "Mark as date table" and build YTD in POC 04 | Wrong or blank results with gaps | Time intelligence needs a proper date table |
| Use `Sales[OrderDateKey]` on an axis instead of `Date` columns | No month names, no hierarchy, slicers don't affect Budget | Always slice by dimension columns |

## 5. Troubleshooting

| Symptom | Fix |
|---|---|
| "You can't create a relationship… must have unique values" | Duplicate keys in the dimension. Check with `SELECT key, COUNT(*) … HAVING COUNT(*)>1`. |
| `(Blank)` row in visuals | Fact key not in the dimension. Add the Unknown member in ETL (already done here). |
| Months sorted alphabetically | Sort by column (step 4) |
| Budget shows on every product | It's not hidden below its grain. Use `Budget (safe)`. |

## 6. Interview questions

1. **Explain star vs snowflake, and why the region is in the Store table here.** Fewer joins, simpler filter propagation and better compression.
2. **How do you model facts at different grains (Sales daily per product vs Budget monthly per category)?** Conformed dimensions at the coarser grain, plus measures that blank out below that grain (`ISINSCOPE`).
3. **What are role-playing dimensions and how do you handle them?** Order vs ship date: an inactive relationship plus `USERELATIONSHIP`, or a duplicated date table.
4. **Why mark a date table and disable auto date/time?** Correct time intelligence, a smaller model and one shared calendar.
5. **Negative case: totals doubled after you added a relationship. What do you check?** Many-to-many or bidirectional paths, duplicate dimension keys and fan-out.

## 7. Done checklist and commit

- [ ] 9 relationships exactly as in the table; no bidirectional, no many-to-many
- [ ] Date table marked; auto date/time off; sort orders set
- [ ] DAX query results match SQL
- [ ] `docs/data-dictionary.md` created; VertiPaq screenshot saved

```powershell
git add powerbi/poc03-model docs/data-dictionary.md screenshots/poc03-*
git commit -m "POC 03: star-schema semantic model (conformed Category dim, role-playing dates, safe budget)"
```
