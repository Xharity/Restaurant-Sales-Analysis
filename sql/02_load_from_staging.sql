-- =====================================================================
-- 02  Load the star schema from stg_order_details and stg_menu_items
-- =====================================================================

INSERT INTO dim_menu_item
SELECT menu_item_id, TRIM(item_name), TRIM(category), price FROM stg_menu_items
UNION ALL
SELECT -1, 'Item not recorded', 'Not recorded', NULL;

INSERT INTO dim_date
SELECT DISTINCT
    CAST(strftime(order_date, '%Y%m%d') AS INTEGER),
    order_date,
    month(order_date),
    strftime(order_date, '%b'),
    dayname(order_date),
    isodow(order_date)
FROM stg_order_details;

INSERT INTO dim_hour
SELECT h,
       lpad(CAST(h AS VARCHAR), 2, '0') || ':00',
       CASE WHEN h BETWEEN 11 AND 13 THEN 'Lunch'
            WHEN h BETWEEN 14 AND 16 THEN 'Afternoon'
            WHEN h BETWEEN 17 AND 20 THEN 'Dinner'
            ELSE 'Late' END
FROM range(0, 24) t(h);

INSERT INTO fact_order_line
SELECT
    s.order_details_id,
    s.order_id,
    CAST(strftime(s.order_date, '%Y%m%d') AS INTEGER),
    hour(s.order_time),
    COALESCE(s.item_id, -1),
    COALESCE(m.price, 0)
FROM stg_order_details s
LEFT JOIN stg_menu_items m ON m.menu_item_id = s.item_id;
