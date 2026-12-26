from pathlib import Path
from streamlit.testing.v1 import AppTest
app=AppTest.from_file(str(Path(__file__).with_name("app.py")),default_timeout=40).run()
assert not app.exception
for page in ["Night Profitability","Free-Delivery Experiment","Customer Intelligence","FutureScope Forecast","Executive Overview"]:
    app.radio[0].set_value(page).run()
    assert not app.exception, [e.message for e in app.exception]
    print(page, "OK", len(app.get("plotly_chart")), "charts")
app.multiselect[0].set_value(["Hyderabad"]).run()
assert not app.exception
app.button[0].click().run()
assert not app.exception and len(app.multiselect[0].value)==4
print("City filter and reset OK")
