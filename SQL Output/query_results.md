### Q1. Headline KPIs

|   orders |   net_revenue |     profit |   margin_pct |   return_rate_pct |
|---------:|--------------:|-----------:|-------------:|------------------:|
|     6000 |   8.78522e+07 | 1.8687e+07 |         21.3 |               5.2 |

### Q2. Revenue by year and category (joins + GROUP BY)

|   year | category    |   net_revenue |           profit |
|-------:|:------------|--------------:|-----------------:|
|   2024 | Electronics |   1.77554e+07 |      2.71894e+06 |
|   2024 | Furniture   |   1.42708e+07 |      3.29252e+06 |
|   2024 | Sports      |   5.41766e+06 |      1.50488e+06 |
|   2024 | Clothing    |   3.57192e+06 |      1.42249e+06 |
|   2024 | Grocery     |   2.04526e+06 | 202252           |
|   2025 | Electronics |   1.76623e+07 |      2.61398e+06 |
|   2025 | Furniture   |   1.53321e+07 |      3.57735e+06 |
|   2025 | Sports      |   5.58478e+06 |      1.60676e+06 |
|   2025 | Clothing    |   3.89755e+06 |      1.50944e+06 |
|   2025 | Grocery     |   2.31444e+06 | 238435           |

### Q3. Monthly revenue with MoM growth (CTE + LAG window function)

| year_month   |     revenue |   mom_growth_pct |
|:-------------|------------:|-----------------:|
| 2024-01      | 2.63023e+06 |            nan   |
| 2024-02      | 3.10067e+06 |             17.9 |
| 2024-03      | 3.21203e+06 |              3.6 |
| 2024-04      | 3.09362e+06 |             -3.7 |
| 2024-05      | 4.06681e+06 |             31.5 |
| 2024-06      | 2.88972e+06 |            -28.9 |
| 2024-07      | 3.2805e+06  |             13.5 |
| 2024-08      | 3.37286e+06 |              2.8 |
| 2024-09      | 3.186e+06   |             -5.5 |
| 2024-10      | 4.54691e+06 |             42.7 |
| 2024-11      | 4.51212e+06 |             -0.8 |
| 2024-12      | 5.16966e+06 |             14.6 |
| 2025-01      | 3.30739e+06 |            -36   |
| 2025-02      | 2.43833e+06 |            -26.3 |
| 2025-03      | 3.39526e+06 |             39.2 |
| 2025-04      | 3.13366e+06 |             -7.7 |
| 2025-05      | 3.58928e+06 |             14.5 |
| 2025-06      | 3.01665e+06 |            -16   |
| 2025-07      | 3.38725e+06 |             12.3 |
| 2025-08      | 4.04342e+06 |             19.4 |
| 2025-09      | 3.60294e+06 |            -10.9 |
| 2025-10      | 4.58025e+06 |             27.1 |
| 2025-11      | 4.71367e+06 |              2.9 |
| 2025-12      | 5.58301e+06 |             18.4 |

### Q4. Year-over-year growth by region (self-join on conditional aggregation)

| region   |    rev_2024 |    rev_2025 |   yoy_pct |
|:---------|------------:|------------:|----------:|
| East     | 5.80234e+06 | 6.93751e+06 |      19.6 |
| West     | 1.39287e+07 | 1.4897e+07  |       7   |
| South    | 1.52264e+07 | 1.53493e+07 |       0.8 |
| North    | 8.1037e+06  | 7.6073e+06  |      -6.1 |

### Q5. Top 3 products by profit inside each category (RANK window function)

| category    | product_name     |           profit |   rnk |
|:------------|:-----------------|-----------------:|------:|
| Clothing    | Jacket           | 794560           |     1 |
| Clothing    | Sneakers         | 725040           |     2 |
| Clothing    | Kurta            | 587835           |     3 |
| Electronics | Laptop           |      1.85484e+06 |     1 |
| Electronics | Smartwatch       |      1.18548e+06 |     2 |
| Electronics | Tablet           | 870450           |     3 |
| Furniture   | Sofa             |      2.1472e+06  |     1 |
| Furniture   | Desk             |      1.80084e+06 |     2 |
| Furniture   | Bookshelf        |      1.1867e+06  |     3 |
| Grocery     | Coffee 1kg       | 123728           |     1 |
| Grocery     | Snacks Box       | 115890           |     2 |
| Grocery     | Rice 25kg        | 108954           |     3 |
| Sports      | Dumbbell Set     | 960300           |     1 |
| Sports      | Cricket Bat      | 777210           |     2 |
| Sports      | Badminton Racket | 500110           |     3 |

### Q6. Does discounting hurt margin? (bucketed aggregation)

| discount_band   |   orders |     revenue |   margin_pct |
|:----------------|---------:|------------:|-------------:|
| 0%              |     2833 | 4.6419e+07  |         26.3 |
| 5-10%           |     1548 | 2.34515e+07 |         20.6 |
| 15-20%          |     1041 | 1.43365e+07 |         11.3 |
| 25%             |      264 | 3.64522e+06 |          1.4 |

### Q7. Return rate by category (subquery filter with HAVING)

| category    |   orders |   returns |   return_rate_pct |
|:------------|---------:|----------:|------------------:|
| Clothing    |     1166 |       105 |               9   |
| Grocery     |     1244 |        64 |               5.1 |
| Electronics |     1127 |        53 |               4.7 |
| Furniture   |     1207 |        50 |               4.1 |
| Sports      |     1256 |        42 |               3.3 |

### Q8. Top 10 customers and their share of revenue (running total with window SUM)

| customer_id   | segment        |          revenue |   pct_of_total |   cumulative_pct |
|:--------------|:---------------|-----------------:|---------------:|-----------------:|
| C0280         | Consumer       |      2.07199e+06 |           2.36 |             2.36 |
| C0156         | Small Business |      1.2142e+06  |           1.38 |             3.74 |
| C0335         | Corporate      |      1.03089e+06 |           1.17 |             4.91 |
| C0311         | Corporate      | 948248           |           1.08 |             5.99 |
| C0201         | Small Business | 869228           |           0.99 |             6.98 |
| C0416         | Consumer       | 721323           |           0.82 |             7.8  |
| C0360         | Consumer       | 707578           |           0.81 |             8.61 |
| C0002         | Consumer       | 672063           |           0.76 |             9.37 |
| C0283         | Corporate      | 641880           |           0.73 |            10.1  |
| C0130         | Small Business | 637315           |           0.73 |            10.83 |

### Q9. Customers with no purchase in the last 90 days of data (anti-join / NOT EXISTS) -> churn risk

| customer_id   | segment        | region   |
|:--------------|:---------------|:---------|
| C0005         | Small Business | North    |
| C0010         | Corporate      | East     |
| C0012         | Corporate      | South    |
| C0018         | Small Business | South    |
| C0024         | Consumer       | South    |
| C0030         | Consumer       | South    |
| C0039         | Consumer       | West     |
| C0040         | Small Business | South    |
| C0041         | Corporate      | East     |
| C0043         | Consumer       | West     |
