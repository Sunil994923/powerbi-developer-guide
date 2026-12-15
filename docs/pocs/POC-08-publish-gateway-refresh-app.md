# POC 08: Publish, Gateway, Scheduled Refresh and App

| Level | Time | Prerequisite | Output |
|---|---|---|---|
| Intermediate | 4–6 hours | POC 05 report (+ POC 07 roles); work/school account with a Power BI Pro **trial** | Live workspace, gateway, daily refresh, App, subscription, alert, runbook |

> [!NOTE]
> The Power BI Service needs a **work or school** (Microsoft Entra) account. Personal Gmail or Outlook.com addresses can't sign up. Use your employer's or college's account, or a Microsoft 365 trial tenant. Start a **Pro trial** from the Service account menu.

## 1. Architecture

```text
 Your laptop                                       Microsoft cloud
┌──────────────────────────────────┐            ┌──────────────────────────────────────────┐
│ SQL Server: RetailDW             │            │ Power BI Service                          │
│        ▲                         │ outbound   │  Workspace "Retail Analytics [DEV]"       │
│        │ SQL (pbi_reader)        │  HTTPS 443 │   ├─ Semantic model (refresh 07:00 IST)   │
│ On-premises data gateway ────────┼───────────►│   ├─ Report  ├─ Dashboard                 │
│ (standard mode, Windows service) │  (Azure    │   └─ App "Retail Sales" ──► business users │
└──────────────────────────────────┘  Relay)    └──────────────────────────────────────────┘
```

The gateway opens **outbound** connections only, so no inbound firewall ports are needed.

## 2. Step by step

### Step 1: Create the workspace

app.powerbi.com → **Workspaces → New workspace** → `Retail Analytics [DEV]` → license mode **Pro** (or Trial/PPU if you want deployment pipelines later).

### Step 2: Publish

Desktop → **Home → Publish** → choose the workspace. You'll get a **report** and a **semantic model** with the same name.

### Step 3: Install the on-premises data gateway (standard mode)

1. Download *On-premises data gateway* (the standard one, **not** personal mode).
2. Install → sign in with your Power BI account → **Register a new gateway** → name `GW-LAPTOP-DEV` → set a **recovery key** and store it in a password manager. You need it to restore or migrate the gateway.
3. The gateway runs as the Windows service `PBIEgwService`. If you use Windows authentication to SQL, the service account needs database access; using `pbi_reader` (SQL login) avoids that.

> [!WARNING]
> In real projects the gateway runs on an **always-on server** close to the database, ideally a cluster of 2+ for high availability, and **never** on a personal laptop. For this POC your laptop must be **awake** at refresh time.

### Step 4: Create the gateway connection

Service → ⚙ **Settings → Manage connections and gateways → New** → *On-premises*:

| Field | Value |
|---|---|
| Gateway cluster | `GW-LAPTOP-DEV` |
| Connection name | `SQL-RetailDW-DEV` |
| Type | SQL Server |
| Server | **exactly** what Desktop uses, for example `localhost` |
| Database | `RetailDW` |
| Authentication | Basic → `pbi_reader` / password |
| Privacy level | Organizational |

> [!IMPORTANT]
> The server and database text must **match the model's data source exactly**. `localhost` ≠ `LAPTOP-123` ≠ `127.0.0.1`. A mismatch causes *"You can't schedule refresh… data source not found in gateway"*.

### Step 5: Map the model and schedule the refresh

Semantic model → **⋯ → Settings**:

1. **Gateway and cloud connections** → toggle *Use an On-premises or VNet data gateway* → map to `SQL-RetailDW-DEV` → Apply.
2. **Refresh** → Configure a refresh schedule → On → Daily → time zone **(UTC+05:30) Chennai, Kolkata, Mumbai, New Delhi** → `07:00` → *Send refresh failure notifications to*: owner + a contact list → Apply.
3. Click **Refresh now** and check **Refresh history**.

### Step 6: Refresh right after the ETL (instead of a fixed time)

PowerShell with the official module, for example at the end of `load_to_sql.py` or as a scheduled task:

```powershell
Install-Module MicrosoftPowerBIMgmt -Scope CurrentUser       # once
Connect-PowerBIServiceAccount                                 # interactive sign-in
$ws = (Get-PowerBIWorkspace -Name "Retail Analytics [DEV]").Id
$ds = (Get-PowerBIDataset -WorkspaceId $ws | Where-Object Name -eq "poc05-exec-sales").Id
Invoke-PowerBIRestMethod -Method Post -Url "groups/$ws/datasets/$ds/refreshes" -Body '{"notifyOption":"MailOnFailure"}'
Invoke-PowerBIRestMethod -Method Get  -Url "groups/$ws/datasets/$ds/refreshes?`$top=1"   # status
```

In production this call is made by a **service principal** or the ADF **managed identity** (POC 12), not a person.

### Step 7: Endorse the model

Semantic model settings → **Endorsement → Promoted**. *Certified* needs admin-enabled certifiers. This tells other report builders which model is trustworthy.

### Step 8: Dashboard, alerts and subscriptions

1. Open the report → hover the **Total Sales** card → 📌 **Pin visual** → new dashboard `Retail Exec KPIs`. Pin Sales vs Budget % too.
2. On the dashboard tile → **⋯ → Manage alerts** → *Above/Below* threshold (for example Sales vs Budget % below -5%) → email.
   *Alerts only work on dashboard tiles of cards, KPIs and gauges.*
3. Report → **Subscribe → Create a subscription** → daily 08:00 → page *Overview* → you and your test users.

### Step 9: Publish an App with audiences

Workspace → **Create app**:

| Tab | Settings |
|---|---|
| Setup | Name `Retail Sales`, description, logo, theme colour |
| Content | Report (all pages) + dashboard; arrange the navigation |
| Audience | *Leadership*: all pages. *Regional managers*: hide the Product analysis page if requested. Add the Entra groups from POC 07. |

Publish → copy the app link → open it as a test user. **RLS applies** because app users are consumers, not workspace members.

### Step 10: Usage metrics

Report → **⋯ → Open usage metrics** to see views per day and per page. Use this later to justify removing unused pages.

## 3. Runbook (`docs/runbook.md`) template

| Item | Value |
|---|---|
| Workspace / App | Retail Analytics [DEV] / Retail Sales |
| Semantic model owner | (service account in production) |
| Data source | SQL `localhost` / `RetailDW`, login `pbi_reader` |
| Gateway | `GW-LAPTOP-DEV`, recovery key location: password manager entry "PBI GW" |
| Schedule | Daily 07:00 IST (after ETL ~02:00) |
| Failure contacts | … |
| Known failure causes | Laptop asleep / gateway offline / credential expired / schema change |
| How to rerun | Refresh now, or the PowerShell in step 6 |

## 4. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| "Data source not found in gateway" | Server or database text mismatch (step 4) |
| Refresh failed: "Unable to connect to the data source" | Laptop asleep, gateway service stopped (`services.msc` → restart *On-premises data gateway service*), SQL service stopped |
| "Credentials are invalid or expired" | Edit the connection → re-enter the password |
| Scheduled refresh switched itself off | Power BI disables it after **4 consecutive failures**. Fix the cause and re-enable. |
| Refresh exceeds 2 hours | Shared-capacity timeout. Use incremental refresh (POC 06) or optimise. |

## 5. Interview questions

1. **Walk me through setting up a daily refresh from an on-premises SQL Server.**
2. **Standard vs personal gateway?** Standard: shared, Import + DirectQuery, central management.
3. **Why distribute through an App rather than sharing the report?** Curated content, audiences, change control, and RLS for consumers.
4. **How would you trigger refresh after an ETL instead of at a fixed time?** REST API with a service principal or managed identity.
5. **Negative case: refresh failed overnight. What's your checklist?** History message, gateway, credentials, schema, timeout, ETL timing.

## 6. Done checklist and commit

- [ ] Refresh history shows a successful scheduled refresh
- [ ] App published with 2 audiences; RLS verified via the app as a test user
- [ ] Alert and subscription created; runbook written
- [ ] Screenshots (blur tenant names and emails before committing)

```powershell
git add docs/runbook.md screenshots/poc08-* docs
git commit -m "POC 08: publish, on-prem gateway, scheduled + API refresh, app with audiences, alerts, runbook"
```
