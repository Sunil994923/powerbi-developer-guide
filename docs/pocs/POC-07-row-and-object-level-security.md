# POC 07: Row-Level and Object-Level Security

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Intermediate | 5–6 hours | POC 03–05 | Static + dynamic RLS, OLS for HR, a security matrix and test evidence |

## 1. Business requirement

| Audience | Must see | Must NOT see |
|---|---|---|
| Regional manager (5 people) | Only their region's sales, budget and stores | Other regions |
| CEO / leadership group | Everything | n/a |
| HR analytics | Sales and quantities (headcount planning) | **Cost and margin** (columns and measures) |

## 2. Design

```text
 SecUserRegion (hidden, NO relationship)            Store ──1:*──► Sales
 ┌──────────────────────────────┬───────────┐         │
 │ UserEmail                    │ RegionKey │         └──1:*──► Budget
 │ manager.north@contoso.example│ 1         │
 │ manager.south@contoso.example│ 2         │  Role "Regional Manager":
 └──────────────────────────────┴───────────┘  filter on Store = only RegionKeys mapped to USERPRINCIPALNAME()
                                               → flows to Sales and Budget through relationships
```

Why a **disconnected** mapping table plus `IN`? There's no bidirectional relationship to maintain, the logic is easy to test, and the mapping is maintained in SQL (`dw.SecUserRegion`), not in Power BI.

## 3. Step by step

### Step 1: Import the mapping table

Add query `SecUserRegion` from `rpt.vw_SecUserRegion`. Hide it, create **no** relationships, and lower-case the emails:

```powerquery
Lower = Table.TransformColumns(Source, {{"UserEmail", Text.Lower, type text}})
```

### Step 2: Static role (to understand the basics)

**Modeling → Manage roles → New** → `North only` → table `Store` → switch to the DAX editor:

```dax
[Region] = "North"
```

### Step 3: Dynamic role

New role `Regional Manager`, table `Store`:

```dax
[RegionKey]
    IN CALCULATETABLE (
        VALUES ( SecUserRegion[RegionKey] ),
        SecUserRegion[UserEmail] = LOWER ( USERPRINCIPALNAME () )
    )
```

New role `All Regions`: no filter (an empty role = sees everything). This is for leadership.

> [!IMPORTANT]
> Roles combine with **OR**. A user in both `Regional Manager` and `All Regions` sees everything. Keep role membership clean.

### Step 4: Test in Desktop

**Modeling → View as** → tick **Other user** = `manager.north@contoso.example` and role **Regional Manager** → OK.

| Test | Expected |
|---|---|
| Region slicer | Only "North" |
| Total Sales card | = SQL: `SELECT SUM(f.SalesAmount) FROM rpt.vw_FactSales f JOIN rpt.vw_DimStore s ON s.StoreKey=f.StoreKey WHERE s.Region='North'` |
| Budget vs Sales | Budget also only North (Store → Budget relationship) |
| Other user `nobody@contoso.example` | **Blank** report: no mapping row means no data (secure default) |

### Step 5: Understand what RLS does *not* hide (security review)

The `Customer` table is **not filtered**. A North manager can still list **all** customer names in a slicer, even customers who never bought in North. Options:

| Option | How | Trade-off |
|---|---|---|
| A. Filter Customer by sales in allowed stores | Edit the `Sales → Customer` relationship → Cross filter **Both** + tick **Apply security filter in both directions** | Simple; bidirectional cost on a big fact |
| B. Filter Customer by home region | Second role filter on table `Customer` (code below) | Different meaning ("home region") |
| C. Hide customer names entirely from managers | OLS on `Customer[CustomerName]` | Simplest when names aren't needed |

Option B filter expression (on table `Customer`, same role):

```dax
[CustomerRegion]
    IN CALCULATETABLE (
        VALUES ( Store[Region] ),
        TREATAS (
            CALCULATETABLE ( VALUES ( SecUserRegion[RegionKey] ),
                             SecUserRegion[UserEmail] = LOWER ( USERPRINCIPALNAME () ) ),
            Store[RegionKey]
        )
    )
```

Choose one, implement it and document the choice. This is exactly what interviewers probe.

### Step 6: Object-Level Security for HR (Tabular Editor)

1. Create role `HR` in Desktop with no row filter.
2. **External tools → Tabular Editor 2** → expand *Roles → HR*.
3. Select table `Sales` → column `CostAmount` → Properties → **Object Level Security → HR = None**.
4. Save (Ctrl+S) back to Desktop.

Measures such as `Total Cost`, `Margin` and `Margin %` depend on `CostAmount`. For the HR role, visuals using them return an error. So create an HR-specific page or report without margin visuals, and document it.

Test with **View as → HR**. Margin visuals show *"Can't display the visual"* and the column is invisible in the field list.

### Step 7: Publish and assign members (Service)

1. Publish → workspace → semantic model → **⋯ → Security**.
2. Add members per role. Use **Microsoft Entra security groups** (for example `SG-PBI-RegionalManagers`), not individuals.
3. **Test as role** in the Service with a real UPN from your tenant (update `dw.SecUserRegion` with real test accounts, and keep them out of Git).

> [!CAUTION]
> **RLS applies only to Viewers** (and app consumers / people with read or build permission). Workspace **Admins, Members and Contributors bypass RLS** and see everything. Give business users access through the **App** or the Viewer role, never Member.

## 4. Security matrix (`docs/security-matrix.md`)

| Role | Table filter | OLS | Members (groups) | Test evidence |
|---|---|---|---|---|
| Regional Manager | `Store[RegionKey] IN mapping(UPN)` | none | SG-PBI-RegionalManagers | screenshot per region |
| All Regions | none | none | SG-PBI-Leadership | screenshot |
| HR | none | `Sales[CostAmount]` = None | SG-PBI-HR | screenshot of the blocked visual |

## 5. Optional: TMDL view

Recent Desktop versions show roles as code in **TMDL view**. It's useful for reviewing security in Git diffs:

```text
role 'Regional Manager'
	modelPermission: read

	tablePermission Store =
			[RegionKey]
			    IN CALCULATETABLE (
			        VALUES ( SecUserRegion[RegionKey] ),
			        SecUserRegion[UserEmail] = LOWER ( USERPRINCIPALNAME () )
			    )
```

(Compare with your own file. The exact layout comes from your Desktop version.)

## 6. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Manager sees all regions | They're a workspace Member/Contributor/Admin, also in `All Regions`, or the filter is on a table that doesn't filter the fact |
| Manager sees a blank report | No mapping row, a UPN mismatch (email ≠ UPN, guest `#EXT#` format) or a case difference. Compare `USERPRINCIPALNAME()` in a card under *View as*. |
| `USERNAME()` returns `DOMAIN\user` in Desktop | Use `USERPRINCIPALNAME()`, which returns the UPN consistently |
| Mapping changes not visible | The mapping table is imported, so refresh the model |

## 7. Interview questions

1. **Static vs dynamic RLS: how did you implement dynamic RLS?**
2. **Does RLS apply to workspace members?** No, only to Viewers and app users. Explain the consequence.
3. **What doesn't RLS protect in your design, and how did you fix it?** Unfiltered dimensions such as Customer (section 5).
4. **What is OLS, and what happens to measures that use a secured column?**
5. **Negative case: after a go-live, a manager reports seeing nothing. Your steps?** Mapping, UPN, role membership, refresh.

## 8. Done checklist and commit

- [ ] Static, dynamic, All and HR roles created
- [ ] View-as tests documented with SQL comparisons
- [ ] Customer-name exposure decision documented
- [ ] Security matrix committed (with **no real emails**)

```powershell
git add powerbi/poc07-* docs/security-matrix.md screenshots/poc07-*
git commit -m "POC 07: dynamic RLS with mapping table, OLS for HR, security matrix and tests"
```
