-- =====================================================================
-- 04  Data quality checks
-- "Blocking" checks must return 0. "Flag" checks report source issues
-- that stay visible in the report.
-- =====================================================================
SELECT 'Blocking' AS level, 'Row count matches staging' AS check_name,
       ABS((SELECT COUNT(*) FROM fact_order_line) - (SELECT COUNT(*) FROM stg_order_details)) AS failures
UNION ALL
SELECT 'Blocking', 'Duplicate order line IDs', COUNT(*) - COUNT(DISTINCT order_line_id) FROM fact_order_line
UNION ALL
SELECT 'Blocking', 'Item IDs not found on the menu',
       COUNT(*) FROM stg_order_details s
       WHERE s.item_id IS NOT NULL AND s.item_id NOT IN (SELECT menu_item_id FROM stg_menu_items)
UNION ALL
SELECT 'Blocking', 'Orders dated outside January to March 2023',
       COUNT(*) FROM dim_date WHERE full_date NOT BETWEEN DATE '2023-01-01' AND DATE '2023-03-31'
UNION ALL
SELECT 'Flag', 'Order lines with no item recorded', COUNT(*) FROM fact_order_line WHERE menu_item_key = -1
UNION ALL
SELECT 'Flag', 'Orders with no item recorded at all',
       COUNT(*) FROM (SELECT order_id FROM fact_order_line GROUP BY order_id HAVING MAX(menu_item_key) = -1) x;
