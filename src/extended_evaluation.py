
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.holtwinters import ExponentialSmoothing

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "outputs" / "clean_weekly_sales.csv"
OUT = ROOT / "outputs"

HORIZON = 4
ROLLING_ORIGINS = [12, 14, 16, 18, 20]
MA_WINDOWS = [2, 3, 4, 6]


def calculate_metrics(actual, predicted):
    return {
        "MAE": mean_absolute_error(actual, predicted),
        "RMSE": mean_squared_error(actual, predicted) ** 0.5
    }


def fit_holt(train, damped=False):
    model = ExponentialSmoothing(
        train,
        trend="add",
        damped_trend=damped,
        seasonal=None,
        initialization_method="estimated"
    )
    return model.fit(optimized=True)


def rolling_origin_evaluation(df):
    prediction_rows = []

    for product, group in df.groupby("product", sort=True):
        group = group.sort_values("week").reset_index(drop=True)
        values = group["units_sold"].astype(float).to_numpy()

        for origin in ROLLING_ORIGINS:
            train = values[:origin]
            actual = values[origin:origin + HORIZON]

            if len(actual) != HORIZON:
                continue

            predictions = {
                "Naive last observation": [train[-1]] * HORIZON,
                "Three-week moving average": [
                    float(train[-3:].mean())
                ] * HORIZON,
                "Holt linear trend": fit_holt(train).forecast(HORIZON),
                "Damped Holt trend": fit_holt(
                    train, damped=True
                ).forecast(HORIZON)
            }

            for model_name, forecast in predictions.items():
                for step in range(HORIZON):
                    prediction_rows.append({
                        "product": product,
                        "origin_training_observations": origin,
                        "forecast_week": group.loc[
                            origin + step, "week"
                        ].date().isoformat(),
                        "model": model_name,
                        "actual_units": float(actual[step]),
                        "forecast_units": float(forecast[step]),
                        "absolute_error": abs(
                            float(actual[step]) - float(forecast[step])
                        )
                    })

    predictions_df = pd.DataFrame(prediction_rows)
    predictions_df.to_csv(
        OUT / "rolling_origin_predictions.csv", index=False
    )

    metric_rows = []

    for (product, model), group in predictions_df.groupby(
        ["product", "model"]
    ):
        metrics = calculate_metrics(
            group["actual_units"],
            group["forecast_units"]
        )
        metric_rows.append({
            "product": product,
            "model": model,
            **metrics,
            "forecast_observations": len(group),
            "rolling_origins": group[
                "origin_training_observations"
            ].nunique()
        })

    metrics_df = pd.DataFrame(metric_rows)
    metrics_df.to_csv(
        OUT / "rolling_origin_metrics.csv", index=False
    )

    overall = (
        metrics_df.groupby("model")[["MAE", "RMSE"]]
        .mean()
        .reset_index()
    )
    overall.to_csv(
        OUT / "rolling_origin_overall_comparison.csv", index=False
    )

    print("\nROLLING-ORIGIN OVERALL COMPARISON")
    print(overall.to_string(index=False))


def sensitivity_analysis(df):
    rows = []

    for product, group in df.groupby("product", sort=True):
        group = group.sort_values("week")
        values = group["units_sold"].astype(float).to_numpy()

        train = values[:-HORIZON]
        actual = values[-HORIZON:]

        # Moving-average window sensitivity
        for window in MA_WINDOWS:
            forecast = [float(train[-window:].mean())] * HORIZON
            metrics = calculate_metrics(actual, forecast)

            rows.append({
                "product": product,
                "model": "Moving average",
                "setting": f"{window}-week window",
                **metrics
            })

        # Holt trend sensitivity
        for damped in [False, True]:
            forecast = fit_holt(
                train, damped=damped
            ).forecast(HORIZON)

            metrics = calculate_metrics(actual, forecast)

            rows.append({
                "product": product,
                "model": "Holt",
                "setting": (
                    "Damped trend" if damped
                    else "Undamped trend"
                ),
                **metrics
            })

    results = pd.DataFrame(rows)
    results.to_csv(
        OUT / "sensitivity_analysis.csv", index=False
    )

    print("\nSENSITIVITY ANALYSIS")
    print(results.to_string(index=False))


def data_quality_evaluation(df):
    rows = []

    def add_check(name, count, result):
        rows.append({
            "check": name,
            "issue_count": int(count),
            "result": result
        })

    add_check(
        "Missing cells",
        df.isna().sum().sum(),
        "No missing cells" if not df.isna().any().any()
        else "Missing values require investigation"
    )

    add_check(
        "Duplicate full rows",
        df.duplicated().sum(),
        "No duplicate full rows"
    )

    add_check(
        "Duplicate product-week records",
        df.duplicated(["week", "product"]).sum(),
        "No duplicate product-week records"
    )

    add_check(
        "Negative sales",
        (df["units_sold"] < 0).sum(),
        "No negative sales values"
    )

    add_check(
        "Non-positive prices",
        (df["unit_price_GHS"] <= 0).sum(),
        "Prices are positive"
    )

    add_check(
        "Invalid lead times",
        (
            (df["supplier_lead_time_weeks"] <= 0)
            | (df["supplier_lead_time_weeks"] % 1 != 0)
        ).sum(),
        "Lead times are positive whole weeks"
    )

    add_check(
        "Invalid weekly intervals",
        sum(
            (
                group.sort_values("week")["week"]
                .diff().dropna().dt.days != 7
            ).sum()
            for _, group in df.groupby("product")
        ),
        "All observations are seven days apart"
    )

    # Flag potential outliers using the IQR rule.
    # These are flagged for review, not automatically removed.
    outlier_count = 0

    for product, group in df.groupby("product"):
        q1 = group["units_sold"].quantile(0.25)
        q3 = group["units_sold"].quantile(0.75)
        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        outlier_count += (
            (group["units_sold"] < lower)
            | (group["units_sold"] > upper)
        ).sum()

    add_check(
        "Potential sales outliers (IQR)",
        outlier_count,
        "Flagged for review; no automatic removal"
    )

    quality = pd.DataFrame(rows)
    quality.to_csv(
        OUT / "expanded_data_quality_summary.csv", index=False
    )

    print("\nEXPANDED DATA QUALITY SUMMARY")
    print(quality.to_string(index=False))


def per_product_comparison():
    metrics_path = OUT / "model_metrics.csv"
    metrics = pd.read_csv(metrics_path)

    metrics["product_best_model"] = (
        metrics.groupby("product")["MAE"]
        .transform("min")
        == metrics["MAE"]
    )

    metrics.to_csv(
        OUT / "per_product_model_comparison.csv", index=False
    )

    print("\nBEST MODEL PER PRODUCT")
    print(
        metrics[metrics["product_best_model"]][
            ["product", "model", "MAE", "RMSE"]
        ].to_string(index=False)
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATA, parse_dates=["week"])
    df = df.sort_values(["product", "week"]).reset_index(drop=True)

    if df.empty:
        raise ValueError("The cleaned dataset is empty.")

    print("Dataset:", df.shape)
    print("Products:", df["product"].nunique())

    rolling_origin_evaluation(df)
    sensitivity_analysis(df)
    data_quality_evaluation(df)
    per_product_comparison()

    print("\nExtended evaluation completed successfully.")
    print("Results saved in:", OUT)


if __name__ == "__main__":
    main()
