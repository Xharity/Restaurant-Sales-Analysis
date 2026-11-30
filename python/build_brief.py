"""
Write report/executive_brief.html from the content below. All figures were
checked by validate_findings.py. Render with render_brief.py.
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
con = duckdb.connect(str(ROOT / "data" / "restaurant.duckdb"), read_only=True)
dogs = con.execute("SELECT item_name, cuisine, price, times_ordered, revenue FROM vw_menu_engineering "
                   "WHERE menu_class = 'Dog' ORDER BY revenue").fetchall()
months = con.execute("SELECT month_name, revenue, orders, trading_days, revenue_per_day FROM vw_monthly ORDER BY month_no").fetchall()
DOG_ROWS = "".join(f"<tr><td>{n}</td><td>{c}</td><td class=r>${p:.2f}</td><td class=r>{t:,}</td><td class=r>${r:,.0f}</td></tr>"
                   for n, c, p, t, r in dogs)
MONTH_ROWS = "".join(f"<tr><td>{m}</td><td class=r>${r:,.0f}</td><td class=r>{o:,}</td><td class=r>{d}</td><td class=r><b>${rpd:,.0f}</b></td></tr>"
                     for m, r, o, d, rpd in months)

CSS = """
<style>
  @font-face { font-family: "Caslon"; src: url("../assets/fonts/libre-caslon-text-latin-400-normal.woff2") format("woff2"); font-weight: 400; }
  @font-face { font-family: "Caslon"; src: url("../assets/fonts/libre-caslon-text-latin-700-normal.woff2") format("woff2"); font-weight: 700; }
  @font-face { font-family: "Work Sans"; src: url("../assets/fonts/work-sans-latin-400-normal.woff2") format("woff2"); font-weight: 400; }
  @font-face { font-family: "Work Sans"; src: url("../assets/fonts/work-sans-latin-500-normal.woff2") format("woff2"); font-weight: 500; }
  @font-face { font-family: "Work Sans"; src: url("../assets/fonts/work-sans-latin-600-normal.woff2") format("woff2"); font-weight: 600; }
  @font-face { font-family: "Work Sans"; src: url("../assets/fonts/work-sans-latin-700-normal.woff2") format("woff2"); font-weight: 700; }
  :root { --basil: #2F5233; --sage: #A9C29F; --band: #E3ECDF; --line: #D5E2CF; --tint: #F1F6EF;
          --tomato: #C8432F; --tomato-tint: #FBEAE6; --tomato-ink: #A3321F; --ink: #1F2A1F; --sub: #3F4B3D; }
  @page { size: 1600px 1440px; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: "Work Sans", Arial, sans-serif; color: var(--ink); background: #fff; width: 1600px; font-variant-numeric: tabular-nums; }
  .page { width: 1600px; height: 1440px; position: relative; background: #fff; }
  .band { background: var(--band); padding: 40px 60px 26px; }
  .meta { display: flex; justify-content: space-between; font-size: 14px; }
  .meta .where { font-weight: 600; color: var(--basil); }
  .meta .who { text-align: right; line-height: 1.5; }
  h1 { font-family: "Caslon", Georgia, serif; font-weight: 700; font-size: 38px; line-height: 1.15; margin-top: 14px; max-width: 1380px; }
  .lede { font-size: 17px; line-height: 1.6; margin-top: 14px; max-width: 1300px; }
  .kpis { display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; margin-top: 22px; }
  .kpi { background: #fff; border-left: 7px solid var(--basil); border-radius: 6px; padding: 12px 15px; }
  .kpi.alert { background: var(--tomato-tint); border-left-color: var(--tomato); }
  .kpi .top { display: flex; justify-content: space-between; align-items: flex-start; }
  .kpi .l { font-size: 13.5px; font-weight: 600; padding-top: 3px; }
  .kpi .ic { width: 34px; height: 34px; border-radius: 50%; background: var(--band); color: var(--basil); display: flex; align-items: center; justify-content: center; flex: none; }
  .kpi .ic svg { width: 21px; height: 21px; }
  .kpi.alert .ic { background: #F6D5CD; color: var(--tomato-ink); }
  .kpi .v { font-size: 32px; font-weight: 700; color: var(--basil); margin-top: -4px; }
  .kpi.alert .v { color: var(--tomato-ink); }
  .kpi .s { font-size: 12.8px; margin-top: 1px; }
  .content { padding: 22px 60px 0; }
  .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }
  .card { border: 1.5px solid var(--line); border-radius: 10px; overflow: hidden; display: flex; flex-direction: column; }
  .card .head { padding: 15px 20px 0; }
  .card .k { font-size: 13.5px; font-weight: 600; color: var(--basil); }
  .card.alert .k { color: var(--tomato-ink); }
  .card h3 { font-family: "Caslon", Georgia, serif; font-size: 19px; line-height: 1.25; font-weight: 700; margin-top: 4px; min-height: 48px; }
  .card .sub { font-size: 13px; color: var(--sub); margin-top: 3px; }
  .card img { width: 100%; display: block; padding: 6px 12px 4px; }
  .card .story { margin-top: auto; background: var(--tint); padding: 12px 20px 14px; font-size: 13.6px; line-height: 1.48; }
  .card.alert .story { background: var(--tomato-tint); }
  .card .story b { font-weight: 600; }
  .foot { position: absolute; left: 60px; right: 60px; bottom: 18px; font-size: 12px; color: var(--sub); display: flex; justify-content: space-between; }
  h2 { font-family: "Caslon", Georgia, serif; font-size: 24px; font-weight: 700; margin: 6px 0 12px; }
  .pairs { display: grid; gap: 10px; }
  .pair { display: grid; grid-template-columns: 0.85fr 1.6fr; gap: 0; border: 1.5px solid var(--line); border-radius: 10px; overflow: hidden; }
  .pair .f { background: var(--tint); padding: 11px 18px; font-weight: 600; font-size: 15px; line-height: 1.45; }
  .pair.alert .f { background: var(--tomato-tint); }
  .pair .a { padding: 11px 18px; font-size: 15px; line-height: 1.45; }
  .pair.head { border: none; }
  .pair.head .f, .pair.head .a { background: none; font-family: "Caslon", Georgia, serif; font-size: 20px; font-weight: 700; padding: 0 18px 2px; }
  .two { display: grid; grid-template-columns: 1fr 1fr; gap: 26px; margin-top: 22px; align-items: start; }
  .tech p { font-size: 15px; line-height: 1.6; margin-bottom: 10px; }
  .model { border: 1.5px solid var(--line); border-radius: 10px; padding: 14px 18px; }
  .model img { width: 100%; display: block; margin-top: 8px; }
  .model .sub { font-size: 13px; color: var(--sub); }
  .tables { display: grid; grid-template-columns: 1.25fr 1fr; gap: 26px; margin-top: 22px; }
  .tbox { border: 1.5px solid var(--line); border-radius: 10px; overflow: hidden; }
  .tbox h3 { font-family: "Caslon", Georgia, serif; font-size: 19px; padding: 14px 18px 2px; }
  .tbox .sub { font-size: 13px; color: var(--sub); padding: 0 18px 10px; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  th { text-align: left; background: var(--band); padding: 8px 18px; font-weight: 600; }
  td { padding: 7px 18px; border-top: 1px solid var(--line); }
  .r { text-align: right; }
</style>
"""


ICONS = {
    "money": '<rect x="2.5" y="6" width="19" height="12" rx="2"/><circle cx="12" cy="12" r="2.8"/><path d="M6 9.5v5M18 9.5v5"/>',
    "receipt": '<path d="M6 3h12v18l-2-1.5-2 1.5-2-1.5-2 1.5-2-1.5L6 21z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
    "bag": '<path d="M5 8h14l-1 12H6z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
    "star": '<path d="M12 3l2.7 5.6 6.1.8-4.5 4.2 1.1 6-5.4-3-5.4 3 1.1-6-4.5-4.2 6.1-.8z"/>',
    "down": '<path d="M3 6l6 6 4-4 8 8"/><path d="M15 16h6v-6"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "plate": '<circle cx="13" cy="12" r="7.5"/><circle cx="13" cy="12" r="4"/><path d="M3 4v6M3 14v6M1.8 4v4a1.2 1.2 0 0 0 2.4 0V4"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "quiet": '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4M9 15h6"/>',
    "burger": '<path d="M4 11a8 6 0 0 1 16 0z"/><path d="M3.5 14.5h17"/><path d="M5 18h14a1.5 1.5 0 0 1-1.5 2h-11A1.5 1.5 0 0 1 5 18z"/>',
    "daily": '<path d="M4 20V10M10 20V5M16 20v-7M22 20H2"/>',
}


SPEC = {"pages": []}


def kpi(l, v, s, icon, alert=False):
    SPEC["pages"][-1]["kpis"].append(dict(label=l, value=v, sub=s, icon=icon, alert=alert))
    svg = (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
           f'stroke-linejoin="round">{ICONS[icon]}</svg>')
    return (f'<div class="kpi{" alert" if alert else ""}"><div class="top"><div class="l">{l}</div><div class="ic">{svg}</div></div>'
            f'<div class="v">{v}</div><div class="s">{s}</div></div>')


def card(k, h3, sub, img, story, alert=False):
    SPEC["pages"][-1]["cards"].append(dict(kicker=k, title=h3, sub=sub, img=img, story=story.replace('&amp;', '&'), alert=alert))
    return (f'<div class="card{" alert" if alert else ""}"><div class="head"><div class="k">{k}</div><h3>{h3}</h3>'
            f'<div class="sub">{sub}</div></div><img src="../images/dashboard/{img}" alt="{k}">'
            f'<div class="story">{story}</div></div>')


def band(where, h1, lede, kpis=""):
    SPEC["pages"][-1].update(where=where, title=h1, lede=lede)
    return (f'<div class="band"><div class="meta"><div class="where">{where}</div>'
            f'<div class="who">Prepared by <b>Charity Umoh</b><br>Business Analyst, Business Intelligence</div></div>'
            f'<h1>{h1}</h1>{f"<p class=lede>{lede}</p>" if lede else ""}{kpis}</div>')


SPEC['pages'].append({'kpis': [], 'cards': []})
p1 = band(
    "Restaurant orders, January to March 2023",
    "Italian draws the biggest spenders. Midweek lunches run at about half the usual pace.",
    "The restaurant took 5,370 orders worth $159,218 from January to March 2023. Italian dishes accounted for 24% of items "
    "sold and 31% of revenue. Their revenue share rose to 36% in the highest-spending 10% of orders. Nine dishes generated "
    "43% of total revenue. The clearest gap in demand was Tuesday and Wednesday lunch, averaging 10.7 orders per day "
    "compared with 19.6 on other days.",
    '<div class="kpis">'
    + kpi("Revenue", "$159,218", "January to March 2023", "money")
    + kpi("Orders", "5,370", "90 trading days", "receipt")
    + kpi("Average order", "$29.65", "2.25 items per order", "bag")
    + kpi("9 dishes generated", "43%", "of total revenue", "star")
    + kpi("7 dishes generated", "11%", "below both menu benchmarks", "down", True)
    + kpi("Tue and Wed lunch", "45% lower", "10.7 orders a day against 19.6", "clock", True)
    + "</div>",
) + '<div class="content"><div class="grid">' + "".join([
    card("Cuisine", "Italian dishes earned more per item sold",
         "Share of items sold against share of revenue, by cuisine", "01_cuisine.png",
         "Italian dishes accounted for 24% of items sold and 31% of revenue. American dishes accounted for 23% of items "
         "sold and 18% of revenue. The difference shows how the mix of dishes and their prices affect what each cuisine brings in."),
    card("Menu performance", "Nine dishes generated 43% of revenue",
         "Each dish by times ordered and price, split at the menu benchmarks (362 orders, $13.95)", "02_menu_matrix.png",
         "Nine dishes met or exceeded both menu benchmarks of 362 orders and a $13.95 price. Seven fell below both "
         "benchmarks and generated 11% of revenue. Review those seven using ingredient cost and contribution per dish "
         "before deciding what to change.", True),
    card("Highest-spending orders", "Italian made up a larger share of the highest-spending orders",
         "Revenue mix of the top 10% of orders by spend, against all orders", "03_top_orders.png",
         "Italian dishes accounted for 36% of revenue in the top 10% of orders by spend, compared with 31% across all "
         "orders. Test featuring an existing Italian dish and track whether average order value rises."),
    card("Order size", "Orders of five or more items generated 13% of revenue",
         "Share of orders and share of revenue, by items per order", "04_basket.png",
         "These orders made up just 3% of all orders, while 38% contained a single item. Test a side or drink suggestion "
         "on single-item orders and track how often customers add one."),
    card("Lunch demand", "Tuesday and Wednesday lunch averaged 45% fewer orders",
         "Average orders per trading day, by weekday and hour", "05_heatmap.png",
         "Lunch averaged 10.7 orders per day on Tuesday and Wednesday, compared with 19.6 on other days. The gap was "
         "visible at noon and 1 p.m., when Tuesday and Wednesday averaged about four orders an hour against seven to nine "
         "on other days.", True),
    card("Dish revenue", "Korean Beef Bowl led dish revenue at $10,555",
         "Revenue for the five highest and five lowest earning dishes", "06_top_bottom.png",
         "Korean Beef Bowl earned more than seven times as much as Chicken Tacos, the lowest-revenue dish at $1,470. "
         "Three of the five lowest-revenue dishes were Mexican. Use the dish-level results to guide the review.", True),
]) + "</div></div>" + ('<div class="foot"><span>Source: restaurant order records, 12,234 order lines and a 32 dish menu. '
                       'Every figure is reconciled between SQL and the raw files.</span><span>Page 1 of 3</span></div>')

SPEC['pages'].append({'kpis': [], 'cards': []})
p2 = band(
    "Restaurant orders, January to March 2023",
    "Demand was steady across the quarter, with peaks at noon and 5 p.m.",
    "Daily orders stayed close to 60 in each month of the quarter. The bigger differences were by weekday and hour. "
    "Monday averaged 68.1 orders, while Wednesday averaged 52.5. Noon and 5 p.m. were the two busiest hours. Dishes "
    "priced from $10 to $14.99 sold the most items, while dishes priced at $15 or above generated 41% of revenue.",
    '<div class="kpis">'
    + kpi("Items sold", "12,097", "across 32 dishes", "plate")
    + kpi("Orders a day", "59.7", "average over 90 trading days", "daily")
    + kpi("Busiest hour", "12:00", "647 orders, 12% of all orders", "clock")
    + kpi("Busiest day", "Monday", "68.1 orders a trading day", "calendar")
    + kpi("Quietest day", "Wednesday", "52.5 a day, 23% below Monday", "quiet", True)
    + kpi("Most ordered", "Hamburger", "622 times at $12.95", "burger")
    + "</div>",
) + '<div class="content"><div class="grid">' + "".join([
    card("Monthly orders", "Daily order volume held steady across the quarter",
         "Total orders by month, with the average per trading day", "07_orders_month.png",
         "January averaged 59.5 orders per trading day, February 60.2 and March 59.4. February recorded fewer orders "
         "in total, while its daily rate was slightly higher."),
    card("Weekday orders", "Wednesday averaged 23% fewer orders than Monday",
         "Average orders per trading day, by day of the week", "08_orders_day.png",
         "Monday recorded 68.1 orders and $2,001 in revenue per trading day. Wednesday recorded 52.5 orders and $1,531.", True),
    card("Hourly orders", "Noon and 5 p.m. were the busiest hours",
         "Orders by hour of the day, all days combined", "09_orders_hour.png",
         "Noon recorded 647 orders across the quarter, followed by 623 at 5 p.m. Order volume fell to 357 at 3 p.m. "
         "Use the two peaks to review whether staffing matches demand."),
    card("Cuisine volume", "Asian dishes sold the most items, while Italian led revenue",
         "Items ordered by cuisine, with the number of dishes on the menu", "10_items_cuisine.png",
         "Asian dishes sold 3,470 items. Italian and Mexican dishes sold almost the same number of items, at 2,948 and "
         "2,945 respectively. Italian generated $49,463 in revenue, 42% more than Mexican."),
    card("Most ordered dishes", "Hamburger and Edamame were almost tied for first",
         "Times ordered for the five most ordered dishes, with price", "11_most_ordered.png",
         "Hamburger was ordered 622 times and Edamame 620 times. Two of the five most-ordered dishes were sides priced "
         "under $10. Korean Beef Bowl was the only dish in the top five priced at $15 or above."),
    card("Price bands", "Dishes priced at $15 or more generated 41% of revenue",
         "Share of items sold and share of revenue, by menu price", "12_price_band.png",
         "These dishes accounted for 31% of items sold. The $10 to $14.99 band accounted for the largest share of items, "
         "while dishes under $10 represented 23% of items sold and 12% of revenue."),
]) + "</div></div>" + ('<div class="foot"><span>Orders were recorded on all 90 days of the quarter; the quarter has 12 Saturdays and 13 of every other weekday. Hours are the hour the order was placed.'
                       '</span><span>Page 2 of 3</span></div>')

HOW = ["I modelled the restaurant's order lines in DuckDB, with dimensions for date, hour and menu item. I retained lines with "
       "missing dish details and flagged them so they stayed visible in the analysis.",
       "I built 11 SQL views and six data-quality checks, then used Python to recalculate 57 reported figures from the raw "
       "files. All 57 matched the SQL results.",
       "I exported the model for Power BI with DAX measures and a report theme."]

pairs = [
    ("Tuesday and Wednesday lunch averaged 10.7 orders per day.", "Run a four-week lunch offer on those days. Compare orders "
     "per day with the 10.7 baseline and track revenue and contribution after discounts.", True),
    ("Seven dishes fell below the menu benchmarks for both order volume and price.", "Start with Chicken Tacos, Potstickers and "
     "Chips &amp; Guacamole, the three lowest-revenue dishes. Review ingredient cost and contribution per dish before deciding "
     "whether to change the recipe, price or menu placement.", True),
    ("Italian dishes made up 36% of revenue in the highest-spending orders.", "Feature an existing Italian dish first. Track "
     "average order value and contribution per order during the test.", False),
    ("Single-item orders made up 38% of all orders.", "Test suggesting a side or drink with a main dish. Track how often "
     "customers add one and how much it contributes per order.", False),
    ("Orders peaked at noon and 5 p.m., and Monday was the busiest day.", "Compare staffing with orders by hour and weekday to "
     "see where the busiest shifts need more cover.", False),
    ("137 order lines lacked a recorded menu item, including 27 orders with no identified item on any line.", "Check how those "
     "lines were created at the till and make sure each sale line is linked to the correct menu item.", True),
]
SPEC['pages'].append({'kpis': [], 'cards': []})
p3 = band("Restaurant orders, January to March 2023",
          "Test a midweek lunch offer and review dish profitability before changing the menu.", "") + \
    '<div class="content"><div class="pairs"><div class="pair head"><div class="f">Finding</div><div class="a">Proposed action</div></div>' + \
    "".join(f'<div class="pair{" alert" if al else ""}"><div class="f">{f}</div><div class="a">{a}</div></div>' for f, a, al in pairs) + \
    '</div><div class="two"><div class="tech"><h2>How I built it</h2>' \
    + "".join(f"<p>{h}</p>" for h in HOW) + \
    '<div class="tbox" style="margin-top:18px"><h3>Seven dishes below the menu benchmarks</h3><div class="sub">Below 362 orders and $13.95, ranked by revenue</div>' \
    '<table><tr><th>Dish</th><th>Cuisine</th><th class=r>Price</th><th class=r>Orders</th><th class=r>Revenue</th></tr>' + DOG_ROWS + '</table></div>' \
    '</div><div class="model"><h2>Data model</h2><div class="sub">Drawn from the database catalogue: tables, columns and one-to-many relationships, as in Power BI model view.</div>' \
    '<img src="../images/model_restaurant.png" alt="Data model"></div></div></div>' + \
    '<div class="foot"><span>Menu benchmarks are the median dish: 362 orders and $13.95. Lunch is 11 a.m. to 2 p.m. Monthly figures are on page 2.</span><span>Page 3 of 3</span></div>'

html = ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Restaurant Menu and Sales Analytics</title>\n'
        + CSS + '</head>\n<body>\n<section class="page">' + p1 + '</section>\n<section class="page">' + p2 + '</section>\n<section class="page">' + p3 + '</section>\n</body>\n</html>\n')
(ROOT / "report").mkdir(exist_ok=True)
(ROOT / "report" / "executive_brief.html").write_text(html)
import json
from PIL import Image
for pg in SPEC["pages"]:
    for c in pg["cards"]:
        w, h = Image.open(ROOT / "images" / "dashboard" / c["img"]).size
        c["aspect"] = h / w
SPEC["pages"][2].update(pairs=[dict(finding=f.replace("&amp;", "&"), action=a.replace("&amp;", "&"), alert=al) for f, a, al in pairs],
                        how=HOW, dogs=[[n, c, f"${p:.2f}", f"{t:,}", f"${r:,.0f}"] for n, c, p, t, r in dogs])
mw, mh = Image.open(ROOT / "images" / "model_restaurant.png").size
SPEC.update(model_aspect=mh / mw, icons=ICONS,
            footers=["Source: restaurant order records, 12,234 order lines and a 32 dish menu. Every figure is reconciled between SQL and the raw files.",
                     "Orders were recorded on all 90 days of the quarter; the quarter has 12 Saturdays and 13 of every other weekday. Hours are the hour the order was placed.",
                     "Menu benchmarks are the median dish: 362 orders and $13.95. Lunch is 11 a.m. to 2 p.m. Monthly figures are on page 2."])
(ROOT / "report" / "brief_content.json").write_text(json.dumps(SPEC, indent=1))
print("brief written")
