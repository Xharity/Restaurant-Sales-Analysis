-- =====================================================================
-- Restaurant Menu and Sales Analytics
-- 01  Star schema (grain: one row per item line on an order)
-- Engine: DuckDB (ANSI SQL; ports to SQL Server with minor type changes)
-- =====================================================================

DROP TABLE IF EXISTS fact_order_line;
DROP TABLE IF EXISTS dim_menu_item;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_hour;

CREATE TABLE dim_menu_item (
    menu_item_key  INTEGER PRIMARY KEY,       -- source menu_item_id; -1 = item not recorded
    item_name      VARCHAR(40) NOT NULL,
    cuisine        VARCHAR(20) NOT NULL,
    price          DECIMAL(6,2)               -- NULL for the "not recorded" member
);

CREATE TABLE dim_date (
    date_key       INTEGER PRIMARY KEY,       -- yyyymmdd
    full_date      DATE NOT NULL,
    month_no       SMALLINT NOT NULL,
    month_name     VARCHAR(3) NOT NULL,
    day_name       VARCHAR(9) NOT NULL,
    day_of_week    SMALLINT NOT NULL          -- 1 = Monday
);

CREATE TABLE dim_hour (
    hour_key       SMALLINT PRIMARY KEY,
    hour_label     VARCHAR(5) NOT NULL,
    daypart        VARCHAR(12) NOT NULL       -- Lunch / Afternoon / Dinner / Late
);

CREATE TABLE fact_order_line (
    order_line_id  INTEGER PRIMARY KEY,
    order_id       INTEGER NOT NULL,
    date_key       INTEGER NOT NULL REFERENCES dim_date(date_key),
    hour_key       SMALLINT NOT NULL REFERENCES dim_hour(hour_key),
    menu_item_key  INTEGER NOT NULL REFERENCES dim_menu_item(menu_item_key),
    line_revenue   DECIMAL(8,2) NOT NULL      -- menu price; 0 when the item was not recorded
);
