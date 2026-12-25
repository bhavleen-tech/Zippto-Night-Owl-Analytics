
import duckdb

con = duckdb.connect("output/zippto_analysis.duckdb")

with open("07_business_analysis.sql", "r") as file:
    sql = file.read()

queries = [
    q.strip()
    for q in sql.split(";")
    if q.strip()
]

for i, query in enumerate(queries, start=1):
    print(f"SQL QUERY {i}")

    result = con.execute(query).fetchdf()
    print(result.to_string(index=False))

con.close()
