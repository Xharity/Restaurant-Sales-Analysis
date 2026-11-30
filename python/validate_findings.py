"""
Reconcile every headline figure two ways:
    A. from the SQL views in the DuckDB model
    B. recomputed independently from the raw CSV files with pandas
Exits 1 if any pair differs.
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
con = duckdb.connect(str(ROOT / "data" / "restaurant.duckdb"), read_only=True)
q = lambda sql: float(con.execute(sql).fetchone()[0])

o = pd.read_csv(ROOT / "data" / "raw" / "order_details.csv")
m = pd.read_csv(ROOT / "data" / "raw" / "menu_items.csv")
o["dt"] = pd.to_datetime(o.order_date + " " + o.order_time, format="%m/%d/%y %I:%M:%S %p")
d = o.merge(m, left_on="item_id", right_on="menu_item_id", how="left")
v = d.dropna(subset=["item_id"]).copy()
R = v.price.sum()
rows = []


def check(name, a, b, fmt="{:,.1f}"):
    rows.append((name, fmt.format(a), fmt.format(b), "OK" if abs(a - b) < 0.051 else "MISMATCH"))


check("Revenue", q("SELECT revenue FROM vw_headline"), R, "{:,.2f}")
check("Orders", q("SELECT orders FROM vw_headline"), o.order_id.nunique(), "{:,.0f}")
check("Items sold", q("SELECT items_sold FROM vw_headline"), len(v), "{:,.0f}")
check("Average order value", q("SELECT avg_order_value FROM vw_headline"), round(R / o.order_id.nunique(), 2), "{:.2f}")
for c in ("Italian", "Asian", "Mexican", "American"):
    check(f"{c} share of revenue %", 100 * q(f"SELECT share_of_revenue FROM vw_cuisine WHERE cuisine='{c}'"),
          100 * v[v.category == c].price.sum() / R)
    check(f"{c} share of items %", 100 * q(f"SELECT share_of_items FROM vw_cuisine WHERE cuisine='{c}'"),
          100 * (v.category == c).mean())
check("Mexican revenue per dish", q("SELECT revenue_per_dish FROM vw_cuisine WHERE cuisine='Mexican'"),
      round(v[v.category == "Mexican"].price.sum() / m[m.category == "Mexican"].shape[0]), "{:,.0f}")

# Menu engineering
it = v.groupby(["item_name", "price"]).size().rename("n").reset_index()
it["rev"] = it.n * it.price
mn, mp = it.n.median(), it.price.median()
it["cls"] = np.select([(it.n >= mn) & (it.price >= mp), it.n >= mn, it.price >= mp], ["Star", "Workhorse", "Puzzle"], "Dog")
for cls in ("Star", "Dog"):
    check(f"{cls} dishes", q(f"SELECT COUNT(*) FROM vw_menu_engineering WHERE menu_class='{cls}'"), (it.cls == cls).sum(), "{:.0f}")
    check(f"{cls} share of revenue %",
          100 * q(f"SELECT SUM(revenue)/(SELECT SUM(revenue) FROM vw_menu_engineering) FROM vw_menu_engineering WHERE menu_class='{cls}'"),
          100 * it[it.cls == cls].rev.sum() / it.rev.sum())
for nm in ("Korean Beef Bowl", "Chicken Tacos", "Hamburger"):
    check(f"{nm} revenue", q(f"SELECT revenue FROM vw_menu_engineering WHERE item_name='{nm}'"),
          it[it.item_name == nm].rev.iloc[0], "{:,.2f}")
check("Hamburger times ordered", q("SELECT times_ordered FROM vw_menu_engineering WHERE item_name='Hamburger'"),
      it[it.item_name == "Hamburger"].n.iloc[0], "{:.0f}")

# Top 10% of orders by spend (NTILE(10) first decile)
sp = v.groupby("order_id").price.sum().reset_index().sort_values(["price", "order_id"], ascending=[False, True]).set_index("order_id").price
k = int(np.ceil(len(sp) / 10))
top = v[v.order_id.isin(sp.head(k).index)]
check("Italian share, top 10% of orders %", 100 * q("SELECT share_top_10pct FROM vw_top_order_mix WHERE cuisine='Italian'"),
      100 * top[top.category == "Italian"].price.sum() / top.price.sum())

# Basket size
b = v.groupby("order_id").agg(n=("item_id", "size"), s=("price", "sum"))
check("Single item orders %", 100 * q("SELECT share_of_orders FROM vw_basket_size WHERE basket='1'"), 100 * (b.n == 1).mean())
check("5+ item orders %", 100 * q("SELECT share_of_orders FROM vw_basket_size WHERE basket='5 or more'"), 100 * (b.n >= 5).mean())
check("5+ item orders share of revenue %", 100 * q("SELECT share_of_revenue FROM vw_basket_size WHERE basket='5 or more'"),
      100 * b[b.n >= 5].s.sum() / b.s.sum())

# Tuesday and Wednesday lunch (11:00 to 13:59), orders per trading day
o["h"] = o.dt.dt.hour
o["day"] = o.dt.dt.day_name()
lunch = o[o.h.between(11, 13)]
days = o.drop_duplicates(o.dt.dt.date.name if False else "order_date").assign(day=lambda x: pd.to_datetime(x.order_date, format="%m/%d/%y").dt.day_name()).day.value_counts()
tw = lunch[lunch.day.isin(["Tuesday", "Wednesday"])].order_id.nunique() / days[["Tuesday", "Wednesday"]].sum()
ot = lunch[~lunch.day.isin(["Tuesday", "Wednesday"])].order_id.nunique() / days.drop(["Tuesday", "Wednesday"]).sum()
check("Tue/Wed lunch orders per day",
      q("SELECT SUM(orders)*1.0/26 FROM vw_weekday_hour WHERE daypart='Lunch' AND day_name IN ('Tuesday','Wednesday')"), tw)
check("Other days lunch orders per day",
      q("SELECT SUM(orders)*1.0/64 FROM vw_weekday_hour WHERE daypart='Lunch' AND day_name NOT IN ('Tuesday','Wednesday')"), ot)
check("Lunch orders at noon, Tue", q("SELECT orders FROM vw_weekday_hour WHERE day_name='Tuesday' AND hour_key=12"),
      o[(o.day == "Tuesday") & (o.h == 12)].order_id.nunique(), "{:.0f}")

# Data quality flags
check("Lines with no item", q("SELECT COUNT(*) FROM fact_order_line WHERE menu_item_key=-1"), o.item_id.isna().sum(), "{:.0f}")

# Page 2: sales patterns
o["date"] = o.dt.dt.date
oo = o.drop_duplicates("order_id")
for mth in (1, 2, 3):
    sub = oo[oo.dt.dt.month == mth]
    check(f"Orders month {mth}", q(f"SELECT orders FROM vw_monthly WHERE month_no={mth}"), len(sub), "{:,.0f}")
    check(f"Orders per day month {mth}", q(f"SELECT orders*1.0/trading_days FROM vw_monthly WHERE month_no={mth}"),
          len(sub) / o[o.dt.dt.month == mth].date.nunique())
vv = v.assign(day=v.dt.dt.day_name(), date=v.dt.dt.date)
for dn in ("Monday", "Wednesday"):
    nd = o[o.day == dn].date.nunique()
    check(f"{dn} orders per day", q(f"SELECT orders_per_day FROM vw_orders_by_day WHERE day_name='{dn}'"),
          round(oo[oo.day == dn].order_id.nunique() / nd, 1))
    check(f"{dn} revenue per day", q(f"SELECT revenue_per_day FROM vw_orders_by_day WHERE day_name='{dn}'"),
          vv[vv.day == dn].price.sum() / nd, "{:,.2f}")
for h in (12, 17):
    check(f"Orders at {h}:00", q(f"SELECT orders FROM vw_orders_by_hour WHERE hour_key={h}"), (oo.h == h).sum(), "{:.0f}")
check("Dinner share of orders %", 100 * q("SELECT SUM(share_of_orders) FROM vw_orders_by_hour WHERE daypart='Dinner'"),
      100 * oo.h.between(17, 20).mean())
check("Lunch share of orders %", 100 * q("SELECT SUM(share_of_orders) FROM vw_orders_by_hour WHERE daypart='Lunch'"),
      100 * oo.h.between(11, 13).mean())
for c in ("Asian", "American"):
    check(f"{c} items ordered", q(f"SELECT items_sold FROM vw_cuisine WHERE cuisine='{c}'"), (v.category == c).sum(), "{:,.0f}")
for nm in ("Hamburger", "Edamame", "Korean Beef Bowl", "Cheeseburger", "French Fries"):
    check(f"{nm} times ordered", q(f"SELECT times_ordered FROM vw_most_ordered WHERE item_name='{nm}'"),
          (v.item_name == nm).sum(), "{:.0f}")
check("Top five most ordered (rank 5 is French Fries)",
      q("SELECT COUNT(*) FROM vw_most_ordered WHERE popularity_rank<=5 AND item_name='French Fries'"), 1, "{:.0f}")
band = pd.cut(v.price, [0, 9.999, 14.999, 100], labels=["Under $10", "$10 to $14.99", "$15 and over"])
for b in ("Under $10", "$15 and over"):
    check(f"{b} share of items %", 100 * q(f"SELECT share_of_items FROM vw_price_band WHERE price_band='{b}'"),
          100 * (band == b).mean())
    check(f"{b} share of revenue %", 100 * q(f"SELECT share_of_revenue FROM vw_price_band WHERE price_band='{b}'"),
          100 * v[band == b].price.sum() / R)
check("Average orders per day", q("SELECT orders*1.0/90 FROM vw_headline"), o.order_id.nunique() / o.date.nunique())

out = pd.DataFrame(rows, columns=["figure", "sql_view", "pandas_raw", "status"])
print(out.to_string(index=False))
sys.exit(0 if (out.status == "OK").all() else 1)
