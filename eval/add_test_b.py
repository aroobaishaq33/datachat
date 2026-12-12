"""Add test-B: a harder batch (split name: test_b), written before any run.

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
cust = r.dropna(subset=["CustomerID"])
st = load_csv("data/student_performance.csv")
ol = load_csv("data/olist_sales_sample.csv")
ol["Month"] = ol["order_purchase_timestamp"].dt.to_period("M").astype(str)

RULE = " (ignore returns and rows with zero price)"
all_month = r.groupby("Month")["Revenue"].sum()
first_month = cust.groupby("CustomerID")["Month"].min()
dec_cohort = first_month[first_month == "2010-12"].index
cust_rev = cust.groupby("CustomerID")["Revenue"].sum().sort_values(ascending=False)
orders_by_month = ol.groupby("Month")["order_id"].nunique()
canc_by_month = ol[ol["order_status"] == "canceled"].groupby("Month")["order_id"].nunique()
canc_by_month = canc_by_month.reindex(orders_by_month.index, fill_value=0)
cancel_rate = (canc_by_month / orders_by_month)[orders_by_month >= 500]
sellers = ol.groupby("seller_id")["price"].agg(["count", "mean"])
nonzero = st[st["G3"] > 0]
no_fail = st[st["failures"] == 0]

TEST_B = [
    ("OR-19", "online_retail",
     "Add up quantity times unit price for each invoice first. What is the median of those invoice totals" + RULE + "?",
     lambda: r.groupby("InvoiceNo")["Revenue"].sum().median()),
    ("OR-20", "online_retail",
     "Sort months in date order and add up monthly revenue as you go. In which month (YYYY-MM) does the running total first reach 50% of the overall total revenue" + RULE + "?",
     lambda: (all_month.cumsum() >= 0.5 * all_month.sum()).idxmax()),
    ("OR-21", "online_retail",
     "For each month, average the revenue of that month and the two months before it. The window ending in which month (YYYY-MM) has the highest average" + RULE + "?",
     lambda: all_month.rolling(3).mean().idxmax()),
    ("OR-22", "online_retail",
     "Among customers with a CustomerID whose first purchase was in 2010-12, how many also bought in at least one month from 2011-06 onward" + RULE + "?",
     lambda: cust[cust["CustomerID"].isin(dec_cohort) & (cust["Month"] >= "2011-06")]["CustomerID"].nunique()),
    ("OR-23", "online_retail",
     "What percentage of the total revenue from customers with a CustomerID comes from the 10 highest-spending customers" + RULE + "?",
     lambda: 100 * cust_rev.head(10).sum() / cust_rev.sum()),
    ("ST-16", "student",
     "Ignoring students whose G3 is 0, what is the average G3 of female students minus the average G3 of male students?",
     lambda: nonzero[nonzero["sex"] == "F"]["G3"].mean() - nonzero[nonzero["sex"] == "M"]["G3"].mean()),
    ("ST-17", "student",
     "For which studytime value is the average improvement from G1 to G3 (G3 minus G1) the largest?",
     lambda: (st["G3"] - st["G1"]).groupby(st["studytime"]).mean().idxmax()),
    ("ST-18", "student",
     "Among students with zero past failures, what is the correlation between absences and G3?",
     lambda: no_fail["absences"].corr(no_fail["G3"])),
    ("OL-18", "olist",
     "What percentage of orders (count each order_id once) contain more than one item?",
     lambda: 100 * (ol.groupby("order_id").size() > 1).mean()),
    ("OL-19", "olist",
     "Looking only at months with at least 500 unique orders, which month (YYYY-MM) has the highest share of unique orders with status canceled?",
     lambda: cancel_rate.idxmax()),
    ("OL-20", "olist",
     "Among sellers with at least 20 items sold, which seller_id has the highest average item price?",
     lambda: sellers[sellers["count"] >= 20]["mean"].idxmax()),
]

with open("eval/questions.json", encoding="utf-8") as f:
    rows = json.load(f)
have = {q["id"] for q in rows}

for qid, dataset, text, fn in TEST_B:
    if qid in have:
        continue
    value = fn()
    answer = value if isinstance(value, str) else round(float(value), 2)
    rows.append({"id": qid, "split": "test_b", "dataset": dataset,
                 "question": text, "answer": answer})
    print(qid, "->", answer)

with open("eval/questions.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, indent=2)
print("test_b questions:", sum(q["split"] == "test_b" for q in rows))