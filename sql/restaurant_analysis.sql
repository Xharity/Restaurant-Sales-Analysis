-- Restaurant Orders Analysis (SQL Server)
-- Tables: menu_items (menu_item_id, item_name, category, price)
--         order_details (order_details_id, order_id, order_date, order_time, item_id)
-- Period: 1 January to 31 March 2023

-- 1. Headline KPIs across all orders (lines with no item_id add no revenue)
SELECT
    SUM(m.price)                                         AS total_revenue,
    COUNT(DISTINCT o.order_id)                           AS total_orders,
    COUNT(o.item_id)                                     AS items_sold,
    SUM(m.price) / COUNT(DISTINCT o.order_id)            AS avg_order_value
FROM order_details o
LEFT JOIN menu_items m ON m.menu_item_id = o.item_id;

-- 2. Data quality: order lines with no item recorded
SELECT COUNT(*) AS blank_item_lines
FROM order_details
WHERE item_id IS NULL;

-- 3. Revenue, volume and revenue per menu item by cuisine
SELECT
    m.category,
    COUNT(DISTINCT m.menu_item_id)                       AS menu_items,
    COUNT(o.item_id)                                     AS items_sold,
    SUM(m.price)                                         AS revenue,
    CAST(SUM(m.price) * 100.0 / SUM(SUM(m.price)) OVER () AS DECIMAL(5,1)) AS revenue_pct,
    SUM(m.price) / COUNT(DISTINCT m.menu_item_id)        AS revenue_per_menu_item
FROM order_details o
JOIN menu_items m ON m.menu_item_id = o.item_id
GROUP BY m.category
ORDER BY revenue DESC;

-- 4. Most and least ordered items, with revenue
SELECT m.item_name, m.category, m.price,
       COUNT(o.item_id) AS times_ordered,
       SUM(m.price)     AS revenue
FROM order_details o
JOIN menu_items m ON m.menu_item_id = o.item_id
GROUP BY m.item_name, m.category, m.price
ORDER BY times_ordered DESC;

-- 5. Cuisine mix of the top 10% of orders by spend
WITH order_spend AS (
    SELECT o.order_id, SUM(m.price) AS spend,
           NTILE(10) OVER (ORDER BY SUM(m.price) DESC) AS spend_decile
    FROM order_details o
    JOIN menu_items m ON m.menu_item_id = o.item_id
    GROUP BY o.order_id
)
SELECT m.category,
       CAST(SUM(m.price) * 100.0 / SUM(SUM(m.price)) OVER () AS DECIMAL(5,1)) AS revenue_pct_top10
FROM order_details o
JOIN menu_items m  ON m.menu_item_id = o.item_id
JOIN order_spend s ON s.order_id = o.order_id
WHERE s.spend_decile = 1
GROUP BY m.category
ORDER BY revenue_pct_top10 DESC;

-- 6. Orders by hour of day
SELECT DATEPART(HOUR, order_time) AS order_hour,
       COUNT(DISTINCT order_id)   AS orders
FROM order_details
GROUP BY DATEPART(HOUR, order_time)
ORDER BY order_hour;

-- 7. Average orders per trading day, by weekday
SELECT DATENAME(WEEKDAY, order_date) AS weekday,
       CAST(COUNT(DISTINCT order_id) * 1.0 / COUNT(DISTINCT order_date) AS DECIMAL(6,1)) AS orders_per_day
FROM order_details
GROUP BY DATENAME(WEEKDAY, order_date)
ORDER BY orders_per_day DESC;
