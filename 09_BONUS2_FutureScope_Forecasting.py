
from pathlib import Path
import warnings
import pandas as pd
import numpy as np
import statsmodels.api as sm
import plotly.graph_objects as go
from plotly.subplots import make_subplots

warnings.filterwarnings("ignore")

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "output" / "orders_with_economics.csv"
OUTPUT_DIR = BASE_DIR / "output" / "bonus2"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

orders = pd.read_csv(INPUT_FILE)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)

orders["hour"] = orders["created_at_ist"].dt.hour
orders["date"] = orders["created_at_ist"].dt.date
orders["week"] = (
    orders["created_at_ist"]
    .dt.to_period("W-SUN")
    .dt.start_time
)

night_orders = orders[
    (orders["hour"] >= 0) & (orders["hour"] <= 3)
].copy()

weekly = (
    night_orders.groupby("week")
    .agg(
        night_orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        variable_cost=("variable_cost", "sum")
    )
    .reset_index()
    .sort_values("week")
)

weekly["contribution_before_fixed_cost"] = (
    weekly["net_revenue"] - weekly["variable_cost"]
)

weekly["night_store_cost"] = 128800

weekly["contribution_after_fixed_cost"] = (
    weekly["contribution_before_fixed_cost"]
    - weekly["night_store_cost"]
)

if len(weekly) < 4:
    raise ValueError("At least 4 weeks of data are required for forecasting.")

metrics = [
    "night_orders",
    "gmv",
    "net_revenue",
    "variable_cost"
]

future_dates = pd.date_range(
    start=weekly["week"].max() + pd.Timedelta(days=7),
    periods=4,
    freq="7D"
)

forecast_results = []

for metric in metrics:
    values = weekly[metric].astype(float).values
    x = np.arange(len(values))
    X = sm.add_constant(x)

    model = sm.OLS(values, X).fit()

    future_x = np.arange(len(values), len(values) + 4)
    future_X = sm.add_constant(future_x)

    predictions = model.get_prediction(future_X).summary_frame(
        alpha=0.05
    )

    for i in range(4):
        forecast_results.append({
            "week": future_dates[i],
            "metric": metric,
            "forecast": max(0, predictions.iloc[i]["mean"]),
            "lower_95": max(0, predictions.iloc[i]["obs_ci_lower"]),
            "upper_95": max(0, predictions.iloc[i]["obs_ci_upper"])
        })

forecast = pd.DataFrame(forecast_results)

forecast_pivot = forecast.pivot(
    index="week",
    columns="metric",
    values="forecast"
).reset_index()

forecast_pivot["contribution_before_fixed_cost"] = (
    forecast_pivot["net_revenue"]
    - forecast_pivot["variable_cost"]
)

forecast_pivot["night_store_cost"] = 128800

forecast_pivot["contribution_after_fixed_cost"] = (
    forecast_pivot["contribution_before_fixed_cost"]
    - forecast_pivot["night_store_cost"]
)

forecast_pivot["forecast_type"] = "Trend-based estimate"

weekly["forecast_type"] = "Actual"

weekly_report = weekly.rename(columns={"week": "date"})

forecast_report = forecast_pivot.rename(columns={"week": "date"})

combined = pd.concat(
    [
        weekly_report[
            [
                "date",
                "night_orders",
                "gmv",
                "net_revenue",
                "variable_cost",
                "contribution_before_fixed_cost",
                "night_store_cost",
                "contribution_after_fixed_cost",
                "forecast_type"
            ]
        ],
        forecast_report[
            [
                "date",
                "night_orders",
                "gmv",
                "net_revenue",
                "variable_cost",
                "contribution_before_fixed_cost",
                "night_store_cost",
                "contribution_after_fixed_cost",
                "forecast_type"
            ]
        ]
    ],
    ignore_index=True
)

weekly.to_csv(
    OUTPUT_DIR / "actual_weekly_night_performance.csv",
    index=False
)

forecast.to_csv(
    OUTPUT_DIR / "four_week_forecast_detailed.csv",
    index=False
)

combined.to_csv(
    OUTPUT_DIR / "actual_vs_forecast.csv",
    index=False
)

fig = make_subplots(
    rows=2,
    cols=2,
    subplot_titles=[
        "Night Orders Forecast",
        "GMV Forecast",
        "Net Revenue Forecast",
        "Contribution After Fixed Cost"
    ]
)

chart_metrics = [
    ("night_orders", "Night Orders", 1, 1),
    ("gmv", "GMV (₹)", 1, 2),
    ("net_revenue", "Net Revenue (₹)", 2, 1),
    ("contribution_after_fixed_cost", "Contribution (₹)", 2, 2)
]

for metric, label, row, col in chart_metrics:
    fig.add_trace(
        go.Scatter(
            x=weekly["week"],
            y=weekly[metric] if metric in weekly.columns else (
                weekly["contribution_after_fixed_cost"]
            ),
            mode="lines+markers",
            name=f"Actual {label}"
        ),
        row=row,
        col=col
    )

    if metric == "contribution_after_fixed_cost":
        forecast_values = forecast_pivot[metric]
        lower = (
            forecast_pivot["net_revenue"]
            - forecast_pivot["variable_cost"]
            - forecast_pivot["night_store_cost"]
        )
        upper = lower.copy()
    else:
        forecast_values = forecast_pivot[metric]
        interval = forecast[forecast["metric"] == metric]
        lower = interval["lower_95"].values
        upper = interval["upper_95"].values

    fig.add_trace(
        go.Scatter(
            x=future_dates,
            y=forecast_values,
            mode="lines+markers",
            name=f"Forecast {label}"
        ),
        row=row,
        col=col
    )

    if metric != "contribution_after_fixed_cost":
        fig.add_trace(
            go.Scatter(
                x=list(future_dates) + list(future_dates[::-1]),
                y=list(upper) + list(lower[::-1]),
                fill="toself",
                mode="lines",
                line=dict(width=0),
                opacity=0.18,
                name=f"95% interval {label}",
                showlegend=False
            ),
            row=row,
            col=col
        )

fig.update_layout(
    title="BONUS 02 — FutureScope: Four-Week Night Business Forecast",
    height=850,
    template="plotly_white"
)

fig.write_html(
    OUTPUT_DIR / "futurescope_forecast_dashboard.html"
)

print("\nBONUS 02 — FUTURESCOPE FORECASTING")
print("=" * 60)

print("\nACTUAL WEEKLY NIGHT PERFORMANCE")
print(weekly.round(2).to_string(index=False))

print("\nFOUR-WEEK FORECAST")
print(forecast_pivot.round(2).to_string(index=False))

print("\nFORECAST UNCERTAINTY — 95% PREDICTION INTERVALS")
print(forecast.round(2).to_string(index=False))

print("\nTOTAL PROJECTED FOUR-WEEK CONTRIBUTION")
print(
    round(
        forecast_pivot["contribution_after_fixed_cost"].sum(),
        2
    )
)

print("\nFILES GENERATED:")
for file in OUTPUT_DIR.iterdir():
    print(file.name)

print("\nBONUS 02 COMPLETED SUCCESSFULLY")
