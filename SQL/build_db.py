"""Loads the CSVs into SQLite, creates the v_sales view, runs every query in queries.sql
and writes the results to ../SQL Output (one CSV per query plus query_results.md)."""
import re, sqlite3, pathlib, pandas as pd

here = pathlib.Path(__file__).parent
data = here.parent / "Dataset"
outdir = here.parent / "SQL Output"; outdir.mkdir(exist_ok=True)

db = sqlite3.connect(here / "retail_sales.db")
for t in ["customers", "products", "orders"]:
    pd.read_csv(data / f"{t}.csv").to_sql(t, db, if_exists="replace", index=False)
db.executescript((here / "schema_and_views.sql").read_text())

blocks = [b for b in re.split(r"\n(?=-- Q\d)", (here / "queries.sql").read_text()) if b.strip().startswith("-- Q")]
md = []
for b in blocks:
    title = b.splitlines()[0][3:]                         # e.g. "Q1. Headline KPIs"
    df = pd.read_sql_query(b, db)
    slug = re.sub(r"[^A-Za-z0-9]+", "_", title.split(" (")[0]).strip("_")[:60]
    df.to_csv(outdir / f"{slug}.csv", index=False)
    md.append(f"### {title}\n\n{df.to_markdown(index=False)}\n")
(outdir / "query_results.md").write_text("\n".join(md))
db.commit(); print("ok", len(blocks), "queries")
