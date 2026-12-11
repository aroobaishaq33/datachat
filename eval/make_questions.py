"""Compute ground-truth answers for the DataChat question set.

Online Retail rule: only rows with Quantity > 0 and UnitPrice > 0 are
counted (returns and zero-price rows are ignored). Revenue = Quantity * UnitPrice.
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
ol["Year"] = ol["order_purchase_timestamp"].dt.year
ol["MonthNum"] = ol["order_purchase_timestamp"].dt.month

RULE = " (ignore returns and rows with zero price)"

QUESTIONS = [
    ("OR-01", "dev", "online_retail", "How many unique customers are there" + RULE + "?",
     lambda: r["CustomerID"].nunique()),
    ("OR-02", "dev", "online_retail", "What is the total revenue (quantity times unit price)" + RULE + "?",
     lambda: r["Revenue"].sum()),
    ("OR-03", "dev", "online_retail", "Which country has the highest total revenue" + RULE + "?",
     lambda: r.groupby("Country")["Revenue"].sum().idxmax()),
    ("OR-04", "test", "online_retail", "Which product description sold the most units" + RULE + "?",
     lambda: r.groupby("Description")["Quantity"].sum().idxmax()),
    ("OR-05", "test", "online_retail", "Which month (as YYYY-MM) had the highest revenue" + RULE + "?",
     lambda: r.groupby("Month")["Revenue"].sum().idxmax()),
    ("OR-06", "test", "online_retail", "What is the average revenue per invoice" + RULE + "?",
     lambda: r["Revenue"].sum() / r["InvoiceNo"].nunique()),
    ("OR-07", "test", "online_retail", "How many distinct invoices are from Germany" + RULE + "?",
     lambda: r[r["Country"] == "Germany"]["InvoiceNo"].nunique()),
    ("OR-08", "test", "online_retail", "What is the average unit price" + RULE + "?",
     lambda: r["UnitPrice"].mean()),
    ("OR-09", "test", "online_retail", "What percentage of total revenue comes from the United Kingdom" + RULE + "?",
     lambda: 100 * r[r["Country"] == "United Kingdom"]["Revenue"].sum() / r["Revenue"].sum()),
    ("OR-10", "test", "online_retail", "How many units were sold in December 2010" + RULE + "?",
     lambda: r[r["Month"] == "2010-12"]["Quantity"].sum()),

    ("ST-01", "dev", "student", "How many students are in the data?",
     lambda: len(st)),
    ("ST-02", "dev", "student", "What is the average final grade (G3)?",
     lambda: st["G3"].mean()),
    ("ST-03", "dev", "student", "Which sex has the higher average G3?",
     lambda: st.groupby("sex")["G3"].mean().idxmax()),
    ("ST-04", "test", "student", "How many students have at least one past class failure?",
     lambda: (st["failures"] > 0).sum()),
    ("ST-05", "test", "student", "What is the average G3 of students who have internet access at home?",
     lambda: st[st["internet"] == "yes"]["G3"].mean()),
    ("ST-06", "test", "student", "What is the largest number of absences?",
     lambda: st["absences"].max()),
    ("ST-07", "test", "student", "What is the correlation between G1 and G3?",
     lambda: st["G1"].corr(st["G3"])),
    ("ST-08", "test", "student", "How many students attend school MS?",
     lambda: (st["school"] == "MS").sum()),
    ("ST-09", "test", "student", "Which mother's job (Mjob) has the highest average G3?",
     lambda: st.groupby("Mjob")["G3"].mean().idxmax()),
    ("ST-10", "test", "student", "What percentage of students had extra paid classes?",
     lambda: 100 * (st["paid"] == "yes").mean()),

    ("OL-01", "dev", "olist", "How many unique orders are there?",
     lambda: ol["order_id"].nunique()),
    ("OL-02", "dev", "olist", "What is the total of all item prices?",
     lambda: ol["price"].sum()),
    ("OL-03", "dev", "olist", "Which product category has the highest total price?",
     lambda: ol.groupby("product_category_name_english")["price"].sum().idxmax()),
    ("OL-04", "dev", "olist", "What is the average freight value?",
     lambda: ol["freight_value"].mean()),
    ("OL-05", "test", "olist", "How many items have order status canceled?",
     lambda: (ol["order_status"] == "canceled").sum()),
    ("OL-06", "test", "olist", "Which year has the highest total price?",
     lambda: ol.groupby("Year")["price"].sum().idxmax()),
    ("OL-07", "test", "olist", "How many unique sellers are there?",
     lambda: ol["seller_id"].nunique()),
    ("OL-08", "test", "olist", "What is the average price of items in the health_beauty category?",
     lambda: ol[ol["product_category_name_english"] == "health_beauty"]["price"].mean()),
    ("OL-09", "test", "olist", "In 2017, which month number (1 to 12) has the highest total price?",
     lambda: ol[ol["Year"] == 2017].groupby("MonthNum")["price"].sum().idxmax()),
    ("OL-10", "test", "olist", "What percentage of items have order status delivered?",
     lambda: 100 * (ol["order_status"] == "delivered").mean()),
]

rows = []
for qid, split, dataset, text, fn in QUESTIONS:
    value = fn()
    if isinstance(value, str):
        answer = value
    else:
        answer = round(float(value), 2)
    rows.append({"id": qid, "split": split, "dataset": dataset,
                 "question": text, "answer": answer})
    print(qid, split, "->", answer)

with open("eval/questions.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, indent=2)
print("Saved", len(rows), "questions to eval/questions.json")