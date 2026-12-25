import pandas as pd

orders = pd.read_csv("data/orders.csv")

print("\n DATA QUALITY INVESTIGATION \n")

print("1. EXACT DUPLICATE ROWS")
print(orders.duplicated().sum())

print("\n2. REPEATED ORDER IDs")
repeated = orders[orders.duplicated("order_id", keep=False)]

print("Rows with repeated IDs:", len(repeated))
print("Unique repeated order IDs:", repeated["order_id"].nunique())

print("\nEXAMPLE REPEATED ORDERS")
print(
    repeated.sort_values("order_id")
    [["order_id", "source_system", "created_at",
      "status", "city", "gmv"]]
    .head(20).to_string(index=False)
)

print("\n3. SOURCE SYSTEM COUNTS")
print(orders["source_system"].value_counts())

print("\n4. CITY VARIATIONS")
print(orders["city"].value_counts())

print("\n5. TEST ORDERS")
print(orders["is_test"].value_counts())

print("\n6. ORDER STATUS")
print(orders["status"].value_counts())

print("\n7. NEGATIVE GMV RECORDS")
print(orders[orders["gmv"] < 0]["status"].value_counts())

print("\n INVESTIGATION COMPLETE ")
