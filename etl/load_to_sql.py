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
