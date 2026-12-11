"""Add harder multi-step questions to eval/questions.json.

Written from how real users ask about data, not from model failures.
Online Retail rule: only rows with Quantity > 0 and UnitPrice > 0.
Drafted by Arooba, to be verified by Rabia.
"""
import json
import sys

sys.path.insert(0, "src")
from profiler import load_csv

orr = load_csv("data/online_retail_sample.csv")
r = orr[(orr["Quantity"] > 0) & (orr["UnitPrice"] > 0)].copy()
r["Revenue"] = r["Quantity"] * r["UnitPrice"]
r["Month"] = r["InvoiceDate"].dt.to_period("M").astype(str)
st = load_csv("data/student_performance.csv")
ol = load_csv("data/olist_sales_sample.csv")
ol["Month"] = ol["order_purchase_timestamp"].dt.to_period("M").astype(str)

RULE = " (ignore returns and rows with zero price)"
monthly = r.groupby("Month")["Revenue"].sum()
by_cat = ol.groupby("product_category_name_english")["price"].agg(["count", "mean"])
med = st["absences"].median()
by_country = r.groupby("Country")["Revenue"].sum()
by_status = ol.groupby("order_status")["price"].sum()

HARD = [
    ("OR-11", "dev", "online_retail",
     "Which month (as YYYY-MM) had the biggest drop in revenue compared with the month before" + RULE + "?",
     lambda: monthly.diff().idxmin()),
    ("OR-12", "dev", "online_retail",
     "Which customer (CustomerID, as a whole number) has the highest total revenue" + RULE + "?",
     lambda: int(r.dropna(subset=["CustomerID"]).groupby("CustomerID")["Revenue"].sum().idxmax())),
    ("OR-13", "test", "online_retail",
     "How many countries have total revenue above 10000" + RULE + "?",
     lambda: (by_country > 10000).sum()),
    ("OR-14", "test", "online_retail",
     "What is the average revenue per customer, counting only rows with a CustomerID" + RULE + "?",
     lambda: r.dropna(subset=["CustomerID"]).groupby("CustomerID")["Revenue"].sum().mean()),
    ("ST-11", "dev", "student",
     "What is the average G3 of students with absences above the median absences, minus the average G3 of the other students?",
     lambda: st[st["absences"] > med]["G3"].mean() - st[st["absences"] <= med]["G3"].mean()),
    ("ST-12", "test", "student",
     "How many students have a G3 higher than their G1?",
     lambda: (st["G3"] > st["G1"]).sum()),
    ("OL-11", "dev", "olist",
     "Which product category has the highest average price among categories with at least 100 items?",
     lambda: by_cat[by_cat["count"] >= 100]["mean"].idxmax()),
    ("OL-12", "test", "olist",
     "Which month (as YYYY-MM) had the most unique orders?",
     lambda: ol.groupby("Month")["order_id"].nunique().idxmax()),
    ("OL-13", "test", "olist",
     "Which order status other than delivered has the highest total price?",
     lambda: by_status.drop("delivered").idxmax()),
]

with open("eval/questions.json", encoding="utf-8") as f:
    rows = json.load(f)
have = {q["id"] for q in rows}

for qid, split, dataset, text, fn in HARD:
    if qid in have:
        continue
    value = fn()
    answer = value if isinstance(value, str) else round(float(value), 2)
    rows.append({"id": qid, "split": split, "dataset": dataset,
                 "question": text, "answer": answer})
    print(qid, split, "->", answer)

with open("eval/questions.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, indent=2)
print("Total questions:", len(rows),
      "| dev:", sum(q["split"] == "dev" for q in rows),
      "| test:", sum(q["split"] == "test" for q in rows))