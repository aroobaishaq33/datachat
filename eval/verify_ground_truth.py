import json
import pandas as pd

with open("eval/questions.json", encoding="utf-8") as f:
    truth = {q["id"]: q["answer"] for q in json.load(f)}

mine = {}

# ---------- Student ----------
s = pd.read_csv("data/student_performance.csv")
mine["ST-01"] = len(s)
mine["ST-02"] = round(s["G3"].mean(), 2)
mine["ST-03"] = s.groupby("sex")["G3"].mean().idxmax()
mine["ST-04"] = (s["failures"] >= 1).sum()
mine["ST-05"] = round(s[s["internet"] == "yes"]["G3"].mean(), 2)
mine["ST-06"] = s["absences"].max()
mine["ST-07"] = round(s["G1"].corr(s["G3"]), 2)
mine["ST-08"] = (s["school"] == "MS").sum()
mine["ST-09"] = s.groupby("Mjob")["G3"].mean().idxmax()
mine["ST-10"] = round((s["paid"] == "yes").mean() * 100, 2)
med = s["absences"].median()
mine["ST-11"] = round(s[s["absences"] > med]["G3"].mean() - s[s["absences"] <= med]["G3"].mean(), 2)
mine["ST-12"] = (s["G3"] > s["G1"]).sum()
nz = s[s["G3"] != 0].groupby("sex")["G3"].mean()
mine["ST-16"] = round(nz["F"] - nz["M"], 2)
mine["ST-17"] = (s["G3"] - s["G1"]).groupby(s["studytime"]).mean().idxmax()
zero = s[s["failures"] == 0]
mine["ST-18"] = round(zero["absences"].corr(zero["G3"]), 2)

# ---------- Online Retail ----------
r = pd.read_csv("data/online_retail_sample.csv")
r = r[(r["Quantity"] > 0) & (r["UnitPrice"] > 0)].copy()
r["revenue"] = r["Quantity"] * r["UnitPrice"]
r["InvoiceDate"] = pd.to_datetime(r["InvoiceDate"])
r["month"] = r["InvoiceDate"].dt.strftime("%Y-%m")
monthly = r.groupby("month")["revenue"].sum().sort_index()
has_id = r.dropna(subset=["CustomerID"])
inv = r.groupby("InvoiceNo")["revenue"].sum()
mine["OR-01"] = r["CustomerID"].nunique()
mine["OR-02"] = round(r["revenue"].sum(), 2)
mine["OR-03"] = r.groupby("Country")["revenue"].sum().idxmax()
mine["OR-04"] = r.groupby("Description")["Quantity"].sum().idxmax()
mine["OR-05"] = monthly.idxmax()
mine["OR-06"] = round(inv.mean(), 2)
mine["OR-07"] = r[r["Country"] == "Germany"]["InvoiceNo"].nunique()
mine["OR-08"] = round(r["UnitPrice"].mean(), 2)
uk = r[r["Country"] == "United Kingdom"]["revenue"].sum()
mine["OR-09"] = round(uk / r["revenue"].sum() * 100, 2)
mine["OR-10"] = r[r["month"] == "2010-12"]["Quantity"].sum()
mine["OR-11"] = monthly.diff().idxmin()
mine["OR-12"] = int(r.groupby("CustomerID")["revenue"].sum().idxmax())
mine["OR-13"] = (r.groupby("Country")["revenue"].sum() > 10000).sum()
cust = has_id.groupby("CustomerID")["revenue"].sum()
mine["OR-14"] = round(cust.mean(), 2)
mine["OR-19"] = round(inv.median(), 2)
running = monthly.cumsum()
mine["OR-20"] = running[running >= monthly.sum() * 0.5].index[0]
mine["OR-21"] = monthly.rolling(3).mean().idxmax()
first = has_id.groupby("CustomerID")["month"].min()
dec_cust = first[first == "2010-12"].index
late = has_id[(has_id["month"] >= "2011-06") & (has_id["CustomerID"].isin(dec_cust))]
mine["OR-22"] = late["CustomerID"].nunique()
top = cust.sort_values(ascending=False)
mine["OR-23"] = round(top.head(10).sum() / top.sum() * 100, 2)

# ---------- Olist (needs data/olist_sales_sample.csv, built from raw Kaggle files) ----------
try:
    o = pd.read_csv("data/olist_sales_sample.csv")
    o["order_purchase_timestamp"] = pd.to_datetime(o["order_purchase_timestamp"])
    o["month"] = o["order_purchase_timestamp"].dt.strftime("%Y-%m")
    o["year"] = o["order_purchase_timestamp"].dt.year
    cat = "product_category_name_english"
    mine["OL-01"] = o["order_id"].nunique()
    mine["OL-02"] = round(o["price"].sum(), 2)
    mine["OL-03"] = o.groupby(cat)["price"].sum().idxmax()
    mine["OL-04"] = round(o["freight_value"].mean(), 2)
    mine["OL-05"] = (o["order_status"] == "canceled").sum()
    mine["OL-06"] = o.groupby("year")["price"].sum().idxmax()
    mine["OL-07"] = o["seller_id"].nunique()
    hb = o[o[cat] == "health_beauty"]
    mine["OL-08"] = round(hb["price"].mean(), 2)
    y17 = o[o["year"] == 2017]
    mine["OL-09"] = y17.groupby(y17["order_purchase_timestamp"].dt.month)["price"].sum().idxmax()
    mine["OL-10"] = round((o["order_status"] == "delivered").mean() * 100, 2)
    g = o.groupby(cat)["price"].agg(["mean", "count"])
    mine["OL-11"] = g[g["count"] >= 100]["mean"].idxmax()
    mine["OL-12"] = o.groupby("month")["order_id"].nunique().idxmax()
    nd = o[o["order_status"] != "delivered"]
    mine["OL-13"] = nd.groupby("order_status")["price"].sum().idxmax()
    mine["OL-18"] = round((o.groupby("order_id").size() > 1).mean() * 100, 2)
    m = o.groupby("month")["order_id"].nunique()
    ok = m[m >= 500].index
    canc = o[o["order_status"] == "canceled"].groupby("month")["order_id"].nunique()
    mine["OL-19"] = (canc / m).reindex(ok).fillna(0).idxmax()
    sl = o.groupby("seller_id")["price"].agg(["mean", "count"])
    mine["OL-20"] = sl[sl["count"] >= 20]["mean"].idxmax()
except FileNotFoundError:
    print("Olist sample not found, skipping OL questions.")

# ---------- Compare ----------
def same(a, b):
    try:
        return abs(float(a) - float(b)) < 0.005
    except (TypeError, ValueError):
        return str(a) == str(b)

matches = 0
for qid, value in mine.items():
    ok_flag = same(value, truth[qid])
    matches += ok_flag
    print(qid, "MATCH" if ok_flag else "DIFFERENT", "| mine:", value, "| file:", truth[qid])
print(f"\n{matches} of {len(mine)} match")