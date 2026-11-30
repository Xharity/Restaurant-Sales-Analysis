-- =====================================================================
-- 03  Analysis views: one per business question
-- Lines with no item recorded are excluded from item and cuisine views
-- and kept visible in the data quality checks.
-- =====================================================================

-- Q1. Headline figures
CREATE OR REPLACE VIEW vw_headline AS
SELECT
    SUM(line_revenue)                                                   AS revenue,
    COUNT(DISTINCT order_id)                                            AS orders,
    SUM(CASE WHEN menu_item_key <> -1 THEN 1 ELSE 0 END)                AS items_sold,
    ROUND(SUM(line_revenue) / COUNT(DISTINCT order_id), 2)              AS avg_order_value,
    ROUND(SUM(CASE WHEN menu_item_key <> -1 THEN 1 ELSE 0 END) * 1.0 / COUNT(DISTINCT order_id), 2) AS items_per_order
FROM fact_order_line;

-- Q2. Cuisine: share of revenue against share of items sold
CREATE OR REPLACE VIEW vw_cuisine AS
SELECT
    m.cuisine,
    COUNT(DISTINCT m.menu_item_key)                                     AS dishes_on_menu,
    COUNT(*)                                                            AS items_sold,
    SUM(f.line_revenue)                                                 AS revenue,
    ROUND(SUM(f.line_revenue) * 1.0 / SUM(SUM(f.line_revenue)) OVER (), 4) AS share_of_revenue,
    ROUND(COUNT(*) * 1.0 / SUM(COUNT(*)) OVER (), 4)                    AS share_of_items,
    ROUND(SUM(f.line_revenue) / COUNT(DISTINCT m.menu_item_key), 0)     AS revenue_per_dish
FROM fact_order_line f
JOIN dim_menu_item m ON m.menu_item_key = f.menu_item_key
WHERE f.menu_item_key <> -1
GROUP BY m.cuisine;

-- Q3. Menu engineering: popularity and price against the menu medians
CREATE OR REPLACE VIEW vw_menu_engineering AS
WITH items AS (
    SELECT m.item_name, m.cuisine, m.price,
           COUNT(*)            AS times_ordered,
           SUM(f.line_revenue) AS revenue
    FROM fact_order_line f
    JOIN dim_menu_item m ON m.menu_item_key = f.menu_item_key
    WHERE f.menu_item_key <> -1
    GROUP BY m.item_name, m.cuisine, m.price
), med AS (
    SELECT MEDIAN(times_ordered) AS med_orders, MEDIAN(price) AS med_price FROM items
)
SELECT
    i.*,
    CASE
        WHEN i.times_ordered >= med.med_orders AND i.price >= med.med_price THEN 'Star'
        WHEN i.times_ordered >= med.med_orders                           THEN 'Workhorse'
        WHEN i.price >= med.med_price                                    THEN 'Puzzle'
        ELSE 'Dog'
    END                                                                 AS menu_class,
    RANK() OVER (ORDER BY i.revenue DESC)                               AS revenue_rank,
    med.med_orders,
    med.med_price
FROM items i CROSS JOIN med;

-- Q4. Who spends most: cuisine mix of the top 10% of orders by spend
CREATE OR REPLACE VIEW vw_top_order_mix AS
WITH order_spend AS (
    SELECT order_id, SUM(line_revenue) AS spend,
           NTILE(10) OVER (ORDER BY SUM(line_revenue) DESC, order_id) AS spend_decile
    FROM fact_order_line
    WHERE menu_item_key <> -1
    GROUP BY order_id
)
SELECT
    m.cuisine,
    ROUND(SUM(CASE WHEN o.spend_decile = 1 THEN f.line_revenue ELSE 0 END) * 1.0
          / SUM(SUM(CASE WHEN o.spend_decile = 1 THEN f.line_revenue ELSE 0 END)) OVER (), 4) AS share_top_10pct,
    ROUND(SUM(f.line_revenue) * 1.0 / SUM(SUM(f.line_revenue)) OVER (), 4) AS share_all_orders
FROM fact_order_line f
JOIN order_spend o   ON o.order_id = f.order_id
JOIN dim_menu_item m ON m.menu_item_key = f.menu_item_key
WHERE f.menu_item_key <> -1
GROUP BY m.cuisine;

-- Q5. Basket size: how many items per order, and what each size brings in
CREATE OR REPLACE VIEW vw_basket_size AS
WITH o AS (
    SELECT order_id, COUNT(*) AS items, SUM(line_revenue) AS spend
    FROM fact_order_line
    WHERE menu_item_key <> -1
    GROUP BY order_id
)
SELECT
    CASE WHEN items >= 5 THEN '5 or more' ELSE CAST(items AS VARCHAR) END AS basket,
    MIN(items)                                                          AS sort_order,
    COUNT(*)                                                            AS orders,
    ROUND(COUNT(*) * 1.0 / SUM(COUNT(*)) OVER (), 4)                    AS share_of_orders,
    SUM(spend)                                                          AS revenue,
    ROUND(SUM(spend) * 1.0 / SUM(SUM(spend)) OVER (), 4)                AS share_of_revenue
FROM o
GROUP BY CASE WHEN items >= 5 THEN '5 or more' ELSE CAST(items AS VARCHAR) END;

-- Q6. When orders come in: average orders per trading day, by weekday and hour
CREATE OR REPLACE VIEW vw_weekday_hour AS
WITH days AS (
    SELECT day_name, COUNT(*) AS trading_days FROM dim_date GROUP BY day_name
)
SELECT
    d.day_name,
    d.day_of_week,
    h.hour_key,
    h.daypart,
    COUNT(DISTINCT f.order_id)                                          AS orders,
    ROUND(COUNT(DISTINCT f.order_id) * 1.0 / MAX(dy.trading_days), 2)   AS orders_per_day
FROM fact_order_line f
JOIN dim_date d  ON d.date_key = f.date_key
JOIN dim_hour h  ON h.hour_key = f.hour_key
JOIN days dy     ON dy.day_name = d.day_name
GROUP BY d.day_name, d.day_of_week, h.hour_key, h.daypart;

-- Q7. Revenue per trading day by month (is the business steady?)
CREATE OR REPLACE VIEW vw_monthly AS
SELECT
    d.month_no, d.month_name,
    SUM(f.line_revenue)                                                 AS revenue,
    COUNT(DISTINCT f.order_id)                                          AS orders,
    COUNT(DISTINCT d.full_date)                                         AS trading_days,
    ROUND(SUM(f.line_revenue) / COUNT(DISTINCT d.full_date), 2)         AS revenue_per_day
FROM fact_order_line f
JOIN dim_date d ON d.date_key = f.date_key
GROUP BY d.month_no, d.month_name;

-- Q8. Orders by hour of the day (all days)
CREATE OR REPLACE VIEW vw_orders_by_hour AS
SELECT
    h.hour_key, h.hour_label, h.daypart,
    COUNT(DISTINCT f.order_id)                                          AS orders,
    ROUND(COUNT(DISTINCT f.order_id) * 1.0 / SUM(COUNT(DISTINCT f.order_id)) OVER (), 4) AS share_of_orders
FROM fact_order_line f
JOIN dim_hour h ON h.hour_key = f.hour_key
GROUP BY h.hour_key, h.hour_label, h.daypart;

-- Q9. Orders by day of the week, per trading day
CREATE OR REPLACE VIEW vw_orders_by_day AS
SELECT
    d.day_name, d.day_of_week,
    COUNT(DISTINCT f.order_id)                                          AS orders,
    COUNT(DISTINCT d.full_date)                                         AS trading_days,
    ROUND(COUNT(DISTINCT f.order_id) * 1.0 / COUNT(DISTINCT d.full_date), 1) AS orders_per_day,
    ROUND(SUM(f.line_revenue) / COUNT(DISTINCT d.full_date), 2)         AS revenue_per_day
FROM fact_order_line f
JOIN dim_date d ON d.date_key = f.date_key
GROUP BY d.day_name, d.day_of_week;

-- Q10. Price bands: what sells at each price level
CREATE OR REPLACE VIEW vw_price_band AS
SELECT
    CASE WHEN m.price < 10 THEN 'Under $10'
         WHEN m.price < 15 THEN '$10 to $14.99'
         ELSE '$15 and over' END                                        AS price_band,
    CASE WHEN m.price < 10 THEN 1 WHEN m.price < 15 THEN 2 ELSE 3 END   AS sort_order,
    COUNT(DISTINCT m.menu_item_key)                                     AS dishes,
    COUNT(*)                                                            AS items_sold,
    ROUND(COUNT(*) * 1.0 / SUM(COUNT(*)) OVER (), 4)                    AS share_of_items,
    SUM(f.line_revenue)                                                 AS revenue,
    ROUND(SUM(f.line_revenue) * 1.0 / SUM(SUM(f.line_revenue)) OVER (), 4) AS share_of_revenue
FROM fact_order_line f
JOIN dim_menu_item m ON m.menu_item_key = f.menu_item_key
WHERE f.menu_item_key <> -1
GROUP BY 1, 2;

-- Q11. Most ordered dishes
CREATE OR REPLACE VIEW vw_most_ordered AS
SELECT
    m.item_name, m.cuisine, m.price,
    COUNT(*)                                                            AS times_ordered,
    RANK() OVER (ORDER BY COUNT(*) DESC)                                AS popularity_rank
FROM fact_order_line f
JOIN dim_menu_item m ON m.menu_item_key = f.menu_item_key
WHERE f.menu_item_key <> -1
GROUP BY m.item_name, m.cuisine, m.price;
