"""Generate a synthetic retail sales dataset (India, 2024-2025) as a star schema.
All data is fictional and generated with a fixed seed for reproducibility."""
import os
import numpy as np, pandas as pd
rng = np.random.default_rng(42)

stores = pd.DataFrame({
    "StoreID": range(1, 11),
    "City": ["Mumbai","Pune","Delhi","Bengaluru","Hyderabad","Chennai","Kolkata","Ahmedabad","Jaipur","Indore"],
    "Region": ["West","West","North","South","South","South","East","West","North","Central"],
    "StoreType": ["Flagship","Standard","Flagship","Flagship","Standard","Standard","Standard","Standard","Outlet","Outlet"],
})
cats = {
    "Electronics": [("Wireless Earbuds",2499),("Smartwatch",4999),("Power Bank",1299),("Bluetooth Speaker",3499),("Keyboard",1799)],
    "Home & Kitchen": [("Air Fryer",5999),("Mixer Grinder",3299),("Water Bottle",499),("Cookware Set",2799),("Table Lamp",1199)],
    "Fashion": [("Running Shoes",2999),("Denim Jacket",2199),("Cotton Kurta",899),("Backpack",1499),("Sunglasses",999)],
    "Grocery": [("Basmati Rice 5kg",649),("Green Tea Pack",349),("Dry Fruits Box",999),("Olive Oil 1L",799),("Masala Combo",399)],
    "Sports": [("Yoga Mat",799),("Dumbbell Set",2499),("Cricket Bat",1899),("Badminton Racket",1299),("Cycling Helmet",1599)],
}
rows=[]; pid=1
for c,items in cats.items():
    for n,p in items:
        rows.append({"ProductID":pid,"ProductName":n,"Category":c,"UnitPrice":p,
                     "UnitCost":round(p*rng.uniform(0.55,0.75))}); pid+=1
products = pd.DataFrame(rows)

dates = pd.date_range("2024-01-01","2025-12-31",freq="D")
season = {1:0.9,2:0.85,3:0.95,4:0.9,5:0.95,6:0.9,7:0.95,8:1.0,9:1.05,10:1.35,11:1.3,12:1.15}
store_w = np.array([1.5,1.1,1.4,1.45,1.0,1.0,0.9,0.95,0.7,0.65])
cat_w = {"Electronics":1.0,"Home & Kitchen":1.0,"Fashion":1.1,"Grocery":1.4,"Sports":0.7}
sales=[]; oid=100000
for d in dates:
    growth = 1.0 + (0.12 if d.year==2025 else 0)
    n = rng.poisson(5*season[d.month]*growth*(1.2 if d.dayofweek>=5 else 1))
    for _ in range(n):
        s = rng.choice(stores.StoreID, p=store_w/store_w.sum())
        pw = products.Category.map(cat_w).values; p = products.sample(1, weights=pw, random_state=int(rng.integers(1e9))).iloc[0]
        q = int(rng.choice([1,1,1,2,2,3]))
        disc = float(rng.choice([0,0,0,0.05,0.1,0.15,0.2], p=[.45,.1,.1,.12,.1,.08,.05]))
        if d.month in (10,11): disc = max(disc, float(rng.choice([0.1,0.15,0.2])))
        oid+=1
        sales.append({"OrderID":oid,"OrderDate":d.date(),"StoreID":int(s),"ProductID":int(p.ProductID),
            "Channel":rng.choice(["In-Store","Online"],p=[.62,.38]),"Quantity":q,"DiscountPct":disc,
            "SalesAmount":round(q*p.UnitPrice*(1-disc),2),"CostAmount":round(q*p.UnitCost,2)})
fact = pd.DataFrame(sales)
os.makedirs("data", exist_ok=True)
stores.to_csv("data/dim_store.csv",index=False); products.to_csv("data/dim_product.csv",index=False)
fact.to_csv("data/fact_sales.csv",index=False)
print(len(fact), fact.SalesAmount.sum())
