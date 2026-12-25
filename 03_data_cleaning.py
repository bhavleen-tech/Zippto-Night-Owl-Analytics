import pandas as pd
import os

orders = pd.read_csv("data/orders.csv")

print("=" * 55)
print("ZIPPTO - DATA CLEANING")
print("=" * 55)

raw_count = len(orders)

utc_count = (orders["source_system"] == "legacy_pos").sum()

print("\n1. TIMEZONE CLEANING")
print("Raw UTC timestamp rows:", utc_count)

app_mask = orders["source_system"] == "app"
legacy_mask = orders["source_system"] == "legacy_pos"

orders["created_at_ist"] = pd.NaT

orders.loc[app_mask, "created_at_ist"] = pd.to_datetime(
    orders.loc[app_mask, "created_at"],
    format="%Y-%m-%d %H:%M:%S"
)

legacy_time = pd.to_datetime(
    orders.loc[legacy_mask, "created_at"],
    utc=True
)

orders.loc[legacy_mask, "created_at_ist"] = (
    legacy_time.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
)

print("Timezone conversion completed.")

print("\n2. CITY STANDARDISATION")

city_mapping = {
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

orders["city"] = (
    orders["city"].str.strip().str.lower().map(city_mapping)
)

print("Standardised cities:")
print(orders["city"].value_counts())

print("\n3. DUPLICATE REMOVAL")

exact_duplicates = orders.duplicated().sum()

print("Exact duplicate rows:", exact_duplicates)

orders["source_priority"] = orders["source_system"].map({
    "app": 0,
    "legacy_pos": 1
})

orders = orders.sort_values(
    ["order_id", "source_priority"]
)

before_dedup = len(orders)

orders = orders.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

duplicates_removed = before_dedup - len(orders)

orders.drop(columns=["source_priority"], inplace=True)

print("Duplicate rows removed:", duplicates_removed)
print("Rows remaining:", len(orders))

print("\n4. TEST ORDER REMOVAL")

test_count = orders["is_test"].sum()

orders = orders[orders["is_test"] == False].copy()

print("Test orders removed:", test_count)
print("Rows remaining:", len(orders))

print("\n5. FINAL DATA QUALITY CHECK")

print("Remaining duplicate IDs:",
      orders["order_id"].duplicated().sum())

print("Missing cities:", orders["city"].isna().sum())

print("Remaining test orders:", orders["is_test"].sum())

print("Final status counts:")
print(orders["status"].value_counts())

os.makedirs("output", exist_ok=True)

orders.to_csv(
    "output/cleaned_orders.csv",
    index=False
)

summary = pd.DataFrame({
    "Metric": [
        "Raw rows",
        "UTC timestamp rows",
        "Exact duplicate rows",
        "Duplicate rows removed",
        "Test orders removed",
        "Final rows"
    ],
    "Count": [
        raw_count,
        utc_count,
        exact_duplicates,
        duplicates_removed,
        test_count,
        len(orders)
    ]
})

summary.to_csv(
    "output/data_quality_summary.csv",
    index=False
)

print("\nCLEANED DATASET SAVED SUCCESSFULLY!")
print("Location: output/cleaned_orders.csv")
print("Quality report: output/data_quality_summary.csv")