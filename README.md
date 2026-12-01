# Restaurant Menu and Sales Analytics

**Charity Umoh, Business Analyst | Business Intelligence**

**Power BI | Power Query | DAX | SQL | Python**

A menu and sales review of **5,370 orders** ($159,218) from a four cuisine restaurant, January to March 2023. I cleaned and prepared the data, modelled it as a star schema in Power BI with DAX measures and designed the report pages. I answered each question with SQL, reconciled every reported figure in Python, and wrote the findings up as a three page brief for the owner, delivered as an editable PowerPoint file.

**The questions:** which dishes earn their place on the menu, who the best customers are, and when the restaurant is quiet.

![Executive brief, page 1](images/brief_page1.png)

[Download the full brief (PowerPoint, editable)](report/executive_brief.pptx)

---

## Project overview

The owner wanted to know which dishes earn their place on the menu, which orders bring in the most money, and when the restaurant is quiet, so menu, staffing and promotion decisions rest on the sales records rather than on feel.

## Tools and technologies

| Stage | Tools |
|---|---|
| Data source | Two CSV extracts: order details (12,234 order lines) and menu items (32 dishes) |
| Data cleaning and preparation | Python (pandas), SQL, Power Query |
| Data model | Star schema: one fact table and three dimension tables |
| Measures | DAX |
| Visualisation | Power BI report pages, theme and layout; three page PowerPoint brief |
| Validation | SQL data quality checks and a Python script that recalculates every reported figure |

## Data cleaning and preparation

1. Converted order dates (month, day, year) and order times (12 hour clock) from text to date and time values.
2. Removed extra spaces from dish names and cuisine categories.
3. Kept the 137 order lines with no item recorded and linked them to an "Item not recorded" menu entry, so no order disappears from the totals. 27 orders had no item recorded at all.
4. Built a date table for the 90 trading days and an hour table that groups each hour into lunch, afternoon, dinner and late.
5. Ran six data quality checks before loading the model. Four must pass: row counts match the source file, no duplicate order lines, every item ID exists on the menu and every order falls between January and March 2023. Two are flagged for the reader: the 137 lines and 27 orders with no item recorded.

## Power BI

| Part | What I built | Files |
|---|---|---|
| Power Query | Loads the four cleaned model tables with the correct data types | [`data/model/`](data/model/) |
| Data model | Star schema: `fact_order_line` with `dim_menu_item`, `dim_date` and `dim_hour` | [`images/model_restaurant.png`](images/model_restaurant.png) |
| DAX measures | Revenue, orders, average order value, items per order, orders per trading day, menu class (menu engineering) and dish popularity rank | [`powerbi/measures.dax`](powerbi/measures.dax) |
| Report | Two pages, menu and customers, then sales patterns: KPI cards across the top and each visual in its own box with its insight below it | [`powerbi/dashboard_layout.md`](powerbi/dashboard_layout.md) |
| Theme | Sage, with tomato kept for problem areas only | [`powerbi/theme_restaurant.json`](powerbi/theme_restaurant.json) |

![Data model](images/model_restaurant.png)

## Analysis areas

1. Revenue and items sold by cuisine.
2. Which dishes sell well and earn well, and which do neither.
3. What the highest spending orders contain, and how order size affects revenue.
4. Busy and quiet days and hours, especially lunch.
5. How daily order volume moved across the quarter.

## What the data shows

| Theme | Finding | Evidence |
|---|---|---|
| Cuisine | Italian dishes earned more per item sold | 24% of items sold, 31% of revenue |
| Menu performance | Nine dishes generated 43% of revenue | 7 dishes below both menu benchmarks (362 orders, $13.95) generated 11% |
| Highest spending orders | Italian made up a larger share of the highest spending orders | 36% of revenue in the top 10% of orders, 31% across all orders |
| Order size | Orders of five or more items generated 13% of revenue | 3% of orders; 38% of orders contained a single item |
| Lunch demand | Tuesday and Wednesday lunch averaged 45% fewer orders | 10.7 orders per day against 19.6 on other days |
| Dish revenue | Korean Beef Bowl led dish revenue at $10,555 | More than seven times Chicken Tacos, the lowest at $1,470 |
| Monthly orders | Daily order volume held steady across the quarter | 59.5, 60.2 and 59.4 orders per trading day |
| Weekday orders | Wednesday averaged 23% fewer orders than Monday | 52.5 against 68.1 orders per trading day |
| Hourly orders | Noon and 5 p.m. were the busiest hours | 647 and 623 orders; 357 at 3 p.m. |
| Cuisine volume | Asian dishes sold the most items, while Italian led revenue | Asian 3,470 items; Italian earned 42% more than Mexican on almost the same number of items |
| Most ordered dishes | Hamburger and Edamame were almost tied for first | 622 and 620 times |
| Price bands | Dishes priced at $15 or more generated 41% of revenue | 31% of items sold |

## Proposed actions

1. **Run a four week midweek lunch offer** on Tuesday and Wednesday. Compare orders per day with the 10.7 baseline and track revenue and contribution after discounts.
2. **Review the seven dishes below both benchmarks**, starting with Chicken Tacos, Potstickers and Chips & Guacamole. Check ingredient cost and contribution per dish before changing the recipe, price or menu placement.
3. **Feature an existing Italian dish** and track average order value and contribution per order.
4. **Test suggesting a side or drink** with a main dish and track how often customers add one.
5. **Compare staffing with orders by hour and weekday** to see where the busiest shifts need more cover.
6. **Check how 137 order lines were created at the till** without a menu item, and link each sale line to the correct item.

![Executive brief, page 2: sales patterns](images/brief_page2.png)

![Executive brief, page 3: findings, actions and data model](images/brief_page3.png)

---

## How I validated it

| Layer | What it does | Files |
|---|---|---|
| **Database** | Star schema in DuckDB: `fact_order_line` (12,234 rows) with `dim_date`, `dim_hour` and `dim_menu_item`. Missing items point to a "not recorded" member, so nothing is dropped | [`sql/01_create_schema.sql`](sql/01_create_schema.sql), [`sql/02_load_from_staging.sql`](sql/02_load_from_staging.sql) |
| **SQL** | 11 views, one per question, using CTEs and window functions (`NTILE`, `RANK`, `MEDIAN`, `SUM() OVER`) | [`sql/03_analysis_views.sql`](sql/03_analysis_views.sql) |
| **Data quality** | 6 checks: 4 blocking, 2 flagged source issues | [`sql/04_data_quality_checks.sql`](sql/04_data_quality_checks.sql) |
| **Python** | Build pipeline, 57 figure reconciliation, charts, data model diagram, brief (HTML preview and PowerPoint) | [`python/`](python/) |

### Run it

```bash
pip install duckdb pandas matplotlib playwright
cd python
python build_database.py      # builds data/restaurant.duckdb, runs quality checks, exports data/model/*.csv
python validate_findings.py   # 57 figures; exits 1 on any mismatch
python make_charts.py
python draw_data_model.py     # Power BI model view style, needs Playwright and Chrome
python build_brief.py         # HTML preview + report/brief_content.json
python render_brief.py        # page images for this README
node build_pptx.js            # report/executive_brief.pptx (needs pptxgenjs and sharp)
```

### Data notes

- Menu benchmarks are the median dish: 362 orders and $13.95. Nine dishes are at or above both; seven are below both.
- Lunch is orders placed from 11 a.m. to 2 p.m. Orders per day divide by trading days for each weekday (13 of each, 12 Saturdays). Orders were recorded on all 90 days.
- The top 10% of orders is the first decile by spend (535 of the 5,343 orders that contain items).
- 137 order lines have no item recorded and 27 orders contain nothing else. They are kept in the model and excluded from item and cuisine figures.
- Typefaces: Libre Caslon Text and Work Sans, under the SIL Open Font License, in `assets/fonts`.

---

**Tools:** SQL (DuckDB), Python (pandas, matplotlib), Power BI, Excel

[Connect with me on LinkedIn](https://www.linkedin.com/in/umoh-charity-7065a5105/)
