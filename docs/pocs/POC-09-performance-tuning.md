# POC 09: Performance Tuning

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Intermediate → Advanced | 6–8 hours | POC 04 model, 5M-row fact from POC 06, DAX Studio, Tabular Editor 2 | A "slow" and a "tuned" model with a before/after evidence table |

## 1. Business requirement

> Users complain the sales report takes 15–20 seconds per click. Find the causes with tools, not guesses, fix them, and prove the improvement.

## 2. The method (memorise this order)

```text
 1. MEASURE     Performance Analyzer  → which visual, DAX query time vs visual display time
 2. ISOLATE     DAX Studio            → Server Timings: Formula Engine (FE) vs Storage Engine (SE), # of SE queries
 3. MODEL       VertiPaq Analyzer     → table and column sizes, cardinality
 4. RULES       Best Practice Analyzer (Tabular Editor) → model anti-patterns
 5. FIX ONE THING → re-measure → record → repeat
```

## 3. Build the slow version (on purpose)

Copy the model to `powerbi/poc09-slow/` and introduce these anti-patterns:

| # | Anti-pattern | How to create it |
|---|---|---|
| A | Auto date/time on | File → Options → Current file → Data load → tick it |
| B | All columns imported | In `Sales`, remove the *Removed Columns* step (keeps OrderLine, LoadedAt, OrderDate …) |
| C | High-cardinality calculated column | `Sales[OrderLineID] = Sales[OrderID] & "-" & Sales[OrderLine]` |
| D | Calculated column doing lookups | `Sales[Region] = RELATED ( Store[Region] )` |
| E | Bidirectional relationships | Set `Sales ↔ Customer` and `Sales ↔ Product` to *Both* |
| F | FILTER over a whole table | measure below |
| G | Repeated sub-expressions | measure below |
| H | Busy page | 20+ visuals plus a table visual showing `OrderID` with 5M rows |

```dax
Slow West Sales =
SUMX ( FILTER ( Sales, RELATED ( Store[Region] ) = "West" ), Sales[SalesAmount] )

Slow Growth Label =
IF (
    ( [Total Sales] - CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) ) )
        / CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) ) > 0.1,
    "Strong",
    IF (
        ( [Total Sales] - CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) ) )
            / CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) ) > 0,
        "Growing",
        "Declining"
    )
)
```

## 4. Measure: Performance Analyzer

**Optimize → Performance analyzer → Start recording → Refresh visuals**. Expand each visual:

| Column | Meaning |
|---|---|
| DAX query | Time in the engine, which is what you optimise with DAX and the model |
| Visual display | Rendering time: too many points or visuals |
| Other | Waiting for other visuals (queued). Fewer visuals per page helps. |

**Export** the results as JSON and keep them as evidence. Click **Copy query** on the slowest visual.

## 5. Isolate: DAX Studio

1. **External tools → DAX Studio** (connects to the open model).
2. Paste the copied query. Tick **Server Timings** and **Clear cache then run** (the toolbar button *Run* with *Clear Cache* mode).
3. Read the results:

| Indicator | Healthy | Problem sign |
|---|---|---|
| FE vs SE split | Mostly SE | High FE %: row-by-row logic, `FILTER(table)`, nested iterators |
| # SE queries | Few | Dozens or hundreds: a measure evaluated per row/cell |
| `CallbackDataID` in SE query text | Absent | Present: the SE calls the FE per row (slow) |
| Rows in SE results | Small | Millions: materialisation |

Test single measures quickly:

```dax
DEFINE
    MEASURE _Measures[Test Slow] =
        SUMX ( FILTER ( Sales, RELATED ( Store[Region] ) = "West" ), Sales[SalesAmount] )
    MEASURE _Measures[Test Fast] =
        CALCULATE ( [Total Sales], Store[Region] = "West" )
EVALUATE
SUMMARIZECOLUMNS ( 'Date'[YearMonth], "Slow", [Test Slow], "Fast", [Test Fast] )
```

Run each with *Clear cache* and record the total ms, FE ms, SE ms and SE query count.

## 6. Model: VertiPaq Analyzer

DAX Studio → **Advanced → View Metrics**. Sort the *Columns* tab by **Total Size**. Typical findings on the slow model:

| Column | Why big | Fix |
|---|---|---|
| `Sales[OrderLineID]` (calc column) | Unique per row, so no compression | Delete it; not needed |
| `Sales[OrderID]` | ~2.6M distinct strings | Needed for `Orders`. Option: integer `OrderKey` from SQL, or an order-grain fact. |
| `Sales[LoadedAt]` / `OrderDate` datetime | Many distinct values | Remove if unused; the key already gives the date |
| `LocalDateTable_*` tables | Auto date/time | Turn the setting off |

Also run **Advanced → Export Metrics (.vpax)** before and after, and commit both `.vpax` files as evidence.

## 7. Rules: Best Practice Analyzer

Tabular Editor 2 → **Tools → Manage BPA rules → Add rule file from URL**:

```text
https://raw.githubusercontent.com/microsoft/Analysis-Services/master/BestPracticeRules/BPARules.json
```

Run **Tools → Best Practice Analyzer** (F10). Fix or justify each high-severity item, for example: "Avoid bi-directional relationships", "Remove auto date table", "Hide foreign keys", "Use DIVIDE function", "Do not summarize numeric columns".

## 8. Fix it (copy to `powerbi/poc09-tuned/`)

```dax
Fast West Sales = CALCULATE ( [Total Sales], Store[Region] = "West" )

Growth Label =
VAR Cur = [Total Sales]
VAR PY  = [Sales PY]
VAR Pct = DIVIDE ( Cur - PY, PY )
RETURN
    SWITCH ( TRUE (), ISBLANK ( Pct ), BLANK (), Pct > 0.1, "Strong", Pct > 0, "Growing", "Declining" )
```

| # | Fix |
|---|---|
| A | Auto date/time off |
| B | Keep only needed columns; push them into the SQL view |
| C, D | Delete the calculated columns (use `Store[Region]` directly) |
| E | Relationships back to single direction |
| F, G | Rewritten measures above (column filter instead of `FILTER(table)`; variables evaluate once) |
| H | Max ~8 visuals on the overview; replace the 5M-row table with drill-through to a filtered detail page; use *Top N* filters |
| Extra | Slicers with **Apply** buttons: Options → Current file → Query reduction |

## 9. Evidence table (put it in the README)

| Metric | Slow | Tuned | Change |
|---|---|---|---|
| Model size (VertiPaq total) | | | |
| Refresh time | | | |
| Overview page total (Performance Analyzer) | | | |
| `West Sales` by month: total ms (cold cache) | | | |
| … FE ms / SE ms / # SE queries | | | |
| BPA high-severity violations | | | |

## 10. Interview questions

1. **A report is slow. What is your step-by-step diagnosis?** Section 2, the 5 steps with tools.
2. **What are the Formula Engine and Storage Engine?** SE: fast, multi-threaded scans and aggregations of compressed columns. FE: single-threaded logic. Push work to the SE.
3. **What drives model size in VertiPaq?** Column cardinality. Give your examples (OrderID, datetime, calculated columns).
4. **Why is `CALCULATE([m], T[col] = x)` faster than `SUMX(FILTER(T, …))`?** It filters one column (an SE predicate) instead of iterating the whole table with row context.
5. **Negative case: tuning DAX didn't help, the page is still slow. What next?** Visual count and visual display time, DirectQuery source time, high-cardinality visuals, the "Other" wait.

## 11. Done checklist and commit

```powershell
git add powerbi/poc09-* docs screenshots/poc09-* perf/*.vpax perf/*.json
git commit -m "POC 09: performance tuning with Performance Analyzer, DAX Studio, VertiPaq and BPA (before/after evidence)"
```
