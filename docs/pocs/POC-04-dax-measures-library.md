# POC 04: Core DAX Measures Library

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Intermediate | 6–8 hours | POC 03 model | About 25 validated measures in display folders, plus `docs/kpi-catalogue.md` |

## 1. Business requirement

> Finance needs **consistent KPIs**: revenue, margin, orders, AOV, fiscal YTD (April–March), previous year, YoY, rolling averages, rankings, shares and budget variance. Every number must be reproducible in SQL.

## 2. Concepts you must be able to explain

| Concept | One-line explanation |
|---|---|
| **Filter context** | The set of filters (slicers, rows and columns of a visual, filters pane, CALCULATE) active when a measure is evaluated |
| **Row context** | "Current row" while iterating (calculated column, `SUMX`, `FILTER`). It does **not** filter other tables by itself. |
| **Context transition** | `CALCULATE` (and every measure reference) converts the row context into an equivalent filter context |
| **CALCULATE** | Evaluates an expression after adding, replacing or removing filters |
| **Iterator** (`…X`) | Evaluates an expression per row of a table, then aggregates |

## 3. The measures

Create them in the `_Measures` table. Set the **Display folder** (Model view → Properties) as given in each block heading.

### Folder: 1 Base

```dax
Total Sales    = SUM ( Sales[SalesAmount] )
Total Cost     = SUM ( Sales[CostAmount] )
Margin         = [Total Sales] - [Total Cost]
Margin %       = DIVIDE ( [Margin], [Total Sales] )
Quantity       = SUM ( Sales[Quantity] )
Orders         = DISTINCTCOUNT ( Sales[OrderID] )
Customers      = DISTINCTCOUNT ( Sales[CustomerKey] )
Avg Order Value = DIVIDE ( [Total Sales], [Orders] )
Gross Sales    = SUMX ( Sales, Sales[Quantity] * Sales[UnitPrice] )      -- iterator: row-level math
Discount Amount = [Gross Sales] - [Total Sales]
```

> [!NOTE]
> `Gross Sales` shows why row-level multiplication needs an **iterator**. `SUM(Sales[Quantity]) * SUM(Sales[UnitPrice])` multiplies two totals, which is wrong. `SUMX` multiplies per row, then adds.

### Folder: 2 Time Intelligence (fiscal year ends 31 March)

```dax
Sales MTD     = TOTALMTD ( [Total Sales], 'Date'[Date] )
Sales QTD     = TOTALQTD ( [Total Sales], 'Date'[Date] )        -- calendar quarters
Sales FYTD    = TOTALYTD ( [Total Sales], 'Date'[Date], "3/31" )
Sales PY      = CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
Sales PY FYTD = CALCULATE ( [Sales FYTD], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
Sales YoY     = [Total Sales] - [Sales PY]
Sales YoY %   = DIVIDE ( [Sales YoY], [Sales PY] )

Sales Rolling 3M Avg =
VAR LastVisibleDate = MAX ( 'Date'[Date] )
RETURN
    CALCULATE (
        AVERAGEX ( VALUES ( 'Date'[YearMonth] ), [Total Sales] ),
        DATESINPERIOD ( 'Date'[Date], LastVisibleDate, -3, MONTH )
    )

Sales Running Total =
VAR LastVisibleDate = MAX ( 'Date'[Date] )
RETURN
    CALCULATE ( [Total Sales], 'Date'[Date] <= LastVisibleDate, REMOVEFILTERS ( 'Date' ) )
```

> [!WARNING]
> The data ends on **30 Nov 2026**, but the Date table runs to 2027. `Sales PY` for Dec 2026 would compare an empty month with Dec 2025. Production pattern: hide future dates, as in the measure below.

```dax
Sales PY (to date) =
VAR LastSalesDate = CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () )
RETURN IF ( MIN ( 'Date'[Date] ) <= LastSalesDate, [Sales PY] )
```

### Folder: 3 Ranking and Share

```dax
Product Rank =
IF (
    ISINSCOPE ( Product[ProductName] ),
    RANKX ( ALLSELECTED ( Product[ProductName] ), [Total Sales], , DESC, DENSE )
)

Top 10 Product Sales = IF ( [Product Rank] <= 10, [Total Sales] )

% of Total (visible) =
DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], ALLSELECTED ( Product ) ) )

% of Category =
DIVIDE (
    [Total Sales],
    CALCULATE ( [Total Sales], REMOVEFILTERS ( Product[ProductName], Product[Subcategory] ) )
)

% of Grand Total = DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], REMOVEFILTERS () ) )
```

### Folder: 4 Budget

```dax
Budget (safe) =                                   -- from POC 03
IF (
    ISINSCOPE ( 'Date'[Date] ) || ISINSCOPE ( Product[ProductName] ) || ISINSCOPE ( Product[Subcategory] ),
    BLANK (),
    SUM ( Budget[BudgetAmount] )
)
Sales vs Budget   = [Total Sales] - [Budget (safe)]
Sales vs Budget % = DIVIDE ( [Total Sales], [Budget (safe)] ) - 1
Budget Status =
SWITCH (
    TRUE (),
    ISBLANK ( [Budget (safe)] ), BLANK (),
    [Sales vs Budget %] >= 0,     "On / above target",
    [Sales vs Budget %] >= -0.05, "Slightly below",
    "Below target"
)
```

### Folder: 5 Other date roles and helpers

```dax
Sales by Ship Date = CALCULATE ( [Total Sales], USERELATIONSHIP ( Sales[ShipDateKey], 'Date'[DateKey] ) )

Selected Period Label =
VAR MinD = MIN ( 'Date'[Date] )
VAR MaxD = MAX ( 'Date'[Date] )
RETURN FORMAT ( MinD, "dd-mmm-yy" ) & " to " & FORMAT ( MaxD, "dd-mmm-yy" )

Report Title = "Sales – " & SELECTEDVALUE ( Store[Region], "All regions" )
```

### Format strings

| Measure group | Format |
|---|---|
| Currency | `₹#,0` (Custom format: `"₹"#,0`) |
| Percentages | `0.0%` |
| Counts | `#,0` |

## 4. Test every measure in DAX query view

```dax
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[FiscalYear],
    'Date'[MonthShort],
    'Date'[FiscalMonthNumber],
    "Sales",        [Total Sales],
    "FYTD",         [Sales FYTD],
    "PY",           [Sales PY],
    "YoY %",        [Sales YoY %],
    "Rolling 3M",   [Sales Rolling 3M Avg],
    "Budget",       [Budget (safe)],
    "vs Budget %",  [Sales vs Budget %]
)
ORDER BY 'Date'[FiscalYear], 'Date'[FiscalMonthNumber]
```

## 5. Validate in SQL (put these in `sql/04_tests/poc04_measures.sql`)

```sql
-- Fiscal YTD at month level (FY2027 = Apr-2026 .. Mar-2027)
SELECT d.FiscalYear, d.FiscalMonthNumber, d.MonthShort,
       SUM(f.SalesAmount) AS Sales,
       SUM(SUM(f.SalesAmount)) OVER (PARTITION BY d.FiscalYear ORDER BY d.FiscalMonthNumber) AS FYTD
FROM rpt.vw_FactSales f JOIN rpt.vw_DimDate d ON d.DateKey = f.OrderDateKey
GROUP BY d.FiscalYear, d.FiscalMonthNumber, d.MonthShort
ORDER BY d.FiscalYear, d.FiscalMonthNumber;

-- YoY by calendar month
WITH m AS (
  SELECT d.[Year], d.MonthNumber, SUM(f.SalesAmount) AS Sales
  FROM rpt.vw_FactSales f JOIN rpt.vw_DimDate d ON d.DateKey = f.OrderDateKey
  GROUP BY d.[Year], d.MonthNumber)
SELECT cur.[Year], cur.MonthNumber, cur.Sales, py.Sales AS SalesPY,
       (cur.Sales - py.Sales) / NULLIF(py.Sales, 0) AS YoYPct
FROM m cur LEFT JOIN m py ON py.[Year] = cur.[Year] - 1 AND py.MonthNumber = cur.MonthNumber
ORDER BY cur.[Year], cur.MonthNumber;

-- Top 10 products
SELECT TOP (10) p.ProductName, SUM(f.SalesAmount) AS Sales
FROM rpt.vw_FactSales f JOIN rpt.vw_DimProduct p ON p.ProductKey = f.ProductKey
GROUP BY p.ProductName ORDER BY Sales DESC;
```

## 6. The "totals don't add up" lab

Create this deliberately non-additive measure:

```dax
Big Order Customers = COUNTROWS ( FILTER ( VALUES ( Sales[CustomerKey] ), [Total Sales] > 100000 ) )
```

Put it in a matrix by Region. The **total is not the sum of the rows**, because a customer who buys in two regions is counted once at the total. Then write the sum-of-rows version and explain when each is correct:

```dax
Big Order Customers (sum of regions) =
SUMX ( VALUES ( Store[Region] ), [Big Order Customers] )
```

## 7. KPI catalogue (`docs/kpi-catalogue.md`)

| KPI | Business definition | DAX | Format | Owner | Validated by |
|---|---|---|---|---|---|
| Total Sales | Qty × price × (1 − discount), by order date, INR, excl. tax | `SUM(Sales[SalesAmount])` | ₹#,0 | Finance | `poc04_measures.sql` |
| Margin % | (Sales − Cost) / Sales | `DIVIDE([Margin],[Total Sales])` | 0.0% | Finance | … |
| Sales FYTD | Sales from 1 April of the fiscal year to the selected date | `TOTALYTD(…,"3/31")` | ₹#,0 | Finance | … |
| … | | | | | |

## 8. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| YTD equals monthly sales | Axis uses `Sales` columns or the date table isn't marked. Use `'Date'` columns. |
| PY blank for all of the first year | Expected: no data before 2023 |
| `Product Rank` shows 1 everywhere | Missing `ALLSELECTED`, or rank computed on a column not in the visual. Check `ISINSCOPE`. |
| Circular dependency | You created a calculated column with CALCULATE in `Sales`. Use measures. |

## 9. Interview questions

1. **Explain CALCULATE and context transition with an example from your model.**
2. **SUM vs SUMX: when is SUMX necessary?** Row-level expressions (`Gross Sales`) and sums of per-group results.
3. **ALL vs ALLSELECTED vs REMOVEFILTERS: which did you use for % of total and why?**
4. **How do you build fiscal YTD for an April–March year?** `TOTALYTD(…, "3/31")` or `DATESYTD`, plus a fiscal column in the date table.
5. **Negative case: the matrix total doesn't equal the sum of the rows. Bug or not?** Not a bug. The total is evaluated in its own filter context (section 6).

## 10. Done checklist and commit

- [ ] All measures in display folders with correct formats
- [ ] DAX query output matches the 3 SQL validations (screenshots)
- [ ] KPI catalogue written

```powershell
git add powerbi/poc04-* docs/kpi-catalogue.md sql/04_tests/poc04_measures.sql screenshots/poc04-*
git commit -m "POC 04: DAX measures library (base, fiscal time intelligence, ranking, share, budget) validated in SQL"
```
