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
