import pandas as pd
import json
import os

print("ZIPPTO - UNIT ECONOMICS ANALYSIS")

orders = pd.read_csv("output/cleaned_delivered_orders.csv")
stores = pd.read_csv("data/stores.csv")
rider_cost = pd.read_csv("data/cost_rider_by_hour.csv")

with open("data/cost_sheet.json", "r") as f:
    costs = json.load(f)

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])

launch_date = pd.Timestamp("2026-09-28 00:00:00")
orders = orders[orders["created_at_ist"] >= launch_date].copy()

orders["date"] = orders["created_at_ist"].dt.date
orders["hour"] = orders["created_at_ist"].dt.hour

orders["hour_band"] = orders["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

orders["net_revenue"] = (
    costs["gross_margin_on_goods"] *
    (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders = orders.merge(rider_cost, on="hour", how="left")

orders["packaging_cost"] = costs["packaging_cost_per_order"]

orders["variable_cost"] = (
    orders["rider_cost_per_order"] +
    orders["packaging_cost"]
)

night_stores = stores[stores["night_enabled"] == True].copy()

last_date = orders["created_at_ist"].max().normalize()
number_of_nights = len(pd.date_range(
    start=launch_date.normalize(),
    end=last_date,
    freq="D"
))

night_store_cost_per_night = (
    costs["night_store_cost_per_store_per_night_inr"]
)

total_night_store_cost = (
    len(night_stores) *
    number_of_nights *
    night_store_cost_per_night
)

print("\n1. NIGHT VS DAY UNIT ECONOMICS")

for band in ["Night", "Day"]:
    group = orders[orders["hour_band"] == band]

    revenue = group["net_revenue"].sum()
    variable_cost = group["variable_cost"].sum()

    fixed_cost = total_night_store_cost if band == "Night" else 0

    contribution = revenue - variable_cost - fixed_cost
    cm_per_order = contribution / len(group) if len(group) else 0

    print(f"\n{band}:")
    print("Orders:", len(group))
    print("Net revenue: Rs.", round(revenue, 2))
    print("Rider + packaging cost: Rs.", round(variable_cost, 2))
    print("Night store cost: Rs.", round(fixed_cost, 2))
    print("Total contribution: Rs.", round(contribution, 2))
    print("Contribution margin per order: Rs.", round(cm_per_order, 2))

print("\n2. CITY-WISE NIGHT CONTRIBUTION MARGIN")

night_orders = orders[orders["hour_band"] == "Night"].copy()

city_store_cost = (
    night_stores.groupby("city")
    .size()
    .mul(number_of_nights * night_store_cost_per_night)
)

city_results = (
    night_orders.groupby("city")
    .agg(
        orders=("order_id", "count"),
        revenue=("net_revenue", "sum"),
        variable_cost=("variable_cost", "sum")
    )
)

city_results["night_store_cost"] = (
    city_store_cost.reindex(city_results.index).fillna(0)
)

city_results["contribution"] = (
    city_results["revenue"]
    - city_results["variable_cost"]
    - city_results["night_store_cost"]
)

city_results["cm_per_order"] = (
    city_results["contribution"] / city_results["orders"]
)

city_results = city_results.sort_values("cm_per_order")

print(city_results.round(2))

# Save outputs
os.makedirs("output", exist_ok=True)

city_results.to_csv("output/city_night_margin.csv")
orders.to_csv("output/orders_with_economics.csv", index=False)

print("\nFiles saved:")
print("output/city_night_margin.csv")
print("output/orders_with_economics.csv")

print("\nUNIT ECONOMICS ANALYSIS COMPLETED!")
