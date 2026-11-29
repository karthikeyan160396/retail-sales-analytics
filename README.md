# Retail Sales Analytics: SQL, Excel, Python and Power BI

End-to-end analysis of one retail dataset using four tools. The question: **which products and discounts really make money?**

> **Note:** The dataset is synthetic (6,000 orders, 500 customers, 25 products, Jan 2024 to Dec 2025), produced by a seeded script so every result is reproducible. It is not real company data.

## Key findings

| Finding | Result |
|---|---|
| Headline | Net revenue INR 87.9M (8.79 Cr), profit INR 18.7M, margin 21.3%, return rate 5.2% |
| Discounts | Margin falls from 26.3% (no discount) to 1.4% (25% discount) |
| Seasonality | Oct to Dec brings 33% of annual revenue |
| Regions | East +19.6% year on year, North -6.1% |
| Returns | Clothing 9.0% vs 3.3 to 5.1% in other categories |
| Customers | 138 of 500 customers ("Champions") generate 53% of revenue |

Net revenue and profit exclude returned orders. Profit = net revenue minus product cost (delivery costs excluded).

![Discounts vs margin](Screenshots/03_discount_vs_margin.png)
![Category revenue and margin](Screenshots/02_category_revenue_margin.png)

## Repository structure

| Folder / file | Contents |
|---|---|
| `Dataset/` | Synthetic CSV files (orders, customers, products) and the generator script |
| `SQL/` | SQLite database, view definition, 9 business queries, `build_db.py` |
| `SQL Output/` | Result of every query (one CSV each) and `query_results.md` |
| `Excel/` | `Sales_Analysis.xlsx` (about 18K formulas, KPI summary, 3 charts) and its build script |
| `Python/` | `sales_analysis.py` (Pandas, NumPy, Matplotlib), `findings.md`, RFM segments |
| `Power BI/` | Star-schema CSVs, DAX measures, Power Query steps, dashboard build guide |
| `Screenshots/` | Analysis charts (add your Power BI dashboard screenshot here) |
| `Documentation/` | 10-slide case study as PDF and PowerPoint |
| `Case Study.docx` | Written case study: problem, approach, findings, recommendations |

## What each part shows

- **SQL:** joins, CTEs, `LAG` for month-over-month growth, `RANK() OVER (PARTITION BY ...)`, running totals, conditional aggregation, `HAVING` with a subquery, `NOT EXISTS`.
- **Excel:** `SUMIFS` and `COUNTIFS` summaries, calculated columns, KPI block and charts; totals reconcile with SQL.
- **Python:** data validation, linear trend and seasonality index, naive Q1-2026 forecast, RFM customer segmentation, 7 charts.
- **Power BI:** star schema, Power Query cleaning, DAX (margin, YoY, MoM, rolling average, ranking), three-page layout. The `.pbix` file is not included because it can only be created in Power BI Desktop.

## Run it

```bash
git clone https://github.com/<your-username>/retail-sales-analytics.git
cd retail-sales-analytics
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python Dataset/generate_data.py        # regenerate the dataset (files are already included)
python SQL/build_db.py                 # build SQLite DB and run all queries
python Excel/build_excel.py            # build the Excel workbook (formulas calculate when opened)
python Python/sales_analysis.py        # run the analysis and save charts to Screenshots/
```

For the dashboard, follow [`Power BI/README.md`](Power%20BI/README.md).

## Author

**Karthikeyan P**, Data Analyst | [LinkedIn](https://www.linkedin.com/in/karthikeyan-palanisamy-052a4314b)

Licensed under the [MIT License](LICENSE).
