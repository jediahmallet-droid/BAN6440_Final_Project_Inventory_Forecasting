from pathlib import Path
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.holtwinters import ExponentialSmoothing

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "outputs" / "clean_weekly_sales.csv"
OUT = ROOT / "outputs"

def main():
    df = pd.read_csv(DATA, parse_dates=["week"]).sort_values(["product", "week"])
    pred_rows, metric_rows = [], []
    for product, group in df.groupby("product", sort=True):
        values = group["units_sold"].astype(float).to_numpy()
        if len(values) < 8:
            raise ValueError(f"Insufficient history for {product}: {len(values)} rows")
        split = len(values) - 4
        train, test = values[:split], values[split:]
        naive = [train[-1]] * len(test)
        moving_average = [float(train[-3:].mean())] * len(test)
        fit = ExponentialSmoothing(train, trend="add", seasonal=None, initialization_method="estimated").fit(optimized=True)
        holt = fit.forecast(len(test))
        for i, idx in enumerate(group.index[split:]):
            pred_rows.append({"product": product, "week": group.loc[idx, "week"].date().isoformat(),
                              "actual_units": float(test[i]), "naive_forecast": float(naive[i]),
                              "three_week_moving_average_forecast": float(moving_average[i]),
                              "holt_forecast": float(holt[i]),
                              "naive_absolute_error": abs(float(test[i])-float(naive[i])),
                              "moving_average_absolute_error": abs(float(test[i])-float(moving_average[i])),
                              "holt_absolute_error": abs(float(test[i])-float(holt[i]))})
        for name, prediction in [("Naive last observation", naive), ("Three-week moving average", moving_average), ("Holt linear trend", holt)]:
            metric_rows.append({"product": product, "model": name,
                                "MAE": mean_absolute_error(test, prediction),
                                "RMSE": mean_squared_error(test, prediction) ** 0.5,
                                "test_observations": len(test)})
    pd.DataFrame(pred_rows).to_csv(OUT / "forecast_test_predictions.csv", index=False)
    metrics = pd.DataFrame(metric_rows)
    metrics.to_csv(OUT / "model_metrics.csv", index=False)
    overall = metrics.groupby("model")[["MAE", "RMSE"]].mean().reset_index()
    overall.to_csv(OUT / "overall_model_comparison.csv", index=False)
    print("Mean metrics across product groups:")
    print(overall.to_string(index=False))
    print("Saved prediction and metric tables to outputs/")

if __name__ == "__main__":
    main()
