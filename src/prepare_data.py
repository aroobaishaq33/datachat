import pandas as pd

SEED = 42
N = 50000

# --- Online Retail: random sample, sorted by date ---
r = pd.read_csv("data/online_retail.csv")
r["InvoiceDate"] = pd.to_datetime(r["InvoiceDate"])
r = r.sample(n=N, random_state=SEED).sort_values("InvoiceDate")
r.to_csv("data/online_retail_sample.csv", index=False)
print("Online Retail sample:", r.shape)
print("  dates:", r["InvoiceDate"].min(), "to", r["InvoiceDate"].max())

# --- Olist: merge items + orders + product category ---
orders = pd.read_csv(
    "data/olist_orders_dataset.csv",
    usecols=["order_id", "customer_id", "order_status", "order_purchase_timestamp"],
)
items = pd.read_csv(
    "data/olist_order_items_dataset.csv",
    usecols=["order_id", "order_item_id", "product_id", "seller_id", "price", "freight_value"],
)
products = pd.read_csv(
    "data/olist_products_dataset.csv",
    usecols=["product_id", "product_category_name"],
)
trans = pd.read_csv("data/product_category_name_translation.csv")

o = items.merge(orders, on="order_id", how="left")
o = o.merge(products, on="product_id", how="left")
o = o.merge(trans, on="product_category_name", how="left")
o = o.drop(columns=["product_category_name"])
o["order_purchase_timestamp"] = pd.to_datetime(o["order_purchase_timestamp"])
print("Olist merged:", o.shape)

if len(o) > N:
    o = o.sample(n=N, random_state=SEED)
o = o.sort_values("order_purchase_timestamp")
o.to_csv("data/olist_sales_sample.csv", index=False)
print("Olist sample:", o.shape)
print("  dates:", o["order_purchase_timestamp"].min(), "to", o["order_purchase_timestamp"].max())
print("  columns:", list(o.columns))