from pathlib import Path
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "outputs" / "clean_weekly_sales.csv"
OUT = ROOT / "outputs" / "four_week_future_forecast.csv"

def main():
    df = pd.read_csv(DATA, parse_dates=["week"]).sort_values(["product", "week"])
    rows = []
    for product, group in df.groupby("product", sort=True):
        fit = ExponentialSmoothing(group["units_sold"].astype(float).to_numpy(),
                                   trend="add", seasonal=None,
                                   initialization_method="estimated").fit(optimized=True)
        forecasts = fit.forecast(4)
        last_week = group["week"].max()
        for step, value in enumerate(forecasts, start=1):
            rows.append({"product": product,
                         "forecast_week": (last_week + pd.Timedelta(weeks=step)).date().isoformat(),
                         "forecast_units": max(0, round(float(value), 1))})
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print(f"Saved four-week forecasts: {OUT}")

if __name__ == "__main__":
    main()
