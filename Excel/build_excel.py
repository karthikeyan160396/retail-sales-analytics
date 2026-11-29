import sqlite3, pathlib, pandas as pd
HERE = pathlib.Path(__file__).parent
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.utils import get_column_letter as L

db = sqlite3.connect(HERE.parent/"SQL"/"retail_sales.db")
df = pd.read_sql_query("""SELECT order_id, order_date, CAST(year AS INTEGER) y, year_month, segment, region, city,
  category, product_name, quantity, list_price, unit_cost, discount, returned FROM v_sales ORDER BY order_date, order_id""", db)
df["order_date"] = pd.to_datetime(df["order_date"])
n = len(df); last = n + 1
F = "Arial"; hdr_fill = PatternFill("solid", fgColor="1F3864"); inp = Font(name=F, size=10, color="0000FF")
blk = Font(name=F, size=10); bold = Font(name=F, size=10, bold=True)
wb = Workbook()

# ---- Data sheet
ds = wb.active; ds.title = "Data"
cols = ["Order ID","Order Date","Year","Month","Segment","Region","City","Category","Product","Qty","List Price","Unit Cost",
        "Discount","Returned","Net Revenue","COGS","Profit"]
ds.append(cols)
for c in range(1, len(cols)+1):
    x = ds.cell(1, c); x.font = Font(name=F, bold=True, color="FFFFFF", size=10); x.fill = hdr_fill
    x.alignment = Alignment(horizontal="center", wrap_text=True)
for i, r in enumerate(df.itertuples(index=False), start=2):
    vals = [r.order_id, r.order_date.to_pydatetime(), r.y, r.year_month, r.segment, r.region, r.city, r.category,
            r.product_name, r.quantity, r.list_price, r.unit_cost, r.discount, r.returned]
    for c, v in enumerate(vals, 1):
        cell = ds.cell(i, c, v); cell.font = inp
    ds.cell(i, 15, f"=J{i}*K{i}*(1-M{i})*(1-N{i})")
    ds.cell(i, 16, f"=J{i}*L{i}*(1-N{i})")
    ds.cell(i, 17, f"=O{i}-P{i}")
    for c in (15,16,17): ds.cell(i, c).font = blk; ds.cell(i, c).number_format = '#,##0;(#,##0);-'
    ds.cell(i, 2).number_format = "yyyy-mm-dd"; ds.cell(i, 13).number_format = "0%"
    ds.cell(i, 11).number_format = ds.cell(i, 12).number_format = '#,##0'
for c, w in enumerate([10,12,7,9,15,9,13,12,17,6,11,11,9,9,13,13,13], 1): ds.column_dimensions[L(c)].width = w
ds.freeze_panes = "A2"; ds.auto_filter.ref = f"A1:Q{last}"

R = lambda col: f"Data!${col}$2:${col}${last}"
def head(ws, row, labels, col=1):
    for j, t in enumerate(labels):
        x = ws.cell(row, col+j, t); x.font = Font(name=F, bold=True, color="FFFFFF", size=10); x.fill = hdr_fill
        x.alignment = Alignment(horizontal="center", wrap_text=True)

# ---- Summary sheet
s = wb.create_sheet("Summary", 0)
s["A1"] = "Retail Sales Analysis (2024-2025) - Synthetic dataset"; s["A1"].font = Font(name=F, size=14, bold=True)
s["A2"] = "Net revenue and profit exclude returned orders. All figures in INR. Blue = input data (Data sheet), black = formulas."
s["A2"].font = Font(name=F, size=9, italic=True)
head(s, 4, ["KPI", "Value"])
kpis = [("Orders", f"=COUNTA({R('A')})", "#,##0"), ("Net Revenue", f"=SUM({R('O')})", "#,##0"),
        ("Profit", f"=SUM({R('Q')})", "#,##0"), ("Profit Margin", "=B7/B6", "0.0%"),
        ("Return Rate", f"=SUM({R('N')})/B5", "0.0%"), ("Avg Order Value", "=B6/B5", "#,##0")]
for i, (k, f, nf) in enumerate(kpis, 5):
    s.cell(i, 1, k).font = bold; c = s.cell(i, 2, f); c.number_format = nf; c.font = blk

# Category table
head(s, 13, ["Category", "Net Revenue", "Profit", "Margin", "Orders", "Return Rate"])
cats = sorted(df.category.unique())
for i, cat in enumerate(cats, 14):
    s.cell(i, 1, cat).font = blk
    s.cell(i, 2, f"=SUMIFS({R('O')},{R('H')},$A{i})"); s.cell(i, 3, f"=SUMIFS({R('Q')},{R('H')},$A{i})")
    s.cell(i, 4, f"=IF(B{i}=0,0,C{i}/B{i})"); s.cell(i, 5, f"=COUNTIFS({R('H')},$A{i})")
    s.cell(i, 6, f"=SUMIFS({R('N')},{R('H')},$A{i})/E{i}")
    for c, nf in zip(range(2, 7), ['#,##0', '#,##0', '0.0%', '#,##0', '0.0%']): s.cell(i, c).number_format = nf; s.cell(i, c).font = blk
ce = 13 + len(cats)

# Region x Year
head(s, 21, ["Region", "Rev 2024", "Rev 2025", "YoY Growth"])
regs = ["South", "West", "North", "East"]
for i, rg in enumerate(regs, 22):
    s.cell(i, 1, rg).font = blk
    s.cell(i, 2, f"=SUMIFS({R('O')},{R('F')},$A{i},{R('C')},2024)"); s.cell(i, 3, f"=SUMIFS({R('O')},{R('F')},$A{i},{R('C')},2025)")
    s.cell(i, 4, f"=IF(B{i}=0,0,C{i}/B{i}-1)")
    for c, nf in zip(range(2, 5), ['#,##0', '#,##0', '0.0%']): s.cell(i, c).number_format = nf; s.cell(i, c).font = blk

# Discount band
head(s, 28, ["Discount", "Orders", "Net Revenue", "Profit", "Margin"])
for i, d in enumerate([0, .05, .10, .15, .20, .25], 29):
    s.cell(i, 1, d).number_format = "0%"; s.cell(i, 1).font = inp
    s.cell(i, 2, f"=COUNTIFS({R('M')},$A{i},{R('N')},0)")
    s.cell(i, 3, f"=SUMIFS({R('O')},{R('M')},$A{i})"); s.cell(i, 4, f"=SUMIFS({R('Q')},{R('M')},$A{i})")
    s.cell(i, 5, f"=IF(C{i}=0,0,D{i}/C{i})")
    for c, nf in zip(range(2, 6), ['#,##0', '#,##0', '#,##0', '0.0%']): s.cell(i, c).number_format = nf; s.cell(i, c).font = blk

# Monthly
head(s, 37, ["Month", "Net Revenue", "MoM Growth", "Profit"])
months = sorted(df.year_month.unique())
for i, m in enumerate(months, 38):
    s.cell(i, 1, m).font = inp
    s.cell(i, 2, f"=SUMIFS({R('O')},{R('D')},$A{i})"); s.cell(i, 4, f"=SUMIFS({R('Q')},{R('D')},$A{i})")
    s.cell(i, 3, f"=B{i}/B{i-1}-1" if i > 38 else "")
    for c, nf in zip((2, 3, 4), ['#,##0', '0.0%;-0.0%', '#,##0']): s.cell(i, c).number_format = nf; s.cell(i, c).font = blk
me = 37 + len(months)
for c, w in enumerate([22, 16, 14, 14, 12, 12], 1): s.column_dimensions[L(c)].width = w

# Charts
lc = LineChart(); lc.title = "Monthly Net Revenue"; lc.height = 7.5; lc.width = 17
lc.add_data(Reference(s, min_col=2, min_row=37, max_row=me), titles_from_data=True)
lc.set_categories(Reference(s, min_col=1, min_row=38, max_row=me))
lc.legend = None; lc.roundedCorners = False; lc.x_axis.delete = False; lc.y_axis.delete = False
lc.y_axis.numFmt = '#,##0'; lc.title.overlay = False
s.add_chart(lc, "H4")
bc = BarChart(); bc.type = "col"; bc.title = "Profit by Category"; bc.height = 7.5; bc.width = 17
bc.add_data(Reference(s, min_col=3, min_row=13, max_row=ce), titles_from_data=True)
bc.set_categories(Reference(s, min_col=1, min_row=14, max_row=ce))
bc.legend = None; bc.roundedCorners = False; bc.x_axis.delete = False; bc.y_axis.delete = False; bc.title.overlay = False
s.add_chart(bc, "H20")
bc2 = BarChart(); bc2.type = "col"; bc2.title = "Profit Margin by Discount Level"; bc2.height = 7.5; bc2.width = 17
bc2.add_data(Reference(s, min_col=5, min_row=28, max_row=34), titles_from_data=True)
bc2.set_categories(Reference(s, min_col=1, min_row=29, max_row=34))
bc2.legend = None; bc2.roundedCorners = False; bc2.x_axis.delete = False; bc2.y_axis.delete = False; bc2.title.overlay = False
bc2.y_axis.numFmt = '0%'; bc2.x_axis.number_format = '0%'
s.add_chart(bc2, "H36")

# Insights
ins = wb.create_sheet("Insights")
ins["A1"] = "Key insights and recommendations"; ins["A1"].font = Font(name=F, size=14, bold=True)
lines = [
 "1. Discounts above 15% wipe out margin: orders at 25% off earn ~1% margin vs ~26% at no discount. Cap discounts at 15% unless volume justifies it.",
 "2. Q4 (Oct-Dec) is the peak season in both years; plan inventory and campaigns from September.",
 "3. East is the fastest-growing region (about +20% YoY) while North declined (about -6%). Investigate North pricing/stock; scale East marketing.",
 "4. Clothing has the highest return rate (about 9% vs 3-5% elsewhere). Review sizing info and quality checks.",
 "5. Furniture and Electronics drive revenue, but Clothing and Sports earn the best margins.",
 "Assumptions: dataset is synthetic (seeded random generator, see ../data/generate_data.py); returned orders are excluded from revenue and profit.",
]
for i, t in enumerate(lines, 3): ins.cell(i, 1, t).font = blk; ins.cell(i, 1).alignment = Alignment(wrap_text=True, vertical="top")
ins.column_dimensions["A"].width = 120
wb.save(HERE/"Sales_Analysis.xlsx"); print("saved", n)
