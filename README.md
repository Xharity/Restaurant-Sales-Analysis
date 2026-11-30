# Restaurant Orders and Menu Performance (Q1 2023)

**Charity Umoh, Business Analyst | Business Intelligence**

Three months of orders for a restaurant serving four cuisines: $159,218 in revenue from 5,370 orders. The owner wanted to know **which dishes earn their place on the menu, who the best customers are, and which cuisine to grow next.**

![Cuisine spend](images/cuisine_spend.png)

---

## The short answer

Italian is the cuisine to grow. It brings in the most revenue from fewer orders, and the highest spending customers lean on it even more. Asian dishes are the reliable volume engine. Mexican has the most menu space for the least return and is the first place to trim.

## Headline numbers

| Revenue | Orders | Items sold | Average order value | Items per order |
|---|---|---|---|---|
| $159,218 | 5,370 | 12,097 | $29.65 | 2.25 |

## Key findings

**1. Italian earns the most from the fewest items.**
Italian is 31.1% of revenue but only 24.4% of items sold, because it has the highest average price ($16.78). Among the top 10% of orders by spend, Italian rises to 36.3% of revenue.

**2. Asian is the volume engine.**
Asian dishes are the most ordered (28.7% of items) and earn the most per menu item ($5,840 each). The Korean Beef Bowl is the single biggest earner on the menu at $10,555.

**3. Mexican takes the most menu space for the least return.**
Mexican has 9 dishes on the menu but earns only $3,866 per dish, the lowest of any cuisine. Three of the five lowest earning items are Mexican, including the Chicken Tacos, which is the least ordered item at 123 orders.

**4. Popular is not the same as profitable.**
The Hamburger is the most ordered item (622) and Edamame is second (620). But at $5.00, Edamame earns less than a third of what the Korean Beef Bowl brings in from a similar number of orders.

**5. Two rushes drive the day.**
Lunch (12:00 to 13:59) accounts for 23.1% of orders and early dinner (17:00 to 18:59) another 22.7%.

**6. Monday is the busiest day, Wednesday the quietest.**
Monday averages 68.1 orders per trading day against 52.5 on Wednesday.

## What I would recommend

These are proposals for discussion, based on what the data shows.

1. **Develop more Italian dishes.** It is what the highest value customers choose, and it carries the highest price point.
2. **Protect and promote the Asian bestsellers.** Keep the Korean Beef Bowl and Tofu Pad Thai prominent on the menu.
3. **Trim the Mexican menu.** Review the Chicken Tacos, Cheese Quesadillas and Chips & Guacamole first. Fewer, stronger dishes would cut prep and waste.
4. **Pair low price favourites with higher value dishes.** Edamame and Fries are ordered often; offering them as add-ons to a main can lift order value.
5. **Fix order capture at the till.** 137 order lines (1.1%) have no item recorded, and 27 orders contain nothing at all. That is lost revenue visibility.

## Dashboard

![Dashboard](https://github.com/Xharity/Restaurant-Sales-Analysis/assets/173803485/a73ad9b0-ea34-4f20-8709-ee9969423878)

## How I built it

| Step | What I did |
|---|---|
| Data | Two tables: `menu_items` (32 dishes, 4 cuisines, prices) and `order_details` (12,234 order lines, 1 January to 31 March 2023). |
| Checks | Joined the tables on item ID. Found 137 lines with no item recorded and excluded them from revenue, keeping them visible as a data quality finding. |
| SQL | SQL Server joins, aggregations, window functions (`NTILE`, `SUM() OVER`) and CTEs for item, cuisine, customer spend and timing analysis. All queries are in [`sql/restaurant_analysis.sql`](sql/restaurant_analysis.sql). |
| Power BI | Cuisine and item performance, order timing, and high value order profile. |

**Method note.** "Top 10% of orders" means the 535 orders with the highest total spend (the top decile of the 5,343 orders that contain items). Weekday comparisons use orders per trading day.

---

**Tools:** SQL Server, Power BI, Excel

[Connect with me on LinkedIn](https://www.linkedin.com/in/umoh-charity-7065a5105/)
