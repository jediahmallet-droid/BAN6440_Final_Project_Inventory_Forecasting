from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "illustrative_weekly_sales.csv"
OUTPUT = ROOT / "outputs" / "clean_weekly_sales.csv"

def main():
    df = pd.read_csv(INPUT, parse_dates=["week"])
    required = {"week", "product", "units_sold", "unit_price_GHS", "supplier_lead_time_weeks"}
    missing_cols = required - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {sorted(missing_cols)}")
    if df[list(required)].isna().any().any():
        raise ValueError("Missing values detected in required fields; investigate before modelling.")
    if df.duplicated(subset=["week", "product"]).any():
        raise ValueError("Duplicate product-week records detected.")
    if (df["units_sold"] < 0).any():
        raise ValueError("Negative units_sold detected; review returns/cancellations separately.")
    df = df.sort_values(["product", "week"]).reset_index(drop=True)
    if not df.groupby("product")["week"].apply(lambda x: x.is_monotonic_increasing).all():
        raise ValueError("Weekly records are not chronological.")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT, index=False)
    print(f"Data quality checks passed. Rows={len(df)}, products={df['product'].nunique()}")
    print(f"Saved: {OUTPUT}")

if __name__ == "__main__":
    main()
