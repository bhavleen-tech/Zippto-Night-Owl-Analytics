import pandas as pd
import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest
from statsmodels.stats.contingency_tables import Table2x2

print("=" * 65)
print("ZIPPTO - FREE DELIVERY EXPERIMENT ANALYSIS")
print("=" * 65)

launch_date = pd.Timestamp("2026-09-28")

assignment = pd.read_csv("data/experiment_assignment.csv")
customers = pd.read_csv("data/customers.csv")
all_orders = pd.read_csv("output/cleaned_delivered_orders.csv")
orders = pd.read_csv("output/orders_with_economics.csv")

all_orders["created_at_ist"] = pd.to_datetime(all_orders["created_at_ist"])
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])


print("\n1. RANDOMISATION CHECK")

print("\nAssigned users:")
print(assignment["experiment_group"].value_counts())

customer_groups = assignment.merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left"
)

city_table = pd.crosstab(
    customer_groups["city"],
    customer_groups["experiment_group"]
)

chi2, city_p, _, _ = stats.chi2_contingency(city_table)

print("\nCity distribution by experiment group:")
print(city_table)
print("City balance chi-square p-value:", round(city_p, 4))

prelaunch = all_orders[
    all_orders["created_at_ist"] < launch_date
]

previous_orders = (
    prelaunch.groupby("customer_id")
    .size()
    .rename("previous_orders")
)

user_baseline = assignment.merge(
    previous_orders,
    on="customer_id",
    how="left"
)

user_baseline["previous_orders"] = (
    user_baseline["previous_orders"].fillna(0)
)

control_baseline = user_baseline[
    user_baseline["experiment_group"] == "control"
]["previous_orders"]

treatment_baseline = user_baseline[
    user_baseline["experiment_group"] == "free_delivery"
]["previous_orders"]

baseline_test = stats.ttest_ind(
    treatment_baseline,
    control_baseline,
    equal_var=False
)

print("\nAverage pre-launch orders per assigned user:")
print("Control:", round(control_baseline.mean(), 4))
print("Free delivery:", round(treatment_baseline.mean(), 4))
print("Baseline p-value:", round(baseline_test.pvalue, 4))

print("\n2. PREPARING EXPERIMENT DATA")

night = orders[orders["hour_band"] == "Night"].copy()

night = night.merge(
    assignment,
    on="customer_id",
    how="inner"
)
night["user_contribution"] = (
    night["net_revenue"] - night["variable_cost"]
)

user_metrics = (
    night.groupby(["customer_id", "experiment_group"])
    .agg(
        night_orders=("order_id", "count"),
        night_gmv=("gmv", "sum"),
        night_revenue=("net_revenue", "sum"),
        night_contribution=("user_contribution", "sum")
    )
    .reset_index()
)

user_metrics = assignment[[
    "customer_id", "experiment_group"
]].merge(
    user_metrics,
    on=["customer_id", "experiment_group"],
    how="left"
)

metric_columns = [
    "night_orders",
    "night_gmv",
    "night_revenue",
    "night_contribution"
]

user_metrics[metric_columns] = (
    user_metrics[metric_columns].fillna(0)
)

user_metrics["converted"] = (
    user_metrics["night_orders"] > 0
).astype(int)

user_metrics["user_aov"] = np.where(
    user_metrics["night_orders"] > 0,
    user_metrics["night_gmv"] / user_metrics["night_orders"],
    np.nan
)

print("\n3. EXPERIMENT GROUP PERFORMANCE")

summary = user_metrics.groupby("experiment_group").agg(
    assigned_users=("customer_id", "count"),
    converted_users=("converted", "sum"),
    total_night_orders=("night_orders", "sum"),
    total_night_gmv=("night_gmv", "sum"),
    total_contribution=("night_contribution", "sum"),
    average_orders_per_user=("night_orders", "mean"),
    conversion_rate=("converted", "mean"),
    average_contribution_per_user=("night_contribution", "mean"),
    average_user_aov=("user_aov", "mean")
)

summary["orders_per_converted_user"] = (
    summary["total_night_orders"] /
    summary["converted_users"]
)

summary["aov_per_order"] = (
    summary["total_night_gmv"] /
    summary["total_night_orders"]
)

summary["contribution_per_order"] = (
    summary["total_contribution"] /
    summary["total_night_orders"]
)

print(summary.round(4).to_string())


print("\n4. FREE DELIVERY LIFT")

control = summary.loc["control"]
treatment = summary.loc["free_delivery"]

def calculate_lift(control_value, treatment_value):
    if control_value == 0:
        return np.nan
    return (
        (treatment_value - control_value)
        / control_value
    ) * 100

print(
    "Night orders per assigned user lift:",
    round(calculate_lift(
        control["average_orders_per_user"],
        treatment["average_orders_per_user"]
    ), 2), "%"
)

print(
    "Conversion rate lift:",
    round(calculate_lift(
        control["conversion_rate"],
        treatment["conversion_rate"]
    ), 2), "%"
)

print(
    "AOV lift:",
    round(calculate_lift(
        control["aov_per_order"],
        treatment["aov_per_order"]
    ), 2), "%"
)

print(
    "Contribution per assigned user lift:",
    round(calculate_lift(
        control["average_contribution_per_user"],
        treatment["average_contribution_per_user"]
    ), 2), "%"
)


print("\n5. STATISTICAL SIGNIFICANCE")

def compare_users(metric):
    c = user_metrics.loc[
        user_metrics["experiment_group"] == "control",
        metric
    ].to_numpy()

    t = user_metrics.loc[
        user_metrics["experiment_group"] == "free_delivery",
        metric
    ].to_numpy()

    test = stats.ttest_ind(t, c, equal_var=False)

    difference = t.mean() - c.mean()

    se = np.sqrt(
        t.var(ddof=1) / len(t) +
        c.var(ddof=1) / len(c)
    )

    df_num = (
        t.var(ddof=1) / len(t) +
        c.var(ddof=1) / len(c)
    ) ** 2

    df_den = (
        (t.var(ddof=1) / len(t)) ** 2 / (len(t) - 1)
        +
        (c.var(ddof=1) / len(c)) ** 2 / (len(c) - 1)
    )

    degrees_freedom = df_num / df_den
    critical = stats.t.ppf(0.975, degrees_freedom)

    lower = difference - critical * se
    upper = difference + critical * se

    print(f"\nMetric: {metric}")
    print("Control mean:", round(c.mean(), 4))
    print("Free delivery mean:", round(t.mean(), 4))
    print("Difference:", round(difference, 4))
    print("95% CI:", (round(lower, 4), round(upper, 4)))
    print("P-value:", round(test.pvalue, 6))

compare_users("night_orders")
compare_users("night_contribution")

converted = [
    int(treatment["converted_users"]),
    int(control["converted_users"])
]

assigned = [
    int(treatment["assigned_users"]),
    int(control["assigned_users"])
]

z_stat, conversion_p = proportions_ztest(
    converted,
    assigned
)

print("\nConversion rate p-value:", round(conversion_p, 6))

print("\n6. AOV SIGNIFICANCE")

aov_test_data = user_metrics[
    user_metrics["night_orders"] > 0
]

c_aov = aov_test_data.loc[
    aov_test_data["experiment_group"] == "control",
    "user_aov"
]

t_aov = aov_test_data.loc[
    aov_test_data["experiment_group"] == "free_delivery",
    "user_aov"
]

aov_test = stats.ttest_ind(
    t_aov,
    c_aov,
    equal_var=False
)

print("AOV per converting user p-value:",
      round(aov_test.pvalue, 6))

print("\n7. WEEKLY NIGHT ORDER TREND")

night["week"] = (
    (night["created_at_ist"] - launch_date).dt.days // 7
) + 1

weekly = (
    night.groupby(["week", "experiment_group"])
    .agg(night_orders=("order_id", "count"))
    .reset_index()
)

group_sizes = assignment["experiment_group"].value_counts()

weekly["assigned_users"] = weekly[
    "experiment_group"
].map(group_sizes)

weekly["orders_per_assigned_user"] = (
    weekly["night_orders"] / weekly["assigned_users"]
)

print(weekly.round(4).to_string(index=False))

print("\nNOVELTY EFFECT CHECK")

for group in ["control", "free_delivery"]:
    group_weekly = weekly[
        weekly["experiment_group"] == group
    ]

    first_two = group_weekly[
        group_weekly["week"] <= 2
    ]["orders_per_assigned_user"].mean()

    later = group_weekly[
        group_weekly["week"] > 2
    ]["orders_per_assigned_user"].mean()

    print(f"\n{group}:")
    print("First two weeks:", round(first_two, 4))
    print("Later weeks:", round(later, 4))

summary.to_csv("output/experiment_summary.csv")
weekly.to_csv("output/experiment_weekly_trend.csv", index=False)
user_metrics.to_csv("output/experiment_user_metrics.csv", index=False)

print("\nFILES SAVED:")
print("output/experiment_summary.csv")
print("output/experiment_weekly_trend.csv")
print("output/experiment_user_metrics.csv")

print("\nEXPERIMENT ANALYSIS COMPLETED!")
