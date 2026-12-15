# POC 05: Requirement → Wireframe → Executive Sales Dashboard

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Intermediate | 8–10 hours | POC 03 model and POC 04 measures | 4-page report, theme JSON, requirement doc, wireframe, UAT checklist |

## 1. The requirement document (`docs/requirements/exec-sales-dashboard.md`)

| Field | Content |
|---|---|
| Title | Executive Sales Performance Dashboard |
| Audience | CEO, Sales Director (desktop); 5 regional managers (desktop and mobile) |
| Decisions supported | Where are we vs budget? Which regions and categories drive growth or decline? Which customers and products matter most? Is margin eroding? |
| KPIs | Total Sales, Margin %, Orders, Avg Order Value, Sales vs Budget %, Sales YoY % |
| Definitions | From the KPI catalogue (POC 04). Sales by **order date**, INR, after discount. Fiscal year runs April–March. |
| Slicers | Fiscal Year, Region, Category, Customer Segment |
| Pages | 1 Overview · 2 Region detail (drill-through) · 3 Product analysis · 4 Customer detail (drill-through) · tooltip page |
| Refresh / latency | Daily by 07:00 IST (POC 08) |
| Security | Managers see only their region (POC 07) |
| Non-functional | Each page loads in under 3 s; works on phone; accessible colours |
| Acceptance | Totals reconcile to SQL; UAT sign-off by the Sales Director |

## 2. Wireframe (agree on it before building)

```text
PAGE 1 · OVERVIEW                                                 [Data as of …]
┌──────────────────────────────────────────────────────────────────────────────┐
│ Sales Performance – {Region}            [FiscalYear ▼] [Region ▼] [Category ▼] │
├──────────┬──────────┬──────────┬──────────┬──────────┬───────────────────────┤
│ Sales    │ Margin % │ Orders   │ AOV      │ vs Budget│ YoY %                 │  ← KPI cards
├──────────┴──────────┴──────────┴─────┬────┴──────────┴───────────────────────┤
│ Sales vs Budget by fiscal month       │ Sales by Region (bar, sorted)         │
│ (line + column combo)                 │ right-click → Drill through: Region   │
├───────────────────────────────────────┼───────────────────────────────────────┤
│ Category × Month matrix (vs Budget %  │ Top 10 products (bar)                 │
│ conditional colours)                  │ hover → tooltip page                  │
└───────────────────────────────────────┴───────────────────────────────────────┘
```

## 3. Theme (`powerbi/themes/retail-exec.json`)

**View → Themes → Browse for themes**:

```json
{
  "name": "Retail Exec",
  "dataColors": ["#1F6FB2", "#2A9D8F", "#C08F00", "#D27300", "#7B4FC4", "#3C8D4A", "#9B1C31", "#5D7299"],
  "background": "#FFFFFF",
  "foreground": "#1B2430",
  "tableAccent": "#1F6FB2",
  "good": "#1E7B46",
  "neutral": "#C08F00",
  "bad": "#9B1C31",
  "textClasses": {
    "callout": { "fontFace": "Segoe UI Semibold", "fontSize": 24, "color": "#0F3D6E" },
    "title":   { "fontFace": "Segoe UI Semibold", "fontSize": 12, "color": "#1B2430" },
    "header":  { "fontFace": "Segoe UI Semibold", "fontSize": 12, "color": "#1B2430" },
    "label":   { "fontFace": "Segoe UI", "fontSize": 10, "color": "#5B6675" }
  }
}
```

## 4. Build specification

### Page 1: Overview (canvas 1280 × 720)

| # | Visual | Fields | Formatting |
|---|---|---|---|
| 1 | Text box / card | `[Report Title]` (POC 04) | Title style |
| 2 | Card | `[Data As Of]` | 9 pt, grey, top-right |
| 3 | Slicers × 3 | `Date[FiscalYear]` (dropdown, single select), `Store[Region]`, `Category[Category]` | Sync to pages 2–3 (View → **Sync slicers**) |
| 4 | 6 × Card (new card visual) | Sales, Margin %, Orders, AOV, Sales vs Budget %, Sales YoY % | Reference label: `[Sales PY]` under Sales |
| 5 | Line and clustered column | X: `Date[MonthShort]` (sorted by fiscal month, see note); Columns: `[Total Sales]`; Line: `[Budget (safe)]` | Data labels off; legend top |
| 6 | Clustered bar | Y: `Store[Region]`, X: `[Total Sales]`, Tooltips: `[Margin %]` | Sort by Sales descending |
| 7 | Matrix | Rows: `Category[Category]`, Columns: `Date[MonthShort]`, Values: `[Sales vs Budget %]` | Background colour rules (below) |
| 8 | Bar | Y: `Product[ProductName]`, X: `[Total Sales]`, filter: **Top N 10 by Total Sales** | Tooltip page = *TT Product* |

> [!NOTE]
> **Fiscal month order on the axis:** add a column `MonthShortFiscal` in the `Date` table, or sort `MonthShort` by `FiscalMonthNumber`. A column can only have one sort-by column, so create a copy column if you need both calendar and fiscal order.

**Conditional formatting for the matrix** (Format → Cell elements → Background colour → *Rules*, based on `[Sales vs Budget %]`):

| If value | Colour |
|---|---|
| ≥ 0 | `#E8F6EE` (green tint) |
| ≥ -0.05 and < 0 | `#FFF4E5` (amber tint) |
| < -0.05 | `#FDECEF` (red tint) |

### Page 2: Region detail (drill-through)

1. New page → in the **Visualizations → Drill through** well, add `Store[Region]`. Keep *Keep all filters* on.
2. Visuals: cards (Sales, vs Budget %, Margin %); bar by `Store[StoreName]`; line `Sales` vs `Sales PY` by month; table of top customers (`Customer[CustomerName]`, Sales, Orders, Margin %).
3. Power BI adds a back button automatically. Test it: right-click a region bar on page 1 → **Drill through → Region detail**.

### Page 3: Product analysis

- Decomposition tree: Analyze `[Total Sales]`, Explain by Category → Subcategory → Product → Region.
- Scatter: X `[Total Sales]`, Y `[Margin %]`, values `Product[ProductName]`, legend `Category`. Shows high-sales/low-margin items.
- **Bookmark toggle** chart ⇄ table:
  1. Put a bar chart and a table in the same spot.
  2. **View → Selection** pane: hide the table → **View → Bookmarks → Add** "Show chart" (untick *Data*, so filters aren't stored).
  3. Hide the chart, show the table → add bookmark "Show table".
  4. Insert two buttons and set Action → Bookmark → each one.

### Page 4: Customer detail (drill-through on `Customer[CustomerName]`)

Cards, a monthly sales line, an orders table (`Sales[OrderID]`, `Date[Date]`, `Product[ProductName]`, `[Total Sales]`).

### Tooltip page: *TT Product*

Page → **Format → Page information → Allow use as tooltip = On**; Canvas settings → Type **Tooltip**. Add a card with Sales, a mini line of Sales by month, and Margin %. On page 1's product bar: Format → Tooltips → Type **Report page** → *TT Product*.

### Mobile layout

**View → Mobile layout** → drag the KPI cards, the region bar and the slicers in a vertical stack.

### Accessibility

- Alt text on every visual (Format → General → Alt text), for example "Bar chart of sales by region".
- **View → Selection → Tab order**: title → slicers → KPIs → charts.
- Never use colour alone. The matrix also gets an icon set or a `Budget Status` column.

## 5. Performance check

**Performance analyzer** → refresh visuals. Target: every visual under 1,000 ms; page under 3 s. If a visual is slow, check whether it's the matrix with too many columns or a high-cardinality table visual, and see POC 09.

## 6. UAT checklist (`docs/uat/exec-sales-dashboard.md`)

| # | Test | Expected | Result |
|---|---|---|---|
| 1 | FY2026 total sales card | = SQL query 6 in `01_data_quality_checks.sql` (fiscal filter) | |
| 2 | Region bar totals | = SQL by region | |
| 3 | Sales vs Budget % for FY2026, West | = SQL query 7 | |
| 4 | Drill-through from West keeps FY and Category filters | Yes | |
| 5 | Tooltip appears on product hover | Yes | |
| 6 | Bookmark buttons toggle chart/table without resetting slicers | Yes | |
| 7 | Mobile layout readable | Yes | |
| 8 | All pages load in under 3 s | Yes | |
| 9 | Business sign-off | Name / date | |

## 7. Interview questions

1. **How do you gather requirements and avoid rework?** A KPI catalogue with definitions, a wireframe sign-off and acceptance criteria.
2. **Drill-down vs drill-through vs tooltip page vs bookmark: when do you use each?**
3. **How did you make the dashboard accessible?** Alt text, tab order, contrast, not relying on colour alone.
4. **Scenario: the director wants 30 visuals on the overview. Your response?** Layered design, the performance cost, and a prototype of both options.
5. **Negative case: a bookmark resets the user's slicers. Why?** The bookmark stored *Data*. Untick it, or apply it to selected visuals only.

## 8. Done checklist and commit

- [ ] Requirement doc and wireframe in `docs/requirements/`
- [ ] 4 pages, tooltip page, bookmarks, drill-throughs, mobile layout
- [ ] UAT checklist filled in with SQL evidence
- [ ] Screenshots of every page plus a 30–60 s GIF of the interactions

```powershell
git add powerbi/poc05-* powerbi/themes docs/requirements docs/uat screenshots/poc05-*
git commit -m "POC 05: executive sales dashboard built from requirement + wireframe (drill-through, tooltips, bookmarks, theme)"
```
