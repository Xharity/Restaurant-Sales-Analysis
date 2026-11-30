"""
Build the Restaurant Menu and Sales Analytics database in DuckDB.

Steps
    1. Stage order_details.csv and menu_items.csv (dates and times parsed)
    2. Run sql/01 to sql/03: schema, load, analysis views
    3. Run sql/04: stop if a blocking check fails, log the flags
    4. Export model tables to data/model/*.csv for Power BI

Usage
    python build_database.py
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
SQL = ROOT / "sql"
DB = ROOT / "data" / "restaurant.duckdb"
EXPORT = ROOT / "data" / "model"
MODEL_TABLES = ["fact_order_line", "dim_menu_item", "dim_date", "dim_hour"]
log = logging.getLogger("build")


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    stg_order_details = pd.read_csv(RAW / "order_details.csv")
    stg_order_details["order_date"] = pd.to_datetime(stg_order_details["order_date"], format="%m/%d/%y").dt.date
    stg_order_details["order_time"] = pd.to_datetime(stg_order_details["order_time"], format="%I:%M:%S %p").dt.time
    stg_order_details["item_id"] = stg_order_details["item_id"].astype("Int64")
    stg_menu_items = pd.read_csv(RAW / "menu_items.csv")
    log.info("Staged %s order lines and %s menu items", f"{len(stg_order_details):,}", len(stg_menu_items))

    DB.unlink(missing_ok=True)
    con = duckdb.connect(str(DB))
    con.execute("CREATE TABLE stg_order_details AS SELECT * FROM stg_order_details")
    con.execute("CREATE TABLE stg_menu_items AS SELECT * FROM stg_menu_items")
    for f in ("01_create_schema.sql", "02_load_from_staging.sql", "03_analysis_views.sql"):
        log.info("Running %s", f)
        con.execute((SQL / f).read_text())

    checks = con.execute((SQL / "04_data_quality_checks.sql").read_text()).df()
    for r in checks.itertuples():
        log.info("DQ %-8s %-45s %s", r.level, r.check_name, r.failures)
    if checks.query("level == 'Blocking'").failures.sum() > 0:
        log.error("Blocking data quality check failed. Model not exported.")
        return 1

    EXPORT.mkdir(parents=True, exist_ok=True)
    for t in MODEL_TABLES:
        con.execute(f"COPY {t} TO '{EXPORT / (t + '.csv')}' (HEADER, DELIMITER ',')")
        log.info("Exported %-16s %s rows", t, f"{con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:,}")
    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
