# POC 11: Calculation Groups, Field Parameters and Dynamic Formatting

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Advanced | 4–5 hours | POC 04 measures | One visual that can show *any metric × any time view × any dimension*, chosen by the user |

## 1. Business requirement

> Users want to switch the metric (Sales / Margin / Quantity / Orders), the time view (Current / MTD / FYTD / PY / YoY %) and the breakdown (Region / Category / Segment) **without** the team writing and maintaining 4 × 5 = 20 extra measures.

## 2. Calculation group: Time Intelligence

### Step 1: Prerequisite

Calculation groups require **"Discourage implicit measures"** (Model view → select the model → Properties). Desktop turns it on automatically when you create the first calculation group. From then on, users must use explicit measures (drag-and-drop *Sum of column* is disabled), which is good practice anyway.

### Step 2: Create it

**Model view → Calculation group** (ribbon). Rename the table `Time Intelligence` and the column `Time View`. Add the items:

```dax
-- Item: Current
SELECTEDMEASURE ()

-- Item: MTD
CALCULATE ( SELECTEDMEASURE (), DATESMTD ( 'Date'[Date] ) )

-- Item: FYTD
CALCULATE ( SELECTEDMEASURE (), DATESYTD ( 'Date'[Date], "3/31" ) )

-- Item: PY
CALCULATE ( SELECTEDMEASURE (), SAMEPERIODLASTYEAR ( 'Date'[Date] ) )

-- Item: YoY %
VAR Cur = SELECTEDMEASURE ()
VAR PY  = CALCULATE ( SELECTEDMEASURE (), SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
RETURN DIVIDE ( Cur - PY, PY )
```

Set the **Ordinal** property (0, 1, 2, 3, 4) so the items sort logically.

### Step 3: Format string expressions

The `YoY %` item must show a percentage regardless of the base measure's format. Select the item → **Dynamic format string**:

```dax
"0.0%"
```

The other items keep the measure's own format (the default behaviour, equivalent to `SELECTEDMEASUREFORMATSTRING()`).

### Step 4: Protect ratio measures

Applying `PY` to `Margin %` is fine, but `YoY %` applied to `Margin %` gives "% change of a %". The business may want *percentage points* instead:

```dax
-- Item: YoY %  (refined)
VAR Cur = SELECTEDMEASURE ()
VAR PY  = CALCULATE ( SELECTEDMEASURE (), SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
RETURN
    IF (
        ISSELECTEDMEASURE ( [Margin %] ),
        Cur - PY,                 -- percentage-point change for ratio measures
        DIVIDE ( Cur - PY, PY )
    )
```

### Step 5: Use it

Matrix: Rows `Date[FiscalYear]`, Columns `Time Intelligence[Time View]`, Values `[Total Sales]`. You get 5 columns from **one** measure. Or put `Time View` in a slicer.

## 3. Field parameters

### Metric switcher

**Modeling → New parameter → Fields** → name `Metric` → add `Total Sales`, `Margin`, `Margin %`, `Quantity`, `Orders` → tick *Add slicer to this page*. Power BI generates a table:

```dax
Metric = {
    ( "Sales",    NAMEOF ( '_Measures'[Total Sales] ), 0 ),
    ( "Margin",   NAMEOF ( '_Measures'[Margin] ),      1 ),
    ( "Margin %", NAMEOF ( '_Measures'[Margin %] ),    2 ),
    ( "Quantity", NAMEOF ( '_Measures'[Quantity] ),    3 ),
    ( "Orders",   NAMEOF ( '_Measures'[Orders] ),      4 )
}
```

### Dimension switcher

New parameter → Fields → `Breakdown` → `Store[Region]`, `Category[Category]`, `Customer[Segment]`.

### The "anything" visual

Clustered bar: Y axis = `Breakdown`, X axis = `Metric`. Slicers: Metric, Breakdown, Time View. One visual now covers 5 × 3 × 5 = 75 combinations.

## 4. Dynamic titles and formats

```dax
Dynamic Title =
VAR m = SELECTEDVALUE ( Metric[Metric], "Metric" )
VAR b = SELECTEDVALUE ( Breakdown[Breakdown], "Breakdown" )
VAR t = SELECTEDVALUE ( 'Time Intelligence'[Time View], "Current" )
RETURN m & " (" & t & ") by " & b
```

Visual → Format → Title → **fx** → Field value → `Dynamic Title`.

**Dynamic format string on a measure** (select `Total Sales` → Format → *Dynamic* → enter the expression):

```dax
VAR v = ABS ( SELECTEDMEASURE () )
RETURN
    SWITCH (
        TRUE (),
        v >= 1e9, "₹#,0.0,,,\" B\"",
        v >= 1e6, "₹#,0.0,,\" M\"",
        v >= 1e3, "₹#,0.0,\" K\"",
        "₹#,0"
    )
```

> [!NOTE]
> Each comma before the decimal point in a format string divides by 1,000, so lakh and crore can't be expressed this way. For Indian units, create display measures such as `Sales (Cr) = DIVIDE([Total Sales], 1e7)` with the format `"₹"#,0.00" Cr"`.

## 5. Test in DAX query view

```dax
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[FiscalYear],
    'Time Intelligence'[Time View],
    "Sales",    [Total Sales],
    "Margin %", [Margin %]
)
ORDER BY 'Date'[FiscalYear]
```

Check `FYTD` against the SQL window-function query from POC 04.

## 6. Pitfalls

| Pitfall | Effect | Fix |
|---|---|---|
| Two calculation groups both modify dates | Unexpected results | Set **Precedence** on each group; test combinations |
| Applying time items to measures that already contain time logic (`Sales PY`) | PY of PY | Use only base measures with the calculation group, or guard with `ISSELECTEDMEASURE` |
| Field parameter + RLS | Works; RLS still applies | n/a |
| Report users build new reports with implicit measures | Blocked | Expected. Provide explicit measures. |

## 7. Interview questions

1. **What problem do calculation groups solve?** Measure explosion, with one place to maintain the time logic.
2. **What are SELECTEDMEASURE, ISSELECTEDMEASURE and format string expressions?**
3. **Field parameters vs bookmarks for switching metrics?** Field parameters are data-driven, scale and need no hidden visuals.
4. **How do you show Indian number units (lakh/crore)?** Display measures, because format strings scale by 1,000.
5. **Negative case: after adding a calculation group, an old report's implicit "Sum of Quantity" visuals broke. Why?** Discourage implicit measures was switched on.

## 8. Done checklist and commit

```powershell
git add powerbi/poc11-* screenshots/poc11-* docs
git commit -m "POC 11: calculation group (time intelligence), field parameters, dynamic titles and format strings"
```
