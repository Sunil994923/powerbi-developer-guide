# POC 00: Lab Setup and Sample Data Warehouse

| Level | Time | You build | Used by |
|---|---|---|---|
| Foundation | 2–3 hours | Local SQL Server warehouse `RetailDW` filled with realistic retail data | All other POCs |

## 1. Goal

Re-create a real company's data flow on your laptop, so every Power BI POC starts from a **database**, as it would in a job:

```text
 data/raw/*.csv          etl/load_to_sql.py         SQL Server: RetailDW                     Power BI
 (fake source system) ─► (Python ETL)        ─►   stg.*  ─►  dw.*  ─►  rpt.vw_*   ─►   Desktop / Service
                                                  (text)   (star     (views =
                                                            schema)   contract)
```

| Layer | Schema | What it holds | Who reads it |
|---|---|---|---|
| Staging | `stg` | Exact text copy of each CSV, truncated every load | ETL only |
| Warehouse | `dw` | Typed, cleaned star schema with surrogate keys and "Unknown" members | ETL, DBAs |
| Reporting | `rpt` | Views with only the columns Power BI needs | **Power BI (you)** |

## 2. Prerequisites

| Tool | Version / notes | Check |
|---|---|---|
| SQL Server | 2022 **Developer** edition (free, full features) or Express | `sqlcmd -S localhost -E -C -Q "SELECT @@VERSION"` |
| SSMS | Latest (SQL Server Management Studio) | Opens and connects to `localhost` |
| ODBC driver | **ODBC Driver 18 for SQL Server** | Listed in *ODBC Data Sources (64-bit)* → Drivers |
| Python | 3.10+ | `python --version` |
| Power BI Desktop | Latest (Microsoft Store version auto-updates) | Help → About |
| Git | Any recent | `git --version` |
| DAX Studio, Tabular Editor 2 | Free, needed from POC 04 / 07 / 09 | Appear under *External tools* ribbon |

> [!TIP]
> During SQL Server setup choose **Basic** install, then note the instance name. The default instance is `localhost`; Express installs as `localhost\SQLEXPRESS`. Every script below uses `localhost`, so change it if yours differs.

## 3. Data model you will get

```text
                     dw.DimDate (DateKey yyyymmdd)
                              │ 1
                              │
 dw.DimCustomer 1 ──── * dw.FactSales * ──── 1 dw.DimProduct ── Category (text)
                              │ *                                     │
                              │ 1                                     │
                        dw.DimStore ── RegionKey ── dw.DimRegion       │
                              │ 1                                     │
                              └──── * dw.FactBudget * ────────────────┘
                                   (month × store × category)

 dw.SecUserRegion (UserEmail → RegionKey)   used for dynamic RLS (POC 07)
 dw.EtlLoadLog    (one row per load)        used for "data as of" cards
```

| Table | Grain | Rows (default) |
|---|---|---|
| `FactSales` | One order line | ≈ 300,000 (5M for POC 06) |
| `FactBudget` | Month × store × category | ≈ 9,600 |
| `DimDate` | One day, 2023-01-01 → 2027-12-31 | 1,826 |
| `DimCustomer` / `DimProduct` / `DimStore` / `DimRegion` | One entity | 20,000 / 500 / 50 / 5 (+1 Unknown each) |

**Deliberate data problems** (so the ETL and your models have something real to handle):

- About 2% of customers have trailing spaces and lower-case segments, so the ETL must `TRIM` and standardise them.
- About 0.05% of sales lines are exact duplicates, which the ETL removes with `ROW_NUMBER()`.
- About 0.1% of sales lines reference product `P9999`, which doesn't exist. They map to the **Unknown (-1)** product.
- The budget arrives **wide** (Jan…Dec columns). The ETL unpivots it, and POC 02 does the same in Power Query.

## 4. Step by step

### Step 1: Folder and Python environment

```powershell
cd <repo-root>
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r etl/requirements.txt
```

### Step 2: Generate the CSV files

```powershell
python etl/generate_data.py                 # ~300k sales lines, takes about 10 s
# python etl/generate_data.py --rows 5000000  # big version for POC 06 / POC 10
```

Expected output:

```text
      regions:          5 rows -> data\raw\regions.csv
       stores:         50 rows -> data\raw\stores.csv
     products:        500 rows -> data\raw\products.csv
    customers:     20,000 rows -> data\raw\customers.csv
 sales_orders:    ~300,000 rows -> data\raw\sales_orders.csv
  budget_wide:        800 rows -> data\raw\budget_wide.csv
```

### Step 3: Create the database objects (run once, in order)

Open each file in SSMS and press **F5**, or use `sqlcmd` (`-E` = Windows login, `-C` = trust the local certificate):

```powershell
sqlcmd -S localhost -E -C -i sql\01_ddl\01_create_database_and_tables.sql
sqlcmd -S localhost -E -C -i sql\02_procs\01_usp_BuildDimDate.sql
sqlcmd -S localhost -E -C -i sql\02_procs\02_usp_LoadWarehouse.sql
sqlcmd -S localhost -E -C -i sql\03_views\01_rpt_views.sql
sqlcmd -S localhost -E -C -d RetailDW -Q "EXEC dw.usp_BuildDimDate '2023-01-01', '2027-12-31'"
```

### Step 4: Configure and run the ETL

```powershell
copy etl\config.example.ini etl\config.ini    # config.ini is git-ignored
python etl/load_to_sql.py
```

Expected output (timings vary):

```text
stg.Regions                5 rows     0.1s
stg.Stores                50 rows     0.0s
stg.Products             500 rows     0.1s
stg.Customers         20,000 rows     0.6s
stg.SalesOrders      300,xxx rows     9.8s
stg.BudgetWide           800 rows     0.1s
dw.usp_LoadWarehouse -> Succeeded, 300,xxx fact rows    6.2s
```

### Step 5: Create the read-only Power BI login

```powershell
sqlcmd -S localhost -E -C -i sql\03_views\02_security_reader_login.sql
```

> [!IMPORTANT]
> SQL logins only work when the server runs in **mixed authentication** mode. In SSMS, right-click the server → Properties → Security → *SQL Server and Windows Authentication mode*, then restart the SQL Server service. Change the password in the script locally and never commit a real one.

### Step 6: Verify

Run `sql/04_tests/01_data_quality_checks.sql`. You should see:

- `EtlLoadLog` with the last load **Succeeded**.
- `DwLines` slightly lower than `StgLines` (the removed duplicates).
- A small number of `UnknownRows` for Product (the `P9999` lines) and 0 for the others.
- No duplicate dimension keys and 0 missing dates.
- Sales by year rising each year (growth is built into the generator).

## 5. The code

<!-- include: etl/generate_data.py -->
**File: `etl/generate_data.py`**

```python
"""Generate a realistic (synthetic) retail dataset as CSV files.

Creates in --out (default data/raw):
  regions.csv, stores.csv, products.csv, customers.csv,
  sales_orders.csv  (order lines, with a little deliberate dirt for ETL practice),
  budget_wide.csv   (store x category x year, months as columns -> practise unpivot)

Usage:
  python etl/generate_data.py                    # ~300k sales lines
  python etl/generate_data.py --rows 5000000     # big fact for POC 06 (incremental refresh)

Only needs pandas + numpy. All data is fake; safe to commit small samples to GitHub.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

REGIONS = {
    "North": ["Delhi", "Chandigarh", "Jaipur", "Lucknow"],
    "South": ["Bengaluru", "Chennai", "Hyderabad", "Kochi"],
    "East": ["Kolkata", "Bhubaneswar", "Patna", "Guwahati"],
    "West": ["Mumbai", "Pune", "Ahmedabad", "Goa"],
    "Central": ["Bhopal", "Indore", "Nagpur", "Raipur"],
}
CATEGORIES = {
    "Electronics": (["Phones", "Laptops", "Accessories"], 9.2),   # (subcategories, log-mean price)
    "Home": (["Kitchen", "Furniture", "Decor"], 7.6),
    "Fashion": (["Men", "Women", "Kids"], 7.0),
    "Sports": (["Fitness", "Outdoor"], 7.4),
}
START, END = "2023-01-01", "2026-11-30"


def build(rows: int, seed: int):
    rng = np.random.default_rng(seed)

    # ---------------- regions + stores ----------------
    regions = pd.DataFrame({
        "RegionID": [f"R{i}" for i in range(1, 6)],
        "RegionName": list(REGIONS),
        "ManagerEmail": [f"manager.{r.lower()}@contoso.example" for r in REGIONS],
    })
    store_rows = []
    for rid, (rname, cities) in zip(regions.RegionID, REGIONS.items()):
        for j in range(10):
            store_rows.append((f"S{len(store_rows)+1:03d}", f"{cities[j % 4]} Store {j // 4 + 1}", cities[j % 4], rid))
    stores = pd.DataFrame(store_rows, columns=["StoreID", "StoreName", "City", "RegionID"])

    # ---------------- products ----------------
    prod_rows = []
    for cat, (subs, mu) in CATEGORIES.items():
        for k in range(125):
            sub = subs[k % len(subs)]
            price = round(float(rng.lognormal(mu, 0.45)), 2)
            cost = round(price * float(rng.uniform(0.55, 0.80)), 2)
            prod_rows.append((f"P{len(prod_rows)+1:04d}", f"{sub} Item {k+1:03d}", sub, cat, price, cost))
    products = pd.DataFrame(prod_rows, columns=["ProductID", "ProductName", "Subcategory", "Category", "ListPrice", "UnitCost"])

    # ---------------- customers (with some dirt) ----------------
    n_cust = 20_000
    city_region = {c: r for r, cs in zip(regions.RegionID, REGIONS.values()) for c in cs}
    all_cities = list(city_region)
    customers = pd.DataFrame({
        "CustomerID": [f"C{i:05d}" for i in range(1, n_cust + 1)],
        "CustomerName": [f"Customer {i:05d}" for i in range(1, n_cust + 1)],
        "Segment": rng.choice(["Consumer", "Corporate", "Small Business"], n_cust, p=[0.6, 0.25, 0.15]),
        "City": rng.choice(all_cities, n_cust),
    })
    customers["RegionID"] = customers.City.map(city_region)
    dirty = rng.random(n_cust) < 0.02                       # 2%: trailing spaces + lower-case segment
    customers.loc[dirty, "CustomerName"] += "  "
    customers.loc[dirty, "Segment"] = customers.loc[dirty, "Segment"].str.lower()

    # ---------------- orders -> order lines ----------------
    dates = pd.date_range(START, END, freq="D")
    t = (dates - dates[0]).days.to_numpy() / 365.25
    season = 1 + 0.25 * np.sin(2 * np.pi * (dates.dayofyear.to_numpy() - 80) / 365.25)
    festive = np.where(dates.month.isin([10, 11]), 1.35, 1.0)        # Diwali season boost
    weekend = np.where(dates.dayofweek >= 5, 1.2, 1.0)
    w = (1 + 0.22 * t) * season * festive * weekend
    n_orders = max(1, int(rows / 1.9))                          # avg 1.9 lines per order
    order_dates = rng.choice(dates.to_numpy(), n_orders, p=w / w.sum())
    order_dates.sort()

    cust_idx = rng.integers(0, n_cust, n_orders)
    cust_region = customers.RegionID.to_numpy()[cust_idx]
    store_ids = np.empty(n_orders, dtype=object)
    for rid in regions.RegionID:                              # 85% buy in their own region
        m = cust_region == rid
        own = stores.StoreID[stores.RegionID == rid].to_numpy()
        pick = rng.choice(own, m.sum())
        other = rng.random(m.sum()) < 0.15
        pick[other] = rng.choice(stores.StoreID.to_numpy(), other.sum())
        store_ids[m] = pick

    lines_per = rng.choice([1, 2, 3, 4], n_orders, p=[0.45, 0.30, 0.15, 0.10])
    oi = np.repeat(np.arange(n_orders), lines_per)
    n = len(oi)
    line_no = pd.Series(oi).groupby(oi).cumcount().to_numpy() + 1

    pop = 1 / np.arange(1, len(products) + 1) ** 0.8          # a few best-sellers, long tail
    prod_idx = rng.permutation(len(products))[rng.choice(len(products), n, p=pop / pop.sum())]
    qty = rng.choice([1, 2, 3, 4, 5], n, p=[0.55, 0.22, 0.12, 0.07, 0.04])
    disc = rng.choice([0, 0, 0, 0.05, 0.10, 0.15], n)
    ship_lag = rng.integers(1, 8, n_orders)                    # one ship date per order
    od = pd.to_datetime(order_dates[oi])
    sd = od + pd.to_timedelta(ship_lag[oi], unit="D")

    sales = pd.DataFrame({
        "OrderID": [f"SO{i+1:08d}" for i in oi],
        "OrderLine": line_no,
        "OrderDate": od.strftime("%Y-%m-%d"),
        "ShipDate": sd.strftime("%Y-%m-%d"),
        "CustomerID": customers.CustomerID.to_numpy()[cust_idx][oi],
        "ProductID": products.ProductID.to_numpy()[prod_idx],
        "StoreID": store_ids[oi],
        "Quantity": qty,
        "UnitPrice": products.ListPrice.to_numpy()[prod_idx],
        "Discount": disc,
    })
    # deliberate data-quality issues for ETL / modeling practice
    orphan = rng.random(n) < 0.001
    sales.loc[orphan, "ProductID"] = "P9999"                 # product not in master -> Unknown member
    dupes = sales.sample(frac=0.0005, random_state=seed)      # duplicate lines -> ETL must de-duplicate
    sales = pd.concat([sales, dupes]).sort_values(["OrderID", "OrderLine"], kind="stable")

    # ---------------- budget (wide: months as columns) ----------------
    clean = sales[sales.ProductID != "P9999"]
    tmp = clean.merge(products[["ProductID", "Category"]], on="ProductID")
    tmp["Amount"] = tmp.Quantity * tmp.UnitPrice * (1 - tmp.Discount)
    tmp["Year"] = tmp.OrderDate.str[:4].astype(int)
    tmp["Month"] = tmp.OrderDate.str[5:7].astype(int)
    act = tmp.groupby(["StoreID", "Category", "Year", "Month"]).Amount.sum().unstack("Month")
    act = act.reindex(columns=range(1, 13)).ffill(axis=1).fillna(0)  # Dec-2026 has no actuals -> copy Nov
    budget = (act * rng.normal(1.05, 0.08, act.shape)).round(-2)
    budget.columns = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    budget = budget.reset_index()

    return {"regions": regions, "stores": stores, "products": products, "customers": customers,
            "sales_orders": sales, "budget_wide": budget}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rows", type=int, default=300_000, help="approx. number of sales lines")
    ap.add_argument("--out", default="data/raw")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, df in build(a.rows, a.seed).items():
        df.to_csv(out / f"{name}.csv", index=False)
        print(f"{name:>13}: {len(df):>10,} rows -> {out / (name + '.csv')}")


if __name__ == "__main__":
    main()
```
<!-- /include -->

<!-- include: etl/load_to_sql.py -->
**File: `etl/load_to_sql.py`**

```python
"""Load the CSVs from data/raw into SQL Server staging, then run the warehouse load procedure.

    python etl/load_to_sql.py                 # uses etl/config.ini (copy from config.example.ini)

Steps:  CSV -> stg.* (TRUNCATE + bulk insert)  ->  EXEC dw.usp_LoadWarehouse  (stg -> dw)
Needs:  pip install pandas pyodbc   +   "ODBC Driver 18 for SQL Server"
"""
import configparser
import sys
import time
from pathlib import Path

import pandas as pd
import pyodbc

ROOT = Path(__file__).resolve().parents[1]
FILES = {  # staging table : csv file
    "stg.Regions": "regions.csv",
    "stg.Stores": "stores.csv",
    "stg.Products": "products.csv",
    "stg.Customers": "customers.csv",
    "stg.SalesOrders": "sales_orders.csv",
    "stg.BudgetWide": "budget_wide.csv",
}
BATCH = 50_000


def connection_string() -> str:
    cfg = configparser.ConfigParser()
    path = ROOT / "etl" / "config.ini"
    if not path.exists():
        sys.exit("Missing etl/config.ini - copy etl/config.example.ini and edit it.")
    cfg.read(path)
    c = cfg["sql"]
    auth = ("Trusted_Connection=yes;" if c.get("auth", "windows") == "windows"
            else f"UID={c['user']};PWD={c['password']};")
    return (f"DRIVER={{{c.get('driver', 'ODBC Driver 18 for SQL Server')}}};SERVER={c['server']};"
            f"DATABASE={c['database']};{auth}Encrypt=yes;TrustServerCertificate=yes;")


def load_stage(cur, table: str, csv: Path) -> int:
    df = pd.read_csv(csv, dtype=str, keep_default_na=False)   # staging is all text: no silent type changes
    cols = ", ".join(f"[{c}]" for c in df.columns)
    marks = ", ".join("?" * len(df.columns))
    rows = list(df.itertuples(index=False, name=None))
    cur.execute(f"TRUNCATE TABLE {table}")
    for i in range(0, len(rows), BATCH):
        cur.executemany(f"INSERT INTO {table} ({cols}) VALUES ({marks})", rows[i:i + BATCH])
    return len(rows)


def main():
    raw = ROOT / "data" / "raw"
    with pyodbc.connect(connection_string(), autocommit=False) as cn:
        cur = cn.cursor()
        cur.fast_executemany = True
        for table, file in FILES.items():
            t0 = time.time()
            n = load_stage(cur, table, raw / file)
            cn.commit()
            print(f"{table:<17} {n:>10,} rows  {time.time() - t0:6.1f}s")
        t0 = time.time()
        cur.execute("EXEC dw.usp_LoadWarehouse")
        cn.commit()
        cur.execute("SELECT TOP 1 [Status], SalesRows FROM dw.EtlLoadLog ORDER BY LoadId DESC")
        status, rows = cur.fetchone()
        print(f"dw.usp_LoadWarehouse -> {status}, {rows:,} fact rows  {time.time() - t0:6.1f}s")


if __name__ == "__main__":
    main()
```
<!-- /include -->

<!-- include: sql/01_ddl/01_create_database_and_tables.sql -->
**File: `sql/01_ddl/01_create_database_and_tables.sql`**

```sql
/* =====================================================================
   RetailDW - database, schemas and tables
   Layers:  stg (raw text copies)  ->  dw (typed star schema)  ->  rpt (views for Power BI)
   Run in SSMS against your local SQL Server instance. Safe to re-run.
   ===================================================================== */
IF DB_ID('RetailDW') IS NULL CREATE DATABASE RetailDW;
GO
USE RetailDW;
GO
IF SCHEMA_ID('stg') IS NULL EXEC('CREATE SCHEMA stg');
IF SCHEMA_ID('dw')  IS NULL EXEC('CREATE SCHEMA dw');
IF SCHEMA_ID('rpt') IS NULL EXEC('CREATE SCHEMA rpt');
GO

/* ---------- STAGING: everything as text, exactly like the CSV ---------- */
DROP TABLE IF EXISTS stg.Regions, stg.Stores, stg.Products, stg.Customers, stg.SalesOrders, stg.BudgetWide;
CREATE TABLE stg.Regions    (RegionID nvarchar(20), RegionName nvarchar(100), ManagerEmail nvarchar(200));
CREATE TABLE stg.Stores     (StoreID nvarchar(20), StoreName nvarchar(100), City nvarchar(100), RegionID nvarchar(20));
CREATE TABLE stg.Products   (ProductID nvarchar(20), ProductName nvarchar(200), Subcategory nvarchar(100),
                             Category nvarchar(100), ListPrice nvarchar(30), UnitCost nvarchar(30));
CREATE TABLE stg.Customers  (CustomerID nvarchar(20), CustomerName nvarchar(200), Segment nvarchar(50),
                             City nvarchar(100), RegionID nvarchar(20));
CREATE TABLE stg.SalesOrders(OrderID nvarchar(20), OrderLine nvarchar(10), OrderDate nvarchar(20), ShipDate nvarchar(20),
                             CustomerID nvarchar(20), ProductID nvarchar(20), StoreID nvarchar(20),
                             Quantity nvarchar(10), UnitPrice nvarchar(30), Discount nvarchar(10));
CREATE TABLE stg.BudgetWide (StoreID nvarchar(20), Category nvarchar(100), [Year] nvarchar(10),
                             Jan nvarchar(30), Feb nvarchar(30), Mar nvarchar(30), Apr nvarchar(30), May nvarchar(30), Jun nvarchar(30),
                             Jul nvarchar(30), Aug nvarchar(30), Sep nvarchar(30), Oct nvarchar(30), Nov nvarchar(30), [Dec] nvarchar(30));
GO

/* ---------- WAREHOUSE: typed star schema ---------- */
IF OBJECT_ID('dw.DimDate') IS NULL
CREATE TABLE dw.DimDate (
    DateKey           int         NOT NULL PRIMARY KEY,      -- yyyymmdd
    [Date]            date        NOT NULL UNIQUE,
    [Year]            smallint    NOT NULL,
    QuarterNumber     tinyint     NOT NULL,
    [Quarter]         char(2)     NOT NULL,                  -- Q1..Q4
    MonthNumber       tinyint     NOT NULL,
    [MonthName]       varchar(10) NOT NULL,
    MonthShort        char(3)     NOT NULL,
    YearMonth         int         NOT NULL,                  -- yyyymm (sort key)
    MonthStartDate    date        NOT NULL,
    FiscalYear        varchar(6)  NOT NULL,                  -- FY2027 = Apr-2026 .. Mar-2027
    FiscalMonthNumber tinyint     NOT NULL,                  -- April = 1
    [DayOfWeek]       tinyint     NOT NULL,                  -- Monday = 1
    [DayName]         varchar(10) NOT NULL,
    IsWeekend         bit         NOT NULL
);

IF OBJECT_ID('dw.DimRegion') IS NULL
CREATE TABLE dw.DimRegion (RegionKey int IDENTITY(1,1) PRIMARY KEY, RegionID nvarchar(20) NOT NULL UNIQUE,
                           RegionName nvarchar(100) NOT NULL, ManagerEmail nvarchar(200) NULL);
IF OBJECT_ID('dw.DimStore') IS NULL
CREATE TABLE dw.DimStore  (StoreKey int IDENTITY(1,1) PRIMARY KEY, StoreID nvarchar(20) NOT NULL UNIQUE,
                           StoreName nvarchar(100) NOT NULL, City nvarchar(100) NULL, RegionKey int NOT NULL);
IF OBJECT_ID('dw.DimProduct') IS NULL
CREATE TABLE dw.DimProduct(ProductKey int IDENTITY(1,1) PRIMARY KEY, ProductID nvarchar(20) NOT NULL UNIQUE,
                           ProductName nvarchar(200) NOT NULL, Subcategory nvarchar(100) NOT NULL, Category nvarchar(100) NOT NULL,
                           ListPrice decimal(12,2) NULL, UnitCost decimal(12,2) NULL);
IF OBJECT_ID('dw.DimCustomer') IS NULL
CREATE TABLE dw.DimCustomer(CustomerKey int IDENTITY(1,1) PRIMARY KEY, CustomerID nvarchar(20) NOT NULL UNIQUE,
                           CustomerName nvarchar(200) NOT NULL, Segment nvarchar(50) NOT NULL, City nvarchar(100) NULL,
                           RegionName nvarchar(100) NULL);

IF OBJECT_ID('dw.FactSales') IS NULL
CREATE TABLE dw.FactSales (
    SalesKey     bigint IDENTITY(1,1) PRIMARY KEY,
    OrderID      nvarchar(20)  NOT NULL,
    OrderLine    smallint      NOT NULL,
    OrderDateKey int           NOT NULL,
    ShipDateKey  int           NOT NULL,
    CustomerKey  int           NOT NULL,
    ProductKey   int           NOT NULL,
    StoreKey     int           NOT NULL,
    Quantity     int           NOT NULL,
    UnitPrice    decimal(12,2) NOT NULL,
    Discount     decimal(4,2)  NOT NULL,
    SalesAmount  decimal(14,2) NOT NULL,
    CostAmount   decimal(14,2) NOT NULL,
    LoadedAt     datetime2(0)  NOT NULL DEFAULT SYSDATETIME()
);
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_FactSales_OrderDateKey')
    CREATE INDEX IX_FactSales_OrderDateKey ON dw.FactSales(OrderDateKey)
    INCLUDE (ProductKey, StoreKey, CustomerKey, SalesAmount, CostAmount, Quantity);   -- helps incremental refresh + DirectQuery

IF OBJECT_ID('dw.FactBudget') IS NULL
CREATE TABLE dw.FactBudget (MonthDateKey int NOT NULL, StoreKey int NOT NULL, Category nvarchar(100) NOT NULL,
                            BudgetAmount decimal(14,2) NOT NULL);

/* security mapping for dynamic RLS (POC 07) and ETL audit log */
IF OBJECT_ID('dw.SecUserRegion') IS NULL
CREATE TABLE dw.SecUserRegion (UserEmail nvarchar(200) NOT NULL, RegionKey int NOT NULL,
                               CONSTRAINT PK_SecUserRegion PRIMARY KEY (UserEmail, RegionKey));
IF OBJECT_ID('dw.EtlLoadLog') IS NULL
CREATE TABLE dw.EtlLoadLog (LoadId int IDENTITY(1,1) PRIMARY KEY, StartedAt datetime2(0) NOT NULL,
                            FinishedAt datetime2(0) NULL, SalesRows int NULL, [Status] varchar(20) NOT NULL,
                            ErrorMessage nvarchar(4000) NULL);
GO
```
<!-- /include -->

<!-- include: sql/02_procs/01_usp_BuildDimDate.sql -->
**File: `sql/02_procs/01_usp_BuildDimDate.sql`**

```sql
/* Builds the calendar dimension. Re-runnable.
   EXEC dw.usp_BuildDimDate @StartDate = '2023-01-01', @EndDate = '2027-12-31';  */
USE RetailDW;
GO
CREATE OR ALTER PROCEDURE dw.usp_BuildDimDate
    @StartDate date = '2023-01-01',
    @EndDate   date = '2027-12-31'
AS
BEGIN
    SET NOCOUNT ON;
    TRUNCATE TABLE dw.DimDate;

    WITH n AS (
        SELECT TOP (DATEDIFF(DAY, @StartDate, @EndDate) + 1)
               ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) - 1 AS i
        FROM sys.all_objects a CROSS JOIN sys.all_objects b
    ), d AS (
        SELECT DATEADD(DAY, i, @StartDate) AS dt FROM n
    )
    INSERT dw.DimDate (DateKey, [Date], [Year], QuarterNumber, [Quarter], MonthNumber, [MonthName], MonthShort,
                       YearMonth, MonthStartDate, FiscalYear, FiscalMonthNumber, [DayOfWeek], [DayName], IsWeekend)
    SELECT  YEAR(dt) * 10000 + MONTH(dt) * 100 + DAY(dt),
            dt,
            YEAR(dt),
            DATEPART(QUARTER, dt),
            CONCAT('Q', DATEPART(QUARTER, dt)),
            MONTH(dt),
            DATENAME(MONTH, dt),
            LEFT(DATENAME(MONTH, dt), 3),
            YEAR(dt) * 100 + MONTH(dt),
            DATEFROMPARTS(YEAR(dt), MONTH(dt), 1),
            CONCAT('FY', CASE WHEN MONTH(dt) >= 4 THEN YEAR(dt) + 1 ELSE YEAR(dt) END),
            (MONTH(dt) + 8) % 12 + 1,
            DATEDIFF(DAY, '19000101', dt) % 7 + 1,          -- 1900-01-01 was a Monday -> independent of @@DATEFIRST
            DATENAME(WEEKDAY, dt),
            CASE WHEN DATEDIFF(DAY, '19000101', dt) % 7 >= 5 THEN 1 ELSE 0 END
    FROM d;
END
GO
```
<!-- /include -->

<!-- include: sql/02_procs/02_usp_LoadWarehouse.sql -->
**File: `sql/02_procs/02_usp_LoadWarehouse.sql`**

```sql
/* Loads stg -> dw: cleans text, converts types, maps business keys to surrogate keys,
   de-duplicates sales lines, unpivots the budget, refreshes the RLS mapping, writes an audit row.
   Called by etl/load_to_sql.py after staging is filled.   EXEC dw.usp_LoadWarehouse;   */
USE RetailDW;
GO
CREATE OR ALTER PROCEDURE dw.usp_LoadWarehouse
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    DECLARE @LoadId int;
    INSERT dw.EtlLoadLog (StartedAt, [Status]) VALUES (SYSDATETIME(), 'Running');
    SET @LoadId = SCOPE_IDENTITY();

    BEGIN TRY
        BEGIN TRAN;

        /* 1. "Unknown" members (key -1) so fact rows never lose their dimension */
        IF NOT EXISTS (SELECT 1 FROM dw.DimRegion WHERE RegionKey = -1)
        BEGIN SET IDENTITY_INSERT dw.DimRegion ON;
              INSERT dw.DimRegion (RegionKey, RegionID, RegionName) VALUES (-1, 'UNK', 'Unknown');
              SET IDENTITY_INSERT dw.DimRegion OFF; END
        IF NOT EXISTS (SELECT 1 FROM dw.DimStore WHERE StoreKey = -1)
        BEGIN SET IDENTITY_INSERT dw.DimStore ON;
              INSERT dw.DimStore (StoreKey, StoreID, StoreName, RegionKey) VALUES (-1, 'UNK', 'Unknown', -1);
              SET IDENTITY_INSERT dw.DimStore OFF; END
        IF NOT EXISTS (SELECT 1 FROM dw.DimProduct WHERE ProductKey = -1)
        BEGIN SET IDENTITY_INSERT dw.DimProduct ON;
              INSERT dw.DimProduct (ProductKey, ProductID, ProductName, Subcategory, Category) VALUES (-1, 'UNK', 'Unknown', 'Unknown', 'Unknown');
              SET IDENTITY_INSERT dw.DimProduct OFF; END
        IF NOT EXISTS (SELECT 1 FROM dw.DimCustomer WHERE CustomerKey = -1)
        BEGIN SET IDENTITY_INSERT dw.DimCustomer ON;
              INSERT dw.DimCustomer (CustomerKey, CustomerID, CustomerName, Segment) VALUES (-1, 'UNK', 'Unknown', 'Unknown');
              SET IDENTITY_INSERT dw.DimCustomer OFF; END

        /* 2. Dimensions: upsert on the business key (surrogate keys stay stable between loads) */
        MERGE dw.DimRegion AS t
        USING (SELECT TRIM(RegionID) AS RegionID, TRIM(RegionName) AS RegionName, LOWER(TRIM(ManagerEmail)) AS ManagerEmail
               FROM stg.Regions) AS s
        ON t.RegionID = s.RegionID
        WHEN MATCHED THEN UPDATE SET RegionName = s.RegionName, ManagerEmail = s.ManagerEmail
        WHEN NOT MATCHED THEN INSERT (RegionID, RegionName, ManagerEmail) VALUES (s.RegionID, s.RegionName, s.ManagerEmail);

        MERGE dw.DimStore AS t
        USING (SELECT TRIM(s.StoreID) AS StoreID, TRIM(s.StoreName) AS StoreName, TRIM(s.City) AS City,
                      COALESCE(r.RegionKey, -1) AS RegionKey
               FROM stg.Stores s LEFT JOIN dw.DimRegion r ON r.RegionID = TRIM(s.RegionID)) AS s
        ON t.StoreID = s.StoreID
        WHEN MATCHED THEN UPDATE SET StoreName = s.StoreName, City = s.City, RegionKey = s.RegionKey
        WHEN NOT MATCHED THEN INSERT (StoreID, StoreName, City, RegionKey) VALUES (s.StoreID, s.StoreName, s.City, s.RegionKey);

        MERGE dw.DimProduct AS t
        USING (SELECT TRIM(ProductID) AS ProductID, TRIM(ProductName) AS ProductName, TRIM(Subcategory) AS Subcategory,
                      TRIM(Category) AS Category, TRY_CAST(ListPrice AS decimal(12,2)) AS ListPrice,
                      TRY_CAST(UnitCost AS decimal(12,2)) AS UnitCost
               FROM stg.Products) AS s
        ON t.ProductID = s.ProductID
        WHEN MATCHED THEN UPDATE SET ProductName = s.ProductName, Subcategory = s.Subcategory, Category = s.Category,
                                     ListPrice = s.ListPrice, UnitCost = s.UnitCost
        WHEN NOT MATCHED THEN INSERT (ProductID, ProductName, Subcategory, Category, ListPrice, UnitCost)
                              VALUES (s.ProductID, s.ProductName, s.Subcategory, s.Category, s.ListPrice, s.UnitCost);

        MERGE dw.DimCustomer AS t
        USING (SELECT TRIM(c.CustomerID) AS CustomerID,
                      TRIM(c.CustomerName) AS CustomerName,                 -- fixes trailing spaces
                      CASE LOWER(TRIM(c.Segment))                           -- fixes inconsistent casing
                           WHEN 'consumer' THEN 'Consumer' WHEN 'corporate' THEN 'Corporate'
                           WHEN 'small business' THEN 'Small Business' ELSE 'Unknown' END AS Segment,
                      TRIM(c.City) AS City, r.RegionName
               FROM stg.Customers c LEFT JOIN dw.DimRegion r ON r.RegionID = TRIM(c.RegionID)) AS s
        ON t.CustomerID = s.CustomerID
        WHEN MATCHED THEN UPDATE SET CustomerName = s.CustomerName, Segment = s.Segment, City = s.City, RegionName = s.RegionName
        WHEN NOT MATCHED THEN INSERT (CustomerID, CustomerName, Segment, City, RegionName)
                              VALUES (s.CustomerID, s.CustomerName, s.Segment, s.City, s.RegionName);

        /* 3. Fact sales: full reload, de-duplicated, keys looked up, amounts calculated */
        TRUNCATE TABLE dw.FactSales;
        WITH src AS (
            SELECT so.*, ROW_NUMBER() OVER (PARTITION BY TRIM(so.OrderID), so.OrderLine ORDER BY (SELECT NULL)) AS rn
            FROM stg.SalesOrders so
        )
        INSERT dw.FactSales (OrderID, OrderLine, OrderDateKey, ShipDateKey, CustomerKey, ProductKey, StoreKey,
                             Quantity, UnitPrice, Discount, SalesAmount, CostAmount)
        SELECT  TRIM(s.OrderID),
                TRY_CAST(s.OrderLine AS smallint),
                YEAR(x.od) * 10000 + MONTH(x.od) * 100 + DAY(x.od),
                YEAR(x.sd) * 10000 + MONTH(x.sd) * 100 + DAY(x.sd),
                COALESCE(c.CustomerKey, -1),
                COALESCE(p.ProductKey, -1),
                COALESCE(st.StoreKey, -1),
                x.qty, x.price, x.disc,
                ROUND(x.qty * x.price * (1 - x.disc), 2),
                ROUND(x.qty * COALESCE(p.UnitCost, 0), 2)
        FROM src s
        CROSS APPLY (SELECT TRY_CONVERT(date, s.OrderDate, 23) AS od,
                            TRY_CONVERT(date, s.ShipDate, 23)  AS sd,
                            TRY_CAST(s.Quantity  AS int)           AS qty,
                            TRY_CAST(s.UnitPrice AS decimal(12,2)) AS price,
                            TRY_CAST(s.Discount  AS decimal(4,2))  AS disc) x
        LEFT JOIN dw.DimCustomer c  ON c.CustomerID = TRIM(s.CustomerID)
        LEFT JOIN dw.DimProduct  p  ON p.ProductID  = TRIM(s.ProductID)
        LEFT JOIN dw.DimStore    st ON st.StoreID   = TRIM(s.StoreID)
        WHERE s.rn = 1 AND x.od IS NOT NULL AND x.sd IS NOT NULL
          AND x.qty IS NOT NULL AND x.price IS NOT NULL AND x.disc IS NOT NULL;

        DECLARE @SalesRows int = @@ROWCOUNT;

        /* 4. Budget: unpivot 12 month columns -> one row per month */
        TRUNCATE TABLE dw.FactBudget;
        INSERT dw.FactBudget (MonthDateKey, StoreKey, Category, BudgetAmount)
        SELECT TRY_CAST(b.[Year] AS int) * 10000 + m.MonthNo * 100 + 1,
               COALESCE(st.StoreKey, -1),
               TRIM(b.Category),
               TRY_CAST(m.Amount AS decimal(14,2))
        FROM stg.BudgetWide b
        CROSS APPLY (VALUES (1, b.Jan), (2, b.Feb), (3, b.Mar), (4, b.Apr), (5, b.May), (6, b.Jun),
                            (7, b.Jul), (8, b.Aug), (9, b.Sep), (10, b.Oct), (11, b.Nov), (12, b.[Dec])) AS m (MonthNo, Amount)
        LEFT JOIN dw.DimStore st ON st.StoreID = TRIM(b.StoreID)
        WHERE TRY_CAST(m.Amount AS decimal(14,2)) IS NOT NULL AND TRY_CAST(b.[Year] AS int) IS NOT NULL;

        /* 5. RLS mapping: each regional manager -> their region (POC 07) */
        DELETE dw.SecUserRegion WHERE UserEmail LIKE 'manager.%@contoso.example';
        INSERT dw.SecUserRegion (UserEmail, RegionKey)
        SELECT ManagerEmail, RegionKey FROM dw.DimRegion WHERE RegionKey > 0 AND ManagerEmail IS NOT NULL;

        COMMIT;
        UPDATE dw.EtlLoadLog SET FinishedAt = SYSDATETIME(), SalesRows = @SalesRows, [Status] = 'Succeeded' WHERE LoadId = @LoadId;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        UPDATE dw.EtlLoadLog SET FinishedAt = SYSDATETIME(), [Status] = 'Failed', ErrorMessage = ERROR_MESSAGE() WHERE LoadId = @LoadId;
        THROW;
    END CATCH
END
GO
```
<!-- /include -->

<!-- include: sql/03_views/01_rpt_views.sql -->
**File: `sql/03_views/01_rpt_views.sql`**

```sql
/* Reporting views = the contract between the warehouse and Power BI.
   Power BI connects ONLY to the rpt schema. Rename/restructure dw tables freely; keep these views stable. */
USE RetailDW;
GO
CREATE OR ALTER VIEW rpt.vw_DimDate AS
SELECT DateKey, [Date], [Year], QuarterNumber, [Quarter], MonthNumber, [MonthName], MonthShort, YearMonth,
       MonthStartDate, FiscalYear, FiscalMonthNumber, [DayOfWeek], [DayName], IsWeekend
FROM dw.DimDate;
GO
CREATE OR ALTER VIEW rpt.vw_DimProduct AS
SELECT ProductKey, ProductID, ProductName, Subcategory, Category, ListPrice
FROM dw.DimProduct;                                   -- UnitCost deliberately not exposed
GO
CREATE OR ALTER VIEW rpt.vw_DimCategory AS            -- conformed dimension shared by Sales (via Product) and Budget
SELECT DISTINCT Category FROM dw.DimProduct;
GO
CREATE OR ALTER VIEW rpt.vw_DimCustomer AS
SELECT CustomerKey, CustomerID, CustomerName, Segment, City, RegionName AS CustomerRegion
FROM dw.DimCustomer;
GO
CREATE OR ALTER VIEW rpt.vw_DimStore AS               -- region is denormalised into the store (star, not snowflake)
SELECT s.StoreKey, s.StoreID, s.StoreName, s.City, s.RegionKey, r.RegionName AS Region
FROM dw.DimStore s JOIN dw.DimRegion r ON r.RegionKey = s.RegionKey;
GO
CREATE OR ALTER VIEW rpt.vw_FactSales AS
SELECT f.OrderID, f.OrderLine, f.OrderDateKey, f.ShipDateKey, f.CustomerKey, f.ProductKey, f.StoreKey,
       f.Quantity, f.UnitPrice, f.Discount, f.SalesAmount, f.CostAmount,
       CAST(d.[Date] AS datetime) AS OrderDate,      -- datetime column used by incremental refresh (POC 06)
       CAST(f.LoadedAt AS datetime) AS LoadedAt      -- "detect data changes" column (POC 06)
FROM dw.FactSales f JOIN dw.DimDate d ON d.DateKey = f.OrderDateKey;
GO
CREATE OR ALTER VIEW rpt.vw_AggSalesDaily AS          -- aggregation table for the composite model (POC 10)
SELECT f.OrderDateKey, f.StoreKey, p.Category,
       SUM(f.SalesAmount) AS SalesAmount, SUM(f.CostAmount) AS CostAmount,
       SUM(f.Quantity) AS Quantity, COUNT_BIG(*) AS SalesRows
FROM dw.FactSales f JOIN dw.DimProduct p ON p.ProductKey = f.ProductKey
GROUP BY f.OrderDateKey, f.StoreKey, p.Category;
GO
CREATE OR ALTER VIEW rpt.vw_FactBudget AS
SELECT MonthDateKey, StoreKey, Category, BudgetAmount FROM dw.FactBudget;
GO
CREATE OR ALTER VIEW rpt.vw_SecUserRegion AS
SELECT UserEmail, RegionKey FROM dw.SecUserRegion;
GO
CREATE OR ALTER VIEW rpt.vw_LastLoad AS               -- "data as of" card on reports
SELECT TOP (1) FinishedAt AS LastLoadedAt, SalesRows
FROM dw.EtlLoadLog WHERE [Status] = 'Succeeded' ORDER BY LoadId DESC;
GO
```
<!-- /include -->

<!-- include: sql/03_views/02_security_reader_login.sql -->
**File: `sql/03_views/02_security_reader_login.sql`**

```sql
/* Least-privilege account for Power BI (used by Desktop, the gateway and the Service).
   Replace the password locally - NEVER commit a real password.
   SQL authentication must be enabled: SSMS > Server properties > Security > "SQL Server and Windows Authentication mode",
   then restart the SQL Server service. (Or skip this and use Windows authentication.) */
USE [master];
GO
IF SUSER_ID('pbi_reader') IS NULL
    CREATE LOGIN pbi_reader WITH PASSWORD = 'ChangeMe_Local#2026', CHECK_POLICY = ON;
GO
USE RetailDW;
GO
IF USER_ID('pbi_reader') IS NULL
    CREATE USER pbi_reader FOR LOGIN pbi_reader;
GRANT SELECT ON SCHEMA::rpt TO pbi_reader;       -- can read the views ...
DENY  SELECT ON SCHEMA::dw  TO pbi_reader;       -- ... but not the tables behind them
DENY  SELECT ON SCHEMA::stg TO pbi_reader;
GO
```
<!-- /include -->

<!-- include: sql/04_tests/01_data_quality_checks.sql -->
**File: `sql/04_tests/01_data_quality_checks.sql`**

```sql
/* Data-quality + reconciliation checks. Run after every load; compare results with Power BI cards. */
USE RetailDW;
GO
-- 1. Last load status
SELECT TOP (5) * FROM dw.EtlLoadLog ORDER BY LoadId DESC;

-- 2. Row counts: staging vs warehouse (difference = removed duplicates / bad rows)
SELECT (SELECT COUNT(*) FROM stg.SalesOrders) AS StgLines,
       (SELECT COUNT(*) FROM dw.FactSales)    AS DwLines;

-- 3. Fact rows mapped to "Unknown" members (should be tiny; investigate if it grows)
SELECT 'Product'  AS Dim, COUNT(*) AS UnknownRows FROM dw.FactSales WHERE ProductKey  = -1 UNION ALL
SELECT 'Customer',        COUNT(*)                FROM dw.FactSales WHERE CustomerKey = -1 UNION ALL
SELECT 'Store',           COUNT(*)                FROM dw.FactSales WHERE StoreKey    = -1;

-- 4. Duplicate business keys in dimensions (must return 0 rows -> 1:* relationships in Power BI)
SELECT ProductID, COUNT(*) AS Cnt FROM dw.DimProduct GROUP BY ProductID HAVING COUNT(*) > 1;

-- 5. Fact dates outside the calendar (time intelligence would break)
SELECT COUNT(*) AS MissingDates FROM dw.FactSales f
WHERE NOT EXISTS (SELECT 1 FROM dw.DimDate d WHERE d.DateKey = f.OrderDateKey);

-- 6. RECONCILIATION: totals by year (must equal the Power BI matrix Year x [Total Sales])
SELECT d.[Year], SUM(f.SalesAmount) AS Sales, SUM(f.CostAmount) AS Cost,
       SUM(f.SalesAmount - f.CostAmount) AS Margin, COUNT(DISTINCT f.OrderID) AS Orders
FROM rpt.vw_FactSales f JOIN rpt.vw_DimDate d ON d.DateKey = f.OrderDateKey
GROUP BY d.[Year] ORDER BY d.[Year];

-- 7. RECONCILIATION: sales vs budget by region for one fiscal year
SELECT s.Region,
       SUM(f.SalesAmount) AS Sales,
       (SELECT SUM(b.BudgetAmount) FROM rpt.vw_FactBudget b JOIN rpt.vw_DimStore s2 ON s2.StoreKey = b.StoreKey
         JOIN rpt.vw_DimDate d2 ON d2.DateKey = b.MonthDateKey
        WHERE s2.Region = s.Region AND d2.FiscalYear = 'FY2026') AS Budget
FROM rpt.vw_FactSales f
JOIN rpt.vw_DimStore s ON s.StoreKey = f.StoreKey
JOIN rpt.vw_DimDate  d ON d.DateKey  = f.OrderDateKey
WHERE d.FiscalYear = 'FY2026'
GROUP BY s.Region ORDER BY s.Region;
```
<!-- /include -->

## 6. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Data source name not found and no default driver specified` | ODBC Driver 18 not installed, or a different version | Install Driver 18, or set `driver = ODBC Driver 17 for SQL Server` in `config.ini` |
| `SSL Provider: The certificate chain was issued by an authority that is not trusted` | Driver 18 encrypts by default; the local server has a self-signed certificate | Already handled by `TrustServerCertificate=yes`; for `sqlcmd` add `-C` |
| `Login failed for user` | Wrong instance name or authentication mode | Check `server =` (for example `localhost\SQLEXPRESS`); check mixed mode for SQL logins |
| `Invalid object name 'stg.SalesOrders'` | Scripts were not run, or were run against `master` | Run step 3 again; check the `USE RetailDW` line ran |
| Loading 5M rows is slow | `executemany` over ODBC | Expected (several minutes). Alternative: `bcp` or `BULK INSERT` from the CSV |
| `usp_LoadWarehouse` failed | Read the error | `SELECT TOP 1 ErrorMessage FROM dw.EtlLoadLog ORDER BY LoadId DESC` |

## 7. Interview questions this POC prepares you for

1. **Why have separate staging, warehouse and reporting layers?** Staging isolates the raw source, so loads are repeatable. The warehouse applies types, rules and keys. Reporting views give BI a stable contract and least-privilege access.
2. **What is a surrogate key and why use one?** It is an integer key owned by the warehouse (`ProductKey`), independent of source IDs. It keeps keys stable when sources change, enables SCD history, and gives smaller, faster joins and relationships in Power BI.
3. **What is an "Unknown" member?** A row with key -1 in each dimension. Facts with missing or bad references point to it, so totals never silently drop rows and Power BI shows a meaningful "Unknown" instead of `(Blank)`.
4. **How did you handle duplicates and dirty text?** `ROW_NUMBER() OVER (PARTITION BY OrderID, OrderLine)` keeps one row. `TRIM` plus a `CASE` mapping standardises segments, and `TRY_CAST` avoids load failures from bad values.
5. **Why does the Power BI login get `SELECT` on `rpt` only?** Least privilege: reports can't read raw or sensitive columns, and DBAs can change tables without breaking reports.

## 8. Done checklist and commit

- [ ] `EtlLoadLog` shows **Succeeded**
- [ ] All the checks in `01_data_quality_checks.sql` look as described
- [ ] `etl/config.ini` is **not** staged (`git status` must not list it)

```powershell
git add etl sql docs/pocs/POC-00-lab-setup.md
git commit -m "POC 00: local RetailDW warehouse (stg/dw/rpt), data generator and ETL"
```
