"""Generates a SYNTHETIC retail dataset (seeded, reproducible). Not real company data."""
import pathlib, numpy as np, pandas as pd
HERE = pathlib.Path(__file__).parent
rng = np.random.default_rng(42)

regions = {"South":["Chennai","Coimbatore","Bengaluru","Hyderabad"],
           "North":["Delhi","Jaipur","Lucknow","Chandigarh"],
           "West":["Mumbai","Pune","Ahmedabad","Surat"],
           "East":["Kolkata","Bhubaneswar","Patna","Guwahati"]}
cust = []
for i in range(1, 501):
    r = rng.choice(list(regions), p=[.35,.2,.3,.15])
    cust.append((f"C{i:04d}", f"Customer {i}", rng.choice(["Consumer","Corporate","Small Business"], p=[.55,.25,.2]),
                 r, rng.choice(regions[r])))
customers = pd.DataFrame(cust, columns=["customer_id","customer_name","segment","region","city"])

prod = [("Electronics","Laptop",52000,.18),("Electronics","Smartphone",24000,.15),("Electronics","Headphones",3500,.35),
        ("Electronics","Smartwatch",9000,.28),("Electronics","Tablet",21000,.2),
        ("Furniture","Office Chair",7500,.3),("Furniture","Desk",12000,.27),("Furniture","Bookshelf",6500,.33),
        ("Furniture","Sofa",32000,.25),("Furniture","Lamp",1800,.4),
        ("Clothing","Jacket",3200,.45),("Clothing","Jeans",2200,.42),("Clothing","T-Shirt",800,.5),
        ("Clothing","Sneakers",3800,.38),("Clothing","Kurta",1500,.46),
        ("Grocery","Rice 25kg",1800,.12),("Grocery","Cooking Oil 5L",900,.1),("Grocery","Tea Pack",350,.2),
        ("Grocery","Snacks Box",600,.25),("Grocery","Coffee 1kg",750,.22),
        ("Sports","Cricket Bat",4200,.32),("Sports","Yoga Mat",1200,.4),("Sports","Dumbbell Set",5500,.3),
        ("Sports","Football",1400,.35),("Sports","Badminton Racket",2600,.33)]
products = pd.DataFrame([(f"P{i+1:03d}",s,c,p,round(p*(1-m),2)) for i,(c,s,p,m) in enumerate(prod)],
                        columns=["product_id","product_name","category","list_price","unit_cost"])

dates = pd.date_range("2024-01-01","2025-12-31")
month_w = np.array([.9,.85,.95,.95,1,.95,.95,1,1.05,1.2,1.35,1.4])
w = np.array([month_w[d.month-1]*(1+0.25*((d.year-2024)*12+d.month-1)/23)*(1.15 if d.weekday()>=5 else 1) for d in dates])
n = 6000
od = rng.choice(dates, size=n, p=w/w.sum())
cw = rng.pareto(2.2, 500)+1; cw/=cw.sum()
cids = rng.choice(customers.customer_id, size=n, p=cw)
pidx = rng.integers(0, len(products), size=n)
rows=[]
for d,c,pi in zip(od,cids,pidx):
    pr = products.iloc[pi]
    q = int(rng.integers(1,3) if pr.list_price>20000 else rng.integers(1,6) if pr.list_price>2000 else rng.integers(1,9))
    disc = float(rng.choice([0,.05,.1,.15,.2,.25],p=[.5,.15,.12,.1,.08,.05]))
    ship = rng.choice(["Standard","Express","Same Day"],p=[.65,.25,.1])
    ret = int(rng.random()<(.09 if pr.category=="Clothing" else .04))
    rows.append((pd.Timestamp(d).date().isoformat(), c, pr.product_id, q, disc, ship, ret))
orders = pd.DataFrame(rows, columns=["order_date","customer_id","product_id","quantity","discount","ship_mode","returned"])
orders = orders.sort_values("order_date").reset_index(drop=True)
orders.insert(0,"order_id",[f"O{i:05d}" for i in range(1,len(orders)+1)])
customers.to_csv(HERE/"customers.csv",index=False); products.to_csv(HERE/"products.csv",index=False); orders.to_csv(HERE/"orders.csv",index=False)
print(len(customers),len(products),len(orders))
