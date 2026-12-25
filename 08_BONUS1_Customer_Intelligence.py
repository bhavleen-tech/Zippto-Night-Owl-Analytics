
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

os.makedirs("output/bonus1", exist_ok=True)

orders = pd.read_csv("output/cleaned_delivered_orders.csv")
economics = pd.read_csv("output/orders_with_economics.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)
economics["created_at_ist"] = pd.to_datetime(
    economics["created_at_ist"], errors="coerce"
)

orders = orders.dropna(
    subset=["customer_id", "created_at_ist"]
).copy()

orders["hour"] = orders["created_at_ist"].dt.hour
orders["period"] = np.where(
    orders["hour"].between(0, 3), "Night", "Day"
)

print("=" * 65)
print("BONUS 01: CUSTOMER INTELLIGENCE")
print("=" * 65)

print("\nTotal delivered orders:", len(orders))
print("Unique customers:", orders["customer_id"].nunique())

customer_periods = orders.pivot_table(
    index="customer_id",
    columns="period",
    values="order_id",
    aggfunc="count",
    fill_value=0
).reset_index()

if "Night" not in customer_periods.columns:
    customer_periods["Night"] = 0

if "Day" not in customer_periods.columns:
    customer_periods["Day"] = 0

customer_periods["customer_segment"] = np.select(
    [
        (customer_periods["Night"] > 0) &
        (customer_periods["Day"] == 0),
        (customer_periods["Day"] > 0) &
        (customer_periods["Night"] == 0),
        (customer_periods["Day"] > 0) &
        (customer_periods["Night"] > 0)
    ],
    ["Night-only", "Day-only", "Day + Night"],
    default="Other"
)

customer_summary = orders.groupby("customer_id").agg(
    total_orders=("order_id", "nunique"),
    total_gmv=("gmv", "sum"),
    total_net_gmv=("net_gmv", "sum"),
    first_order=("created_at_ist", "min"),
    last_order=("created_at_ist", "max"),
    active_cities=("city", "nunique")
).reset_index()

customer_summary = customer_summary.merge(
    customer_periods[
        ["customer_id", "Day", "Night", "customer_segment"]
    ],
    on="customer_id",
    how="left"
)

customer_summary["repeat_customer"] = (
    customer_summary["total_orders"] >= 2
)

customer_summary["repeat_night_customer"] = (
    customer_summary["Night"] >= 2
)

econ_customer = economics.groupby("customer_id").agg(
    launch_orders=("order_id", "nunique"),
    net_revenue=("net_revenue", "sum"),
    variable_cost=("variable_cost", "sum")
).reset_index()

econ_customer["contribution_before_fixed_cost"] = (
    econ_customer["net_revenue"] -
    econ_customer["variable_cost"]
)

customer_summary = customer_summary.merge(
    econ_customer,
    on="customer_id",
    how="left"
)

customer_summary["launch_orders"] = (
    customer_summary["launch_orders"].fillna(0)
)

for col in [
    "net_revenue",
    "variable_cost",
    "contribution_before_fixed_cost"
]:
    customer_summary[col] = customer_summary[col].fillna(0)

customer_summary.to_csv(
    "output/bonus1/customer_level_analysis.csv",
    index=False
)

segment_summary = customer_summary.groupby(
    "customer_segment"
).agg(
    customers=("customer_id", "nunique"),
    total_orders=("total_orders", "sum"),
    night_orders=("Night", "sum"),
    day_orders=("Day", "sum"),
    average_orders_per_customer=("total_orders", "mean"),
    average_gmv_per_customer=("total_gmv", "mean"),
    repeat_customers=("repeat_customer", "sum"),
    repeat_night_customers=("repeat_night_customer", "sum"),
    launch_orders=("launch_orders", "sum"),
    net_revenue_since_launch=("net_revenue", "sum"),
    variable_cost_since_launch=("variable_cost", "sum"),
    contribution_before_fixed_cost=(
        "contribution_before_fixed_cost", "sum"
    )
).reset_index()

segment_summary["repeat_rate_percentage"] = (
    segment_summary["repeat_customers"] /
    segment_summary["customers"] * 100
)

segment_summary["average_contribution_per_customer"] = (
    segment_summary["contribution_before_fixed_cost"] /
    segment_summary["customers"]
)

segment_summary["contribution_per_launch_order"] = np.where(
    segment_summary["launch_orders"] > 0,
    segment_summary["contribution_before_fixed_cost"] /
    segment_summary["launch_orders"],
    0
)

segment_summary.to_csv(
    "output/bonus1/segment_summary.csv",
    index=False
)

customer_city = orders.groupby(
    ["customer_id", "city"]
).agg(
    city_orders=("order_id", "nunique"),
    night_orders=("period", lambda x: (x == "Night").sum()),
    gmv=("gmv", "sum")
).reset_index()

customer_city = customer_city.merge(
    customer_periods[["customer_id", "customer_segment"]],
    on="customer_id",
    how="left"
)

city_summary = customer_city.groupby(
    ["city", "customer_segment"]
).agg(
    customers=("customer_id", "nunique"),
    orders=("city_orders", "sum"),
    night_orders=("night_orders", "sum"),
    gmv=("gmv", "sum")
).reset_index()

city_summary.to_csv(
    "output/bonus1/city_customer_segments.csv",
    index=False
)

orders["order_week"] = (
    orders["created_at_ist"].dt.normalize()
    - pd.to_timedelta(
        orders["created_at_ist"].dt.weekday, unit="D"
    )
)

first_order = orders.groupby("customer_id")[
    "order_week"
].min().rename("cohort_week")

cohort_data = orders.merge(
    first_order,
    on="customer_id",
    how="left"
)

cohort_data["week_number"] = (
    (cohort_data["order_week"] -
     cohort_data["cohort_week"]).dt.days // 7
)

cohort_sizes = first_order.groupby(
    first_order
).size().rename("cohort_size")

cohort_sizes.index.name = "cohort_week"

cohort_activity = cohort_data.groupby(
    ["cohort_week", "week_number"]
)["customer_id"].nunique().reset_index(
    name="active_customers"
)

cohort_activity = cohort_activity.merge(
    cohort_sizes,
    on="cohort_week"
)

cohort_activity["retention_percentage"] = (
    cohort_activity["active_customers"] /
    cohort_activity["cohort_size"] * 100
)

cohort_activity.to_csv(
    "output/bonus1/cohort_retention.csv",
    index=False
)

retention_pivot = cohort_activity.pivot(
    index="cohort_week",
    columns="week_number",
    values="retention_percentage"
)

night_customers = customer_summary[
    customer_summary["Night"] > 0
].copy()

night_customer_daytime = pd.DataFrame([{
    "night_customers": len(night_customers),
    "also_order_during_day": (
        night_customers["Day"] > 0
    ).sum(),
    "night_only_customers": (
        night_customers["Day"] == 0
    ).sum()
}])

night_customer_daytime["also_day_percentage"] = (
    night_customer_daytime["also_order_during_day"] /
    night_customer_daytime["night_customers"] * 100
)

night_customer_daytime["night_only_percentage"] = (
    night_customer_daytime["night_only_customers"] /
    night_customer_daytime["night_customers"] * 100
)

night_customer_daytime.to_csv(
    "output/bonus1/night_customer_daytime_behaviour.csv",
    index=False
)

fig1 = px.bar(
    segment_summary,
    x="customer_segment",
    y="customers",
    color="customer_segment",
    title="Customer Distribution by Segment",
    text="customers"
)
fig1.write_html("output/bonus1/customer_segments.html")

fig2 = px.bar(
    segment_summary,
    x="customer_segment",
    y="average_orders_per_customer",
    color="customer_segment",
    title="Average Orders per Customer"
)
fig2.write_html("output/bonus1/customer_order_frequency.html")

fig3 = go.Figure(
    data=go.Heatmap(
        z=retention_pivot.values,
        x=[f"Week {int(x)}" for x in retention_pivot.columns],
        y=[str(x.date()) for x in retention_pivot.index],
        colorscale="Blues",
        colorbar=dict(title="Retention %"),
        hoverongaps=False
    )
)

fig3.update_layout(
    title="Weekly Customer Cohort Retention",
    xaxis_title="Weeks Since First Purchase",
    yaxis_title="Customer Acquisition Week"
)
fig3.write_html("output/bonus1/cohort_retention_heatmap.html")

fig4 = px.bar(
    segment_summary,
    x="customer_segment",
    y="contribution_before_fixed_cost",
    color="customer_segment",
    title="Segment Contribution Since Launch (Before Fixed Costs)",
    labels={"contribution_before_fixed_cost": "Contribution (₹)"}
)
fig4.write_html("output/bonus1/segment_profitability.html")

print("\nCUSTOMER SEGMENT SUMMARY")
print(segment_summary.round(2).to_string(index=False))

print("\nNIGHT CUSTOMER DAYTIME BEHAVIOUR")
print(night_customer_daytime.round(2).to_string(index=False))

print("\nCOHORT RETENTION SAMPLE")
print(cohort_activity.head(15).round(2).to_string(index=False))

print("\nBONUS 01 COMPLETED SUCCESSFULLY")
print("\nGenerated files inside output/bonus1/")
