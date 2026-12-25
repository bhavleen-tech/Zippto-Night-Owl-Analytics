import pandas as pd
import os

print("=" * 65)
print("ZIPPTO - BUSINESS QUESTIONS ANALYSIS")
print("=" * 65)

orders = pd.read_csv("output/cleaned_delivered_orders.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

launch_date = pd.Timestamp("2026-09-28")

data = orders[
    orders["created_at_ist"] >= launch_date
].copy()

print("\nTotal delivered orders since launch:", len(data))

print("\nQ2. NET GMV BY CITY")

city_gmv = (
    data.groupby("city")
    .agg(
        total_gmv=("gmv", "sum"),
        refunds=("refund_gmv", "sum"),
        net_gmv=("net_gmv", "sum")
    )
    .sort_values("net_gmv", ascending=False)
)

city_gmv["rank"] = range(1, len(city_gmv) + 1)

print(city_gmv.round(2).to_string())

print("\nQ3. NIGHT ORDER SHARE")

data["hour"] = data["created_at_ist"].dt.hour

data["hour_band"] = data["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

night_count = (data["hour_band"] == "Night").sum()
total_count = len(data)

night_share = night_count / total_count * 100

print("Total orders:", total_count)
print("Night orders:", night_count)
print("Night order share:", round(night_share, 2), "%")

print("\nQ4. AOV NIGHT VS DAY")

aov = data.groupby("hour_band").agg(
    orders=("order_id", "count"),
    total_gmv=("gmv", "sum"),
    aov=("gmv", "mean")
)

print(aov.round(2).to_string())

print("\nQ5. ON-TIME DELIVERY %")

data["on_time"] = (
    data["delivered_minutes"] <= data["promised_minutes"]
)

on_time = data.groupby("hour_band").agg(
    total_orders=("order_id", "count"),
    orders_with_delivery_time=("delivered_minutes", "count"),
    on_time_orders=("on_time", "sum")
)

on_time["on_time_percentage"] = (
    on_time["on_time_orders"] /
    on_time["orders_with_delivery_time"] * 100
)

print(on_time.round(2).to_string())

print("\nQ8. NIGHT REPEAT RATE")

night_orders = data[data["hour_band"] == "Night"]

customer_night_orders = (
    night_orders.groupby("customer_id")
    .size()
)

customers_with_night_orders = len(customer_night_orders)

repeat_customers = (
    customer_night_orders >= 2
).sum()

repeat_rate = (
    repeat_customers /
    customers_with_night_orders * 100
)

print("Customers with at least one night order:",
      customers_with_night_orders)

print("Customers with 2 or more night orders:",
      repeat_customers)

print("Night repeat rate:", round(repeat_rate, 2), "%")

print("\nQ9. REFUND RATE NIGHT VS DAY")

refund_rate = data.groupby("hour_band").agg(
    total_gmv=("gmv", "sum"),
    refunded_gmv=("refund_gmv", "sum")
)

refund_rate["refund_rate_percentage"] = (
    refund_rate["refunded_gmv"] /
    refund_rate["total_gmv"] * 100
)

print(refund_rate.round(2).to_string())


os.makedirs("output", exist_ok=True)

city_gmv.to_csv("output/city_net_gmv.csv")
aov.to_csv("output/night_day_aov.csv")
on_time.to_csv("output/on_time_delivery.csv")
refund_rate.to_csv("output/refund_rate.csv")

print("\nRESULT FILES SAVED SUCCESSFULLY!")
print("\nBUSINESS QUESTIONS ANALYSIS COMPLETED!")
