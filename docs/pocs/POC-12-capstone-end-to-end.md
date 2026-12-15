# POC 12: Capstone, an End-to-End Project Like a Real Job

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Capstone | 2–3 weeks part-time | POCs 00–11 | A portfolio project you can demo in 5 minutes and defend in an interview |

## 1. Choose one domain

| Option | Data you add | Core KPIs | Extra challenge |
|---|---|---|---|
| **A. Retail sales (extend RetailDW)** | Returns table (`dw.FactReturns`), store targets | Net sales, return rate, sell-through, vs budget | Returns linked by OrderID; net-sales measure |
| **B. HR attrition** | Generate `DimEmployee` (SCD2: department/manager changes), `FactHeadcountSnapshot` (monthly), `FactExits` | Headcount, attrition %, tenure, hires vs exits | Semi-additive headcount (`LASTNONBLANK`), SCD2 surrogate keys, OLS on salary |
| **C. Finance budget vs actual** | GL actuals by account and month, chart of accounts hierarchy, FX rates | P&L, variance, EBITDA, rolling forecast | Parent-child account hierarchy (`PATH` functions), currency conversion |

Example: a semi-additive measure for option B.

```dax
Headcount =
CALCULATE (
    SUM ( FactHeadcount[Employees] ),
    LASTNONBLANK ( 'Date'[Date], CALCULATE ( SUM ( FactHeadcount[Employees] ) ) )
)
Attrition % (12M) =
DIVIDE (
    CALCULATE ( COUNTROWS ( FactExits ), DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -12, MONTH ) ),
    AVERAGEX ( DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -12, MONTH ), [Headcount] )
)
```

## 2. Project plan (deliverables per phase)

| Phase | Deliverables | Doc / folder |
|---|---|---|
| 1. Requirements | Requirement doc, KPI catalogue, stakeholder questions, acceptance criteria | `docs/requirements/`, `docs/kpi-catalogue.md` |
| 2. Data | Generator extension, DDL, load procedure, `rpt` views, data-quality tests | `etl/`, `sql/` |
| 3. Model | Star schema, relationships, date table, measures, calculation group | `powerbi/capstone/*.pbip` |
| 4. Report | Wireframe → pages, theme, drill-through, tooltips, mobile layout | `screenshots/`, `docs/wireframe.png` |
| 5. Security | RLS/OLS roles, security matrix, test evidence | `docs/security-matrix.md` |
| 6. Deploy | Workspace, gateway, refresh, app, runbook | `docs/runbook.md` |
| 7. Quality | Performance evidence (VPAX, Performance Analyzer), BPA clean, UAT sign-off | `perf/`, `docs/uat/` |
| 8. Showcase | README with architecture diagram, GIF, 3–5 min demo video link, "what I learned" | `README.md` |

## 3. Optional: ADF pipeline that loads data and triggers the refresh

This connects your existing ADF knowledge to Power BI. It needs an Azure free account. Use **Azure SQL Database** (free offer), because cloud ADF can't reach your laptop's SQL Server without a self-hosted integration runtime.

```text
 Blob Storage (CSV) ──Copy──► Azure SQL stg.* ──Stored procedure──► dw.* ──Web activity──► Power BI REST: refresh model
                            (ADF pipeline "pl_load_retail", trigger daily 02:00)
```

| Activity | Type | Key settings |
|---|---|---|
| `Copy_SalesOrders` | Copy data | Source: DelimitedText dataset on Blob; Sink: Azure SQL `stg.SalesOrders`; Pre-copy script `TRUNCATE TABLE stg.SalesOrders` |
| `SP_LoadWarehouse` | Stored procedure | Linked service Azure SQL; procedure `dw.usp_LoadWarehouse` |
| `Refresh_PowerBI` | Web | See below |

`Refresh_PowerBI` Web activity:

| Property | Value |
|---|---|
| URL | `https://api.powerbi.com/v1.0/myorg/groups/<workspaceId>/datasets/<datasetId>/refreshes` |
| Method | POST |
| Body | `{"notifyOption":"NoNotification"}` |
| Authentication | System-assigned managed identity |
| Resource | `https://analysis.windows.net/powerbi/api` |

**Permissions needed:**

1. A Power BI admin enables the tenant setting *Service principals can use Fabric APIs* (wording varies by version) for a security group that contains the data factory's managed identity.
2. Add the managed identity to the workspace as **Member** or Contributor.
3. The semantic model's data source credentials must be set in the Service (cloud connection for Azure SQL, so no gateway is needed).

The Web activity returns **202 Accepted**: the refresh is *queued*, not finished. To wait for it, add an *Until* loop that polls `GET …/refreshes?$top=1` until `status` ≠ `Unknown`.

## 4. Version control and promotion

| Practice | How |
|---|---|
| Source format | Save as **.pbip**; commit the `*.SemanticModel/` (TMDL) and `*.Report/` folders |
| `.gitignore` | `**/.pbi/localSettings.json`, `**/.pbi/cache.abf` |
| Branching | `main` = production; feature branches per change, with a PR including screenshots |
| Promotion | **Deployment pipelines** (needs PPU/Premium/Fabric; a PPU trial works): Dev → Test → Prod with deployment rules switching `pServer`/`pDatabase` |
| Workspace Git integration | Fabric workspaces can sync directly to Azure DevOps or GitHub |

## 5. README structure for the capstone

```markdown
# Retail Sales Analytics – End-to-End Power BI Project
![overview](screenshots/capstone-overview.png)
## Business problem
## Architecture            (diagram: CSV → ETL → SQL stg/dw/rpt → Power BI → App)
## Data model              (model view screenshot + grain table)
## Key measures            (5 best DAX examples with explanations)
## Security                (RLS/OLS matrix)
## Performance             (before/after table)
## How to run locally      (POC 00 steps)
## What I learned / what I'd do next
## Demo video              (link)
```

## 6. Definition of done

- [ ] Every KPI in the catalogue has a definition, DAX and a SQL validation query
- [ ] All visuals under 1 s, pages under 3 s (Performance Analyzer evidence)
- [ ] BPA: no high-severity violations (or justified)
- [ ] RLS tested for each role, with evidence; no real emails or tenant IDs in Git
- [ ] Refresh automated (schedule or API); runbook written
- [ ] README complete; demo video recorded
- [ ] You can answer "why did you design it this way?" for every major decision

## 7. Your interview story (STAR)

| | Example |
|---|---|
| **Situation** | Monthly sales reporting was a manual Excel process taking days, with conflicting numbers between teams |
| **Task** | Build a trusted, automated sales and budget dashboard with region-level security |
| **Action** | Gathered KPIs and a wireframe; built a SQL staging → warehouse → reporting-view layer; a star schema with conformed Category for budget; 25 DAX measures validated in SQL; dynamic RLS; incremental refresh; gateway with an API-triggered refresh; tuned from X s to Y s |
| **Result** | Automatic daily refresh at 07:00, one version of the truth, page loads under 3 s, Z test users onboarded through an app |

## 8. Commit

```powershell
git add .
git commit -m "Capstone: end-to-end retail analytics (ETL, warehouse, model, RLS, deployment, docs)"
git push
```
