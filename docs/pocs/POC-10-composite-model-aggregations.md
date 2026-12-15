# POC 10: Composite Model and Aggregations

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Advanced | 5–6 hours | 5M-row fact (POC 06), POC 09 tools | A composite model where summaries come from memory and detail comes from SQL on demand, with proof of aggregation hits |

## 1. Business requirement

> Executives need **instant** monthly summaries by region and category. Analysts occasionally need **order-line detail** from the full table, which must stay in the database (it's too big or too fresh to import).

## 2. Design

```text
                     Import (in memory, small)                 DirectQuery (in SQL, big)
                  ┌──────────────────────────────┐          ┌─────────────────────────────┐
   Query by       │ Sales_Agg                    │  miss →  │ Sales (rpt.vw_FactSales)    │
   Date/Store/ ──►│ day × store × category       │ ───────► │ order lines, 5M+ rows       │
   Category       │ ~290k rows (hidden)          │          │                             │
                  └──────────────────────────────┘          └─────────────────────────────┘
   Dimensions Date, Store, Product, Category = DUAL storage (act as Import or DirectQuery as needed)
```

| Table | Storage mode | Source |
|---|---|---|
| `Sales` | **DirectQuery** | `rpt.vw_FactSales` |
| `Sales_Agg` | **Import** (hidden) | `rpt.vw_AggSalesDaily` |
| `Date`, `Store`, `Product`, `Category` | **Dual** | rpt dimension views |
| `Customer` | DirectQuery or Dual | `rpt.vw_DimCustomer` |

## 3. The aggregation view (already in `sql/03_views/01_rpt_views.sql`)

```sql
CREATE OR ALTER VIEW rpt.vw_AggSalesDaily AS
SELECT f.OrderDateKey, f.StoreKey, p.Category,
       SUM(f.SalesAmount) AS SalesAmount, SUM(f.CostAmount) AS CostAmount,
       SUM(f.Quantity) AS Quantity, COUNT_BIG(*) AS SalesRows
FROM dw.FactSales f JOIN dw.DimProduct p ON p.ProductKey = f.ProductKey
GROUP BY f.OrderDateKey, f.StoreKey, p.Category;
```

> [!TIP]
> In production, materialise this as a **table** in the ETL (or an indexed view), so the import doesn't re-aggregate 5M rows at every refresh.

## 4. Step by step

### Step 1: New file, DirectQuery fact

Get data → SQL Server → **DirectQuery** → `rpt.vw_FactSales`, plus the dimension views. Build the relationships as in POC 03 (Sales part only).

### Step 2: Set dimension storage to Dual

Model view → select `Date`, `Store`, `Product`, `Category` → Properties → **Advanced → Storage mode → Dual**.

Why: the dimensions must be able to join to the **Import** aggregation in memory *and* to the **DirectQuery** fact in SQL.

### Step 3: Add the aggregation table (Import)

Get data → SQL Server → **Import** → `rpt.vw_AggSalesDaily` → rename it `Sales_Agg`. Relationships:

| From | To | Cardinality |
|---|---|---|
| `Sales_Agg[OrderDateKey]` | `Date[DateKey]` | * : 1 |
| `Sales_Agg[StoreKey]` | `Store[StoreKey]` | * : 1 |
| `Sales_Agg[Category]` | `Category[Category]` | * : 1 |

### Step 4: Manage aggregations

Right-click `Sales_Agg` → **Manage aggregations**:

| Aggregation column | Summarization | Detail table | Detail column |
|---|---|---|---|
| `OrderDateKey` | GroupBy | Sales | OrderDateKey |
| `StoreKey` | GroupBy | Sales | StoreKey |
| `Category` | GroupBy | Product | Category |
| `SalesAmount` | Sum | Sales | SalesAmount |
| `CostAmount` | Sum | Sales | CostAmount |
| `Quantity` | Sum | Sales | Quantity |
| `SalesRows` | Count table rows | Sales | n/a |

Apply. `Sales_Agg` becomes hidden automatically. Users and measures always reference `Sales`; Power BI decides when to use the aggregation.

> [!NOTE]
> GroupBy mappings are optional when relationship-based aggregation applies (the agg table relates to the same dimensions). Adding them is harmless and makes the intent explicit. `Category` lives in `Product` on the detail side, which is why its detail table is `Product`.

### Step 5: Measures (on the detail table, as usual)

```dax
Total Sales = SUM ( Sales[SalesAmount] )
Total Cost  = SUM ( Sales[CostAmount] )
Margin %    = DIVIDE ( [Total Sales] - [Total Cost], [Total Sales] )
Sales Lines = COUNTROWS ( Sales )
Orders      = DISTINCTCOUNT ( Sales[OrderID] )      -- NOT answerable by the agg -> always DirectQuery
```

### Step 6: Prove hits and misses

Open **DAX Studio** → tick **Server Timings** → run:

```dax
-- Expected: HIT (grouped by columns the aggregation covers)
EVALUATE SUMMARIZECOLUMNS ( 'Date'[YearMonth], Store[Region], Category[Category], "Sales", [Total Sales] )

-- Expected: MISS (product name is below the aggregation grain) -> SQL sent to the server
EVALUATE SUMMARIZECOLUMNS ( Product[ProductName], "Sales", [Total Sales] )

-- Expected: MISS (distinct count can't come from sums)
EVALUATE SUMMARIZECOLUMNS ( Store[Region], "Orders", [Orders] )
```

| Query | Server Timings shows | Verdict |
|---|---|---|
| By month/region/category | Only *Scan* events, **no SQL** | Aggregation hit |
| By product | A *SQL* event with `SELECT … FROM rpt.vw_FactSales …` | Miss → DirectQuery |
| Orders | SQL event | Miss |

Also open the SSMS XEvent Profiler (POC 01) and watch for SQL arriving only for the misses. Record timings for all three queries.

### Step 7: Report

- The overview page uses only aggregate-friendly visuals (fast).
- A drill-through *Order detail* page shows order lines (DirectQuery, filtered to one store and month by the drill-through, which keeps the SQL selective).

## 5. Performance tips for the DirectQuery part

| Tip | How |
|---|---|
| Index the source | `IX_FactSales_OrderDateKey` (POC 00) plus columnstore for analytics: `CREATE CLUSTERED COLUMNSTORE INDEX` on a copy of the fact |
| Assume referential integrity | On the relationship `Sales → dimension`: tick **Assume referential integrity** (generates INNER JOIN, which is faster). Only when keys are guaranteed, which the Unknown member makes true here. |
| Reduce queries | Options → Query reduction → slicer *Apply* button |
| Fewer visuals | Each visual sends at least one SQL query per interaction |

## 6. Interview questions

1. **What is a composite model and what is Dual storage mode?**
2. **How do aggregations work, and how do you prove a query hit the aggregation?** DAX Studio Server Timings: no SQL event.
3. **Which measures can't use a sum-based aggregation?** Distinct counts, medians, anything below the grain.
4. **When would you choose this over Import + incremental refresh?** Data too big for memory or capacity, near-real-time detail needs, or security enforced in the database.
5. **Negative case: after adding aggregations nothing got faster. Why?** Dimensions not Dual, mappings wrong, measures on columns not mapped, or visuals grouped by columns below the grain.

## 7. Done checklist and commit

```powershell
git add powerbi/poc10-* screenshots/poc10-* docs
git commit -m "POC 10: composite model with Dual dimensions and Import aggregation over DirectQuery fact (hit/miss proof)"
```
