"""Retail sales analysis with Pandas, NumPy and Matplotlib (synthetic dataset)."""
import pathlib, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt

here = pathlib.Path(__file__).parent; data = here.parent / "Dataset"; out = here.parent / "Screenshots"; out.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 130})
C1, C2, C3 = "#1F3864", "#2E75B6", "#C0504D"
inr = mt.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M")

# 1. Load + validate ------------------------------------------------------------------------------
orders = pd.read_csv(data/"orders.csv", parse_dates=["order_date"])
cust = pd.read_csv(data/"customers.csv"); prod = pd.read_csv(data/"products.csv")
assert orders.order_id.is_unique and orders.isna().sum().sum() == 0, "data quality check failed"
assert orders.customer_id.isin(cust.customer_id).all() and orders.product_id.isin(prod.product_id).all()

# 2. Feature engineering -------------------------------------------------------------------------
df = orders.merge(cust, on="customer_id").merge(prod, on="product_id")
kept = 1 - df.returned
df["net_revenue"] = df.quantity * df.list_price * (1 - df.discount) * kept
df["profit"] = df.net_revenue - df.quantity * df.unit_cost * kept
df["month"] = df.order_date.dt.to_period("M").dt.to_timestamp()
df["year"] = df.order_date.dt.year; df["weekday"] = df.order_date.dt.day_name()
kpi = dict(orders=len(df), revenue=df.net_revenue.sum(), profit=df.profit.sum(),
           margin=df.profit.sum()/df.net_revenue.sum(), return_rate=df.returned.mean())

# 3. Analysis ------------------------------------------------------------------------------------
monthly = df.groupby("month").net_revenue.sum()
x = np.arange(len(monthly)); slope, intercept = np.polyfit(x, monthly.values, 1)          # linear trend (NumPy)
trend = slope*x + intercept
seasonal_idx = (monthly / trend).groupby(monthly.index.month).mean()                      # seasonality index
fc_x = np.arange(len(monthly), len(monthly)+3)
fc = (slope*fc_x + intercept) * seasonal_idx.reindex([1, 2, 3]).values                    # naive Q1-2026 forecast
by_cat = df.groupby("category").agg(revenue=("net_revenue", "sum"), profit=("profit", "sum"))
by_cat["margin"] = by_cat.profit / by_cat.revenue; by_cat = by_cat.sort_values("revenue", ascending=False)
yoy = df.pivot_table(index="region", columns="year", values="net_revenue", aggfunc="sum")
yoy["yoy_pct"] = (yoy[2025]/yoy[2024]-1)*100
bands = pd.cut(df.discount, [-.01, 0, .10, .20, .30], labels=["0%", "5-10%", "15-20%", "25%"])
disc = df[df.returned == 0].groupby(bands[df.returned == 0], observed=True).agg(rev=("net_revenue", "sum"), pr=("profit", "sum"))
disc["margin"] = disc.pr / disc.rev
ret = df.groupby("category").returned.mean().sort_values(ascending=False)*100

# RFM segmentation (NumPy quantile scoring)
snap = df.order_date.max() + pd.Timedelta(days=1)
k = df[df.returned == 0]
rfm = k.groupby("customer_id").agg(recency=("order_date", lambda s: (snap - s.max()).days), frequency=("order_id", "count"), monetary=("net_revenue", "sum"))
for col, asc in [("recency", False), ("frequency", True), ("monetary", True)]:
    rfm[col[0].upper()] = pd.qcut(rfm[col].rank(method="first", ascending=asc), 4, labels=[1, 2, 3, 4]).astype(int)
rfm["score"] = rfm.R + rfm.F + rfm.M
rfm["segment"] = np.select([rfm.score >= 10, rfm.score >= 7, rfm.score >= 5], ["Champions", "Loyal", "Needs attention"], "At risk")
seg = rfm.groupby("segment").agg(customers=("score", "size"), revenue=("monetary", "sum")).sort_values("revenue", ascending=False)
seg["revenue_share_pct"] = 100*seg.revenue/seg.revenue.sum()

# 4. Charts --------------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.plot(monthly.index, monthly.values, color=C1, marker="o", lw=2, label="Net revenue")
ax.plot(monthly.index, trend, color=C3, ls="--", label="Linear trend")
ax.plot(pd.date_range(monthly.index[-1] + pd.offsets.MonthBegin(), periods=3, freq="MS"), fc, color=C2, marker="s", ls=":", label="Q1-2026 forecast (naive)")
ax.yaxis.set_major_formatter(inr); ax.set_title("Monthly net revenue: Q4 peaks, steady upward trend", loc="left", fontweight="bold")
ax.legend(frameon=False); fig.tight_layout(); fig.savefig(out/"01_monthly_trend.png"); plt.close()

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].barh(by_cat.index[::-1], by_cat.revenue[::-1], color=C1); ax[0].xaxis.set_major_formatter(inr); ax[0].set_title("Net revenue by category", loc="left", fontweight="bold")
ax[1].barh(by_cat.index[::-1], by_cat.margin[::-1]*100, color=C2); ax[1].set_title("Profit margin % by category", loc="left", fontweight="bold")
for i, v in enumerate(by_cat.margin[::-1]*100): ax[1].text(v+.5, i, f"{v:.0f}%", va="center", fontsize=9)
fig.tight_layout(); fig.savefig(out/"02_category_revenue_margin.png"); plt.close()

fig, ax = plt.subplots(figsize=(6.5, 4))
b = ax.bar(disc.index.astype(str), disc.margin*100, color=[C1, C1, C2, C3])
for r in b: ax.text(r.get_x()+r.get_width()/2, r.get_height()+.5, f"{r.get_height():.1f}%", ha="center", fontsize=9)
ax.set_title("Deeper discounts erase margin", loc="left", fontweight="bold"); ax.set_ylabel("Profit margin %"); ax.set_xlabel("Discount band")
fig.tight_layout(); fig.savefig(out/"03_discount_vs_margin.png"); plt.close()

fig, ax = plt.subplots(figsize=(6.5, 4))
yy = yoy.yoy_pct.sort_values(); ax.barh(yy.index, yy.values, color=[C3 if v < 0 else C1 for v in yy.values])
for i, v in enumerate(yy.values): ax.text(v + (.4 if v >= 0 else -.4), i, f"{v:+.1f}%", va="center", ha="left" if v >= 0 else "right", fontsize=9)
ax.axvline(0, color="grey", lw=.8); ax.set_title("YoY revenue growth by region (2025 vs 2024)", loc="left", fontweight="bold")
ax.set_xlim(yy.min()-4, yy.max()+4); fig.tight_layout(); fig.savefig(out/"04_region_yoy.png"); plt.close()

fig, ax = plt.subplots(figsize=(6.5, 4))
ax.bar(ret.index, ret.values, color=[C3 if i == 0 else C1 for i in range(len(ret))])
for i, v in enumerate(ret.values): ax.text(i, v+.15, f"{v:.1f}%", ha="center", fontsize=9)
ax.set_title("Return rate by category", loc="left", fontweight="bold"); ax.set_ylabel("% of orders")
fig.tight_layout(); fig.savefig(out/"05_return_rate.png"); plt.close()

fig, ax = plt.subplots(figsize=(6.5, 4))
ax.bar(seg.index, seg.revenue_share_pct, color=C2)
for i, (v, n) in enumerate(zip(seg.revenue_share_pct, seg.customers)): ax.text(i, v+.8, f"{v:.0f}%\n({n} cust.)", ha="center", fontsize=9)
ax.set_ylim(0, seg.revenue_share_pct.max()*1.25); ax.set_title("Revenue share by RFM segment", loc="left", fontweight="bold")
fig.tight_layout(); fig.savefig(out/"06_rfm_segments.png"); plt.close()

pivot = df.pivot_table(index="weekday", columns="category", values="net_revenue", aggfunc="sum").reindex(["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"])
fig, ax = plt.subplots(figsize=(7, 4)); im = ax.imshow(pivot.values/1e6, cmap="Blues", aspect="auto")
ax.set_xticks(range(len(pivot.columns)), pivot.columns); ax.set_yticks(range(len(pivot.index)), pivot.index)
for i in range(pivot.shape[0]):
    for j in range(pivot.shape[1]): ax.text(j, i, f"{pivot.values[i,j]/1e6:.1f}", ha="center", va="center", fontsize=8)
ax.set_title("Net revenue (M INR) by weekday and category", loc="left", fontweight="bold"); fig.colorbar(im, shrink=.8)
fig.tight_layout(); fig.savefig(out/"07_weekday_heatmap.png"); plt.close()

# 5. Findings ------------------------------------------------------------------------------------
q4 = monthly[monthly.index.month >= 10].sum()/monthly.sum()*100
report = f"""# Python project - findings (auto-generated)

**KPIs:** {kpi['orders']:,} orders | net revenue INR {kpi['revenue']/1e6:.1f}M | profit INR {kpi['profit']/1e6:.1f}M | margin {kpi['margin']*100:.1f}% | return rate {kpi['return_rate']*100:.1f}%

- Revenue trend grows about INR {slope/1e3:,.0f}K per month; Oct-Dec contribute {q4:.0f}% of all revenue (seasonality index peaks at {seasonal_idx.max():.2f} in month {int(seasonal_idx.idxmax())}).
- Naive Q1-2026 forecast (trend x seasonality): {', '.join(f'INR {v/1e6:.2f}M' for v in fc)} for Jan-Mar.
- Margin by category: {', '.join(f'{c} {m*100:.0f}%' for c, m in by_cat.margin.sort_values(ascending=False).items())}.
- Discounts: margin falls from {disc.margin.iloc[0]*100:.1f}% (no discount) to {disc.margin.iloc[-1]*100:.1f}% (25% discount).
- Regions YoY: {', '.join(f'{r} {v:+.1f}%' for r, v in yoy.yoy_pct.sort_values(ascending=False).items())}.
- Highest return rate: {ret.index[0]} at {ret.iloc[0]:.1f}%.
- RFM: {seg.index[0]} customers ({seg.customers.iloc[0]}) generate {seg.revenue_share_pct.iloc[0]:.0f}% of revenue.

## RFM segments
{seg.round(1).to_markdown()}
"""
(here/"findings.md").write_text(report); rfm.to_csv(here/"rfm_segments.csv"); print(report)
