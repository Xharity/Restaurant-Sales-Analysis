# Power BI dashboard layout

## Page 1: Menu and customers

Canvas 1280 × 720, theme `theme_restaurant.json`. A sage band runs across the top holding the title and KPI cards. Each visual sits in a rounded box with its story in a tinted strip along the bottom (tomato tint when it flags a problem).

| Zone | Position (x, y, w, h) | Visual | Content |
|---|---|---|---|
| Top band | 0, 0, 1280, 190 | Text + 6 cards | Revenue · Orders · Average Order Value · Share of Revenue (Stars) · Share of Revenue (Dogs) · Tue/Wed lunch Orders per Trading Day |
| Row 1 | y 202, h 250, w 400 at x 24 / 440 / 856 | Clustered bar · scatter · clustered bar | Share of Items vs Share of Revenue by cuisine · Items Sold vs price with median lines, coloured by Menu Class · Cuisine mix of the top 10% of orders |
| Row 2 | y 462, h 250, w 400 at x 24 / 440 / 856 | Clustered column · matrix heatmap · bar | Share of orders and revenue by items per order · Orders per Trading Day by weekday × hour · Top and bottom five dishes by Revenue |
| Slicers | collapsible right panel | Month, Cuisine, Daypart |

## Page 2: Sales patterns

Same band, box and story strip design as page 1.

| Zone | Position (x, y, w, h) | Visual | Content |
|---|---|---|---|
| Top band | 0, 0, 1280, 190 | Text + 6 cards | Items Sold, Orders per Trading Day, busiest hour, busiest day, quietest day (tomato), most ordered dish |
| Row 1 | y 202, h 250, w 400 at x 24 / 440 / 856 | Column, column, column | Orders by month with Orders per Trading Day as data label; Orders per Trading Day by weekday (Monday basil, Wednesday tomato); Orders by hour, 11:00 to 22:00 |
| Row 2 | y 462, h 250, w 400 at x 24 / 440 / 856 | Bar, bar, clustered column | Items Sold by cuisine; top 5 dishes by Items Sold (Top N filter); Share of Items vs Share of Revenue by price band |
