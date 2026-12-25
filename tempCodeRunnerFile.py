import duckdb
con = duckdb.connect("output/zippto_analysis.duckdb")
with open("07_business_analysis.sql", "r") as file:
    sql = file.read()

result = con.execute(sql).fetchdf()

print("\nSQL QUERY RESULT:")
print(result)

con.close()