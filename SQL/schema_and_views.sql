-- Tables are loaded from ../data/*.csv by build_db.py
-- Flat analytical view. Net revenue / profit EXCLUDE returned orders.
DROP VIEW IF EXISTS v_sales;
CREATE VIEW v_sales AS
SELECT o.order_id,
       o.order_date,
       strftime('%Y-%m', o.order_date)               AS year_month,
       strftime('%Y',    o.order_date)               AS year,
       c.customer_id, c.segment, c.region, c.city,
       p.product_id, p.product_name, p.category,
       o.quantity, o.discount, o.ship_mode, o.returned,
       p.list_price, p.unit_cost,
       ROUND(o.quantity * p.list_price * (1 - o.discount) * (1 - o.returned), 2) AS net_revenue,
       ROUND(o.quantity * p.unit_cost * (1 - o.returned), 2)                      AS cogs,
       ROUND(o.quantity * p.list_price * (1 - o.discount) * (1 - o.returned)
           - o.quantity * p.unit_cost * (1 - o.returned), 2)                      AS profit
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN products  p ON p.product_id  = o.product_id;
