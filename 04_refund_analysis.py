import pandas as pd
import os

orders = pd.read_csv("output/cleaned_orders.csv")

print("ZIPPTO - REFUND ANALYSIS")

delivered = orders[orders["status"] == "DELIVERED"].copy()
refunds = orders[orders["status"] == "REFUNDED"].copy()

print("\n1. ORDER COUNTS")
print("Delivered orders:", len(delivered))
print("Refund records:", len(refunds))

refunds["base_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

refund_summary = (
    refunds.groupby("base_order_id")
    .agg(refund_gmv=("gmv", lambda x: -x.sum()))
    .reset_index()
)

delivered = delivered.merge(
    refund_summary,
    left_on="order_id",
    right_on="base_order_id",
    how="left"
)

delivered["refund_gmv"] = delivered["refund_gmv"].fillna(0)

delivered["net_gmv"] = (
    delivered["gmv"] - delivered["refund_gmv"]
)

matched = delivered["refund_gmv"].gt(0).sum()

print("\n2. REFUND MATCHING")
print("Matched refunded orders:", matched)
print("Unmatched refund records:",
      len(refunds) - len(refund_summary))

delivered["created_at_ist"] = pd.to_datetime(
    delivered["created_at_ist"]
)

delivered["hour"] = delivered["created_at_ist"].dt.hour

delivered["hour_band"] = delivered["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

launch_date = pd.Timestamp("2026-09-28 00:00:00")

delivered["since_launch"] = (
    delivered["created_at_ist"] >= launch_date
)

print("\n3. NIGHT VS DAY ORDERS")
print(delivered["hour_band"].value_counts())

print("\n4. SINCE LAUNCH")
print(delivered["since_launch"].value_counts())

os.makedirs("output", exist_ok=True)

delivered.to_csv(
    "output/cleaned_delivered_orders.csv",
    index=False
)

refunds.to_csv(
    "output/cleaned_refunds.csv",
    index=False
)

print("\nFINAL DELIVERED ORDERS:", len(delivered))
print("FILE SAVED: output/cleaned_delivered_orders.csv")
print("REFUNDS SAVED: output/cleaned_refunds.csv")

print("\nREFUND ANALYSIS COMPLETED!")
