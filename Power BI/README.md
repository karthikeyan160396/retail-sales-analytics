# Project 3 - Power BI: Retail Sales Performance Dashboard

A .pbix file cannot be generated outside Power BI Desktop, so this folder is a complete build kit: the star-schema data, ready-to-paste DAX, Power Query steps and a page-by-page layout. Building takes about 60-90 minutes, and you will have a genuinely original dashboard you can explain.

## 1. Load and model (15 min)
1. Power BI Desktop > Get Data > Text/CSV > load the four files in `model/` (see `power_query_steps.m` for cleaning).
2. Model view - relationships (all many-to-one, single direction):
   - `fact_sales[order_date]` -> `dim_date[date]`
   - `fact_sales[customer_id]` -> `dim_customer[customer_id]`
   - `fact_sales[product_id]` -> `dim_product[product_id]`
3. Right-click `dim_date` > Mark as date table (column `date`). Hide the key columns in the fact table.
4. Paste measures from `dax_measures.dax` into a new table called `_Measures` (Home > Enter Data, empty table). Add the `Discount Band` calculated column to `fact_sales`.

**Check numbers (must match):** Net revenue 87,852,233 | Profit 18,687,050 | Margin 21.3% | Return rate 5.2% | Orders 6,000.

## 2. Dashboard layout (3 pages, 16:9)
**Page 1 - Executive Overview**
- Top row cards: Net Revenue, Profit, Profit Margin %, Orders, Return Rate % (card callout: Revenue YoY % with `YoY Color` conditional font)
- Line chart: `dim_date[year_month]` x [Net Revenue] with [Revenue 3M Rolling Avg] as a second line
- Clustered column: Net Revenue vs Revenue LY by `dim_date[month_name]`
- Filled map or bar: Net Revenue by `dim_customer[region]` (tooltip: Revenue YoY %)
- Slicers: Year, Category, Segment

**Page 2 - Products and Customers**
- Bar chart: Profit by `dim_product[product_name]`, filter Top N = 10 by [Profit]
- Matrix: Category > Product with [Net Revenue], [Profit Margin %] (data bars + conditional colors)
- Scatter: X = [Net Revenue], Y = [Profit Margin %], details = Product, size = [Orders] (find high-volume low-margin items)
- Table: Top 10 customers by [Net Revenue] with [Revenue Share %]
- Drill-through page: Customer detail (right-click customer > Drill through)

**Page 3 - Discounts and Returns**
- Column chart: [Profit Margin %] by `fact_sales[Discount Band]` (shows margin collapsing from about 26% to 1%)
- Bar: [Return Rate %] by Category (Clothing about 9% highlighted)
- Heat matrix: Region x Quarter [Revenue YoY %]
- Decomposition tree: Profit by Region > Category > Product
- Smart narrative or text box with 3 recommendations (below)

Design: navy `#1F3864` + blue `#2E75B6` + one red accent `#C0504D` for negatives, white background, left-aligned titles using `Title Revenue`. Add bookmarks for a Reset filters button.

## 3. Publish
Home > Publish to Power BI Service > pin visuals to a dashboard, then Share. (Matches the resume line about publishing to Power BI Service.)

## 4. Insights to present (verified in the SQL and Python projects)
1. Margin collapses with discount depth: 26.3% at no discount vs 1.4% at 25% off. Cap discounts at 15%.
2. Q4 delivers about a third of annual revenue. Build stock and campaigns from September.
3. East +19.6% YoY, North -6.1%. Reallocate marketing to East and investigate North.
4. Clothing returns are 9% vs 3-5% elsewhere. Review sizing guides and quality control.
5. Champions (RFM) are 138 of 500 customers but 53% of revenue. Protect them with loyalty offers.

## 5. STAR summary (2-minute project talk)
- **Situation:** Leadership had sales data in separate tables and no single view of revenue, profit, returns or discount impact.
- **Task:** Build an interactive dashboard to monitor KPIs and show what drives profit.
- **Action:** Modeled a star schema (fact + 3 dimensions), cleaned data in Power Query, wrote DAX for margin, YoY, MoM, YTD and rolling averages, built 3 pages with drill-through and slicers.
- **Result:** Showed discounts above 15% erase margin, Q4 concentration, regional divergence, and high Clothing returns, each with a clear recommendation.
- **Flow:** Problem > Dataset > Approach > Tools > Insights > Recommendations > Learning (what you would improve: add a cost-to-serve and a target vs actual measure).
