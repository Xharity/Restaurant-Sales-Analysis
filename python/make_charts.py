"""
Six dashboard charts drawn from the SQL views. Output: images/dashboard/*.png
Palette: basil (core), sage (tone), tomato (alert only). Font: Work Sans.
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "dashboard"
OUT.mkdir(parents=True, exist_ok=True)
for f in (ROOT / "assets" / "fonts").glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))
con = duckdb.connect(str(ROOT / "data" / "restaurant.duckdb"), read_only=True)

BASIL, SAGE, LIGHT, TOMATO, INK = "#2F5233", "#A9C29F", "#DCE7D6", "#C8432F", "#1F2A1F"
plt.rcParams.update({"font.family": ["Work Sans", "DejaVu Sans"], "font.size": 10, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
FIG = (5.4, 2.7)


def spines(ax, keep=("bottom",)):
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(s in keep)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=180, facecolor="white")
    plt.close(fig)


def paired_bars(df, label_col, a_col, b_col, a_lab, b_lab, highlight, name, xmax):
    fig, ax = plt.subplots(figsize=FIG)
    y = np.arange(len(df))[::-1]
    ax.barh(y + 0.19, 100 * df[a_col], 0.36, color=SAGE, label=a_lab)
    ax.barh(y - 0.19, 100 * df[b_col], 0.36,
            color=BASIL, label=b_lab)
    for yy, (_, r) in zip(y, df.iterrows()):
        ax.text(100 * r[a_col] + 0.6, yy + 0.19, f"{100 * r[a_col]:.0f}%", va="center", fontsize=8.5)
        ax.text(100 * r[b_col] + 0.6, yy - 0.19, f"{100 * r[b_col]:.0f}%", va="center", fontsize=8.5,
                fontweight="bold", color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(df[label_col], fontsize=9.5)
    ax.set_xlim(0, xmax)
    ax.set_xticks([])
    spines(ax, ("left",))
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=SAGE), plt.Rectangle((0, 0), 1, 1, color=BASIL)],
              labels=[a_lab, b_lab], frameon=False, fontsize=8, loc="lower right")
    save(fig, name)


# 1. Cuisine: share of items sold vs share of revenue --------------------------------------
df = con.execute("SELECT * FROM vw_cuisine ORDER BY share_of_revenue DESC").df()
paired_bars(df, "cuisine", "share_of_items", "share_of_revenue", "Share of items sold", "Share of revenue",
            "Italian", "01_cuisine.png", 42)

# 2. Menu engineering matrix ---------------------------------------------------------------
df = con.execute("SELECT * FROM vw_menu_engineering").df()
mo, mp = float(df.med_orders.iloc[0]), float(df.med_price.iloc[0])
col = {"Star": BASIL, "Workhorse": SAGE, "Puzzle": "#6E8F62", "Dog": TOMATO}
fig, ax = plt.subplots(figsize=FIG)
ax.axvline(mo, color="#9AA597", lw=0.8, ls="--")
ax.axhline(mp, color="#9AA597", lw=0.8, ls="--")
for cls, g in df.groupby("menu_class"):
    ax.scatter(g.times_ordered, g.price, s=34, color=col[cls], edgecolor="white", lw=0.6, zorder=3)
for nm, dx, dy in (("Korean Beef Bowl", -8, 0.6), ("Hamburger", -40, -1.4), ("Edamame", -55, 0.4),
                   ("Shrimp Scampi", 8, 0), ("Chicken Tacos", 8, -0.2), ("Potstickers", 8, -0.9)):
    r = df[df.item_name == nm].iloc[0]
    ax.text(r.times_ordered + dx, r.price + dy, nm, fontsize=7.8, ha="left" if dx > 0 else "right"
            if dx < -30 else "center", color=col[r.menu_class] if r.menu_class != "Workhorse" else "#4F6B45")
for txt, x, y, c in (("Above both benchmarks", 640, 22.3, BASIL), ("Popular, lower price", 640, 4.2, "#4F6B45"),
                     ("Higher price, fewer orders", 110, 22.3, "#6E8F62"), ("Below both benchmarks", 110, 4.2, TOMATO)):
    ax.text(x, y, txt, fontsize=9, fontweight="bold", color=c, ha="right" if x > 400 else "left")
ax.set_xlim(100, 650)
ax.set_ylim(3.5, 23.2)
ax.set_xlabel("Times ordered", fontsize=8.5)
ax.set_ylabel("Price ($)", fontsize=8.5)
ax.tick_params(labelsize=8)
spines(ax, ("bottom", "left"))
save(fig, "02_menu_matrix.png")

# 3. Top 10% of orders by spend: cuisine mix ---------------------------------------------
df = con.execute("SELECT * FROM vw_top_order_mix ORDER BY share_top_10pct DESC").df()
paired_bars(df, "cuisine", "share_all_orders", "share_top_10pct", "All orders", "Top 10% of orders",
            "Italian", "03_top_orders.png", 46)

# 4. Basket size ---------------------------------------------------------------------------
df = con.execute("SELECT * FROM vw_basket_size ORDER BY sort_order").df()
fig, ax = plt.subplots(figsize=FIG)
x = np.arange(len(df))
ax.bar(x - 0.19, 100 * df.share_of_orders, 0.36, color=SAGE, label="Share of orders")
ax.bar(x + 0.19, 100 * df.share_of_revenue, 0.36, color=BASIL,
       label="Share of revenue")
for i, r in df.iterrows():
    ax.text(i - 0.19, 100 * r.share_of_orders + 0.8, f"{100 * r.share_of_orders:.0f}%", ha="center", fontsize=8.3)
    ax.text(i + 0.19, 100 * r.share_of_revenue + 0.8, f"{100 * r.share_of_revenue:.0f}%", ha="center", fontsize=8.3,
            fontweight="bold", color=INK)
ax.set_xticks(x)
ax.set_xticklabels([f"{b} item{'s' if b != '1' else ''}" for b in df.basket], fontsize=9)
ax.set_ylim(0, 46)
ax.set_yticks([])
spines(ax)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=SAGE), plt.Rectangle((0, 0), 1, 1, color=BASIL)],
          labels=["Share of orders", "Share of revenue"], frameon=False, fontsize=8, loc="upper right")
save(fig, "04_basket.png")

# 5. Weekday x hour heatmap ------------------------------------------------------------------
df = con.execute("SELECT day_name, day_of_week, hour_key, orders_per_day FROM vw_weekday_hour "
                 "WHERE hour_key BETWEEN 11 AND 22").df()
pv = df.pivot_table(index=["day_of_week", "day_name"], columns="hour_key", values="orders_per_day").fillna(0)
fig, ax = plt.subplots(figsize=FIG)
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
cmap = LinearSegmentedColormap.from_list("basil", ["#F3F7F1", SAGE, BASIL])
ax.imshow(pv.values, cmap=cmap, aspect="auto", vmin=0, vmax=9)
for i in range(pv.shape[0]):
    for j in range(pv.shape[1]):
        v = pv.values[i, j]
        ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=7.5, color="white" if v >= 6 else INK)
days = [d[:3] for _, d in pv.index]
ax.set_yticks(range(len(days)))
ax.set_yticklabels(days, fontsize=8.5)
ax.set_xticks(range(pv.shape[1]))
ax.set_xticklabels([f"{h}" for h in pv.columns], fontsize=8)
for i, (_, d) in enumerate(pv.index):
    if d in ("Tuesday", "Wednesday"):
        ax.add_patch(plt.Rectangle((0.5, i - 0.5), 2, 1, fill=False, ec=TOMATO, lw=1.8))
ax.set_xlabel("Hour of order", fontsize=8.5)
spines(ax, ())
save(fig, "05_heatmap.png")

# 6. Top and bottom five dishes by revenue -------------------------------------------------
df = con.execute("SELECT item_name, revenue, menu_class FROM vw_menu_engineering ORDER BY revenue DESC").df()
sel = df.head(5).iloc[::-1]
low = df.tail(5).iloc[::-1]
fig, ax = plt.subplots(figsize=FIG)
names = list(low.item_name) + [""] + list(sel.item_name)
vals = list(low.revenue) + [0] + list(sel.revenue)
cols = [TOMATO] * 5 + ["white"] + [BASIL] * 5
y = np.arange(len(names))
ax.barh(y, vals, color=cols, height=0.62)
for yy, v in zip(y, vals):
    if v:
        ax.text(v + 120, yy, f"${v:,.0f}", va="center", fontsize=8.3)
ax.set_yticks(y)
ax.set_yticklabels(names, fontsize=8.5)
ax.set_xlim(0, 12500)
ax.set_xticks([])
spines(ax, ("left",))
save(fig, "06_top_bottom.png")
print("charts written")

# ======================= Page 2: sales patterns =======================
# 7. Orders by month ------------------------------------------------------------------------
df = con.execute("SELECT month_name, orders, trading_days FROM vw_monthly ORDER BY month_no").df()
fig, ax = plt.subplots(figsize=FIG)
ax.bar(df.month_name, df.orders, color=BASIL, width=0.55)
for i, r in df.iterrows():
    ax.text(i, r.orders + 30, f"{r.orders:,}", ha="center", fontsize=10.5, fontweight="bold")
    ax.text(i, r.orders / 2, f"{r.orders / r.trading_days:.1f}\na day", ha="center", va="center", fontsize=8.8, color="white")
ax.set_ylim(0, 2150)
ax.set_yticks([])
ax.set_xticks(range(3))
ax.set_xticklabels(["January", "February", "March"], fontsize=9.5)
spines(ax)
save(fig, "07_orders_month.png")

# 8. Orders per trading day by weekday --------------------------------------------------------
df = con.execute("SELECT day_name, orders_per_day FROM vw_orders_by_day ORDER BY day_of_week").df()
fig, ax = plt.subplots(figsize=FIG)
cols = [BASIL if d == "Monday" else (TOMATO if d == "Wednesday" else SAGE) for d in df.day_name]
ax.bar(df.day_name.str[:3], df.orders_per_day, color=cols, width=0.62)
for i, v in enumerate(df.orders_per_day):
    ax.text(i, v + 1, f"{v:.1f}", ha="center", fontsize=9.5, fontweight="bold")
ax.set_ylim(0, 78)
ax.set_yticks([])
spines(ax)
save(fig, "08_orders_day.png")

# 9. Orders by hour -------------------------------------------------------------------------
df = con.execute("SELECT hour_key, orders FROM vw_orders_by_hour WHERE hour_key BETWEEN 11 AND 22 ORDER BY hour_key").df()
fig, ax = plt.subplots(figsize=FIG)
cols = [BASIL if h in (12, 13, 17, 18) else SAGE for h in df.hour_key]
ax.bar(df.hour_key.astype(str), df.orders, color=cols, width=0.7)
for i, r in df.iterrows():
    if r.hour_key in (12, 17):
        ax.text(i, r.orders + 12, f"{r.orders}", ha="center", fontsize=9.5, fontweight="bold")
ax.set_xticks(range(len(df)))
ax.set_xticklabels([f"{h}:00" if h % 2 == 0 else "" for h in df.hour_key], fontsize=8.5)
ax.set_ylim(0, 720)
ax.set_yticks([])
spines(ax)
save(fig, "09_orders_hour.png")

# 10. Items ordered by cuisine --------------------------------------------------------------
df = con.execute("SELECT cuisine, items_sold, dishes_on_menu FROM vw_cuisine ORDER BY items_sold DESC").df()
fig, ax = plt.subplots(figsize=FIG)
y = np.arange(len(df))[::-1]
ax.barh(y, df.items_sold, color=[BASIL if i == 0 else SAGE for i in range(len(df))], height=0.58)
for yy, r in zip(y, df.itertuples()):
    ax.text(r.items_sold + 40, yy, f"{r.items_sold:,} items  ({r.dishes_on_menu} dishes)", va="center", fontsize=9)
ax.set_yticks(y)
ax.set_yticklabels(df.cuisine, fontsize=10)
ax.set_xlim(0, 4900)
ax.set_xticks([])
spines(ax, ("left",))
save(fig, "10_items_cuisine.png")

# 11. Top five most ordered dishes ----------------------------------------------------------
df = con.execute("SELECT item_name, price, times_ordered FROM vw_most_ordered WHERE popularity_rank <= 5 "
                 "ORDER BY times_ordered").df()
fig, ax = plt.subplots(figsize=FIG)
y = np.arange(len(df))
ax.barh(y, df.times_ordered, color=[SAGE if p < 10 else BASIL for p in df.price], height=0.58)
for yy, r in zip(y, df.itertuples()):
    ax.text(r.times_ordered + 6, yy, f"{r.times_ordered}  at ${r.price:.2f}", va="center", fontsize=9)
ax.set_yticks(y)
ax.set_yticklabels(df.item_name, fontsize=9.5)
ax.set_xlim(0, 820)
ax.set_xticks([])
spines(ax, ("left",))
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=BASIL), plt.Rectangle((0, 0), 1, 1, color=SAGE)],
          labels=["Main dish", "Side under \\$10"], frameon=False, fontsize=8, ncol=2,
          loc="lower center", bbox_to_anchor=(0.4, 0.98))
save(fig, "11_most_ordered.png")

# 12. Price bands -----------------------------------------------------------------------------
df = con.execute("SELECT * FROM vw_price_band ORDER BY sort_order").df()
fig, ax = plt.subplots(figsize=FIG)
x = np.arange(len(df))
ax.bar(x - 0.19, 100 * df.share_of_items, 0.36, color=SAGE)
ax.bar(x + 0.19, 100 * df.share_of_revenue, 0.36, color=BASIL)
for i, r in df.iterrows():
    ax.text(i - 0.19, 100 * r.share_of_items + 1, f"{100 * r.share_of_items:.0f}%", ha="center", fontsize=9)
    ax.text(i + 0.19, 100 * r.share_of_revenue + 1, f"{100 * r.share_of_revenue:.0f}%", ha="center", fontsize=9,
            fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels([f"{b}\n({d} dishes)".replace("$", r"\$") for b, d in zip(df.price_band, df.dishes)], fontsize=9)
ax.set_ylim(0, 58)
ax.set_yticks([])
spines(ax)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=SAGE), plt.Rectangle((0, 0), 1, 1, color=BASIL)],
          labels=["Share of items sold", "Share of revenue"], frameon=False, fontsize=8, loc="upper left")
save(fig, "12_price_band.png")
print("page 2 charts written")
