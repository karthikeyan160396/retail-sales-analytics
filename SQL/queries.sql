-- ============ Business questions answered with SQL ============

-- Q1. Headline KPIs
SELECT COUNT(*) AS orders, ROUND(SUM(net_revenue),0) AS net_revenue, ROUND(SUM(profit),0) AS profit,
       ROUND(100.0*SUM(profit)/SUM(net_revenue),1) AS margin_pct,
       ROUND(100.0*SUM(returned)/COUNT(*),1) AS return_rate_pct
FROM v_sales;

-- Q2. Revenue by year and category (joins + GROUP BY)
SELECT year, category, ROUND(SUM(net_revenue),0) AS net_revenue, ROUND(SUM(profit),0) AS profit
FROM v_sales GROUP BY year, category ORDER BY year, net_revenue DESC;

-- Q3. Monthly revenue with MoM growth (CTE + LAG window function)
WITH monthly AS (
  SELECT year_month, SUM(net_revenue) AS revenue FROM v_sales GROUP BY year_month)
SELECT year_month, ROUND(revenue,0) AS revenue,
       ROUND(100.0*(revenue - LAG(revenue) OVER (ORDER BY year_month))
             / LAG(revenue) OVER (ORDER BY year_month),1) AS mom_growth_pct
FROM monthly ORDER BY year_month;

-- Q4. Year-over-year growth by region (self-join on conditional aggregation)
SELECT region,
       ROUND(SUM(CASE WHEN year='2024' THEN net_revenue END),0) AS rev_2024,
       ROUND(SUM(CASE WHEN year='2025' THEN net_revenue END),0) AS rev_2025,
       ROUND(100.0*(SUM(CASE WHEN year='2025' THEN net_revenue END)
                  / SUM(CASE WHEN year='2024' THEN net_revenue END) - 1),1) AS yoy_pct
FROM v_sales GROUP BY region ORDER BY yoy_pct DESC;

-- Q5. Top 3 products by profit inside each category (RANK window function)
SELECT * FROM (
  SELECT category, product_name, ROUND(SUM(profit),0) AS profit,
         RANK() OVER (PARTITION BY category ORDER BY SUM(profit) DESC) AS rnk
  FROM v_sales GROUP BY category, product_name)
WHERE rnk <= 3 ORDER BY category, rnk;

-- Q6. Does discounting hurt margin? (bucketed aggregation)
SELECT CASE WHEN discount=0 THEN '0%' WHEN discount<=0.10 THEN '5-10%' WHEN discount<=0.20 THEN '15-20%' ELSE '25%' END AS discount_band,
       COUNT(*) AS orders, ROUND(SUM(net_revenue),0) AS revenue,
       ROUND(100.0*SUM(profit)/SUM(net_revenue),1) AS margin_pct
FROM v_sales WHERE returned=0 GROUP BY discount_band ORDER BY MIN(discount);

-- Q7. Return rate by category (subquery filter with HAVING)
SELECT category, COUNT(*) AS orders, SUM(returned) AS returns,
       ROUND(100.0*SUM(returned)/COUNT(*),1) AS return_rate_pct
FROM v_sales GROUP BY category
HAVING COUNT(*) > (SELECT AVG(n) FROM (SELECT COUNT(*) n FROM v_sales GROUP BY category)) * 0.5
ORDER BY return_rate_pct DESC;

-- Q8. Top 10 customers and their share of revenue (running total with window SUM)
WITH cust AS (SELECT customer_id, segment, SUM(net_revenue) AS revenue FROM v_sales GROUP BY customer_id, segment),
     tot AS (SELECT SUM(revenue) AS t FROM cust)
SELECT customer_id, segment, ROUND(revenue,0) AS revenue,
       ROUND(100.0*revenue/t,2) AS pct_of_total,
       ROUND(100.0*SUM(revenue) OVER (ORDER BY revenue DESC)/t,2) AS cumulative_pct
FROM cust, tot ORDER BY revenue DESC LIMIT 10;

-- Q9. Customers with no purchase in the last 90 days of data (anti-join / NOT EXISTS) -> churn risk
SELECT c.customer_id, c.segment, c.region
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id=c.customer_id
                  AND o.order_date >= date((SELECT MAX(order_date) FROM orders), '-90 day'))
ORDER BY c.customer_id LIMIT 10;
