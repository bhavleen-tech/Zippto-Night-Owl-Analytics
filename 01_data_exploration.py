import pandas as pd
import json
import os

DATA_PATH = "data"

print("=" * 50)
print("ZIPPTO NIGHT OWL - DATA EXPLORATION")
print("=" * 50)

orders = pd.read_csv(os.path.join(DATA_PATH, "orders.csv"))
customers = pd.read_csv(os.path.join(DATA_PATH, "customers.csv"))
stores = pd.read_csv(os.path.join(DATA_PATH, "stores.csv"))
riders = pd.read_csv(os.path.join(DATA_PATH, "riders.csv"))
experiment = pd.read_csv(
    os.path.join(DATA_PATH, "experiment_assignment.csv")
)
rider_cost = pd.read_csv(
    os.path.join(DATA_PATH, "cost_rider_by_hour.csv")
)

with open(os.path.join(DATA_PATH, "cost_sheet.json")) as f:
    costs = json.load(f)

print("\nDATASET SIZES")

for name, df in {
    "Orders": orders,
    "Customers": customers,
    "Stores": stores,
    "Riders": riders,
    "Experiment": experiment
}.items():
    print(f"{name}: {df.shape[0]} rows, {df.shape[1]} columns")

print("\nORDER COLUMNS")
print(orders.columns.tolist())

print("\nFIRST FIVE ORDERS")
print(orders.head())

print("\nMISSING VALUES")
print(orders.isnull().sum())

print("\nDUPLICATE ROWS")
print("Exact duplicate rows:", orders.duplicated().sum())
print("Duplicate order IDs:", orders["order_id"].duplicated().sum())

print("\nORDER STATUS")
print(orders["status"].value_counts(dropna=False))

print("\nCITY NAMES")
print(orders["city"].value_counts(dropna=False))

print("\nCOST SHEET")
print(costs)

print("\nDATA EXPLORATION COMPLETED!")
