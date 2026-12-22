# BAN6440 Final Project - Inventory Forecasting Prototype

## Purpose
This academic prototype demonstrates a reproducible demand-forecasting workflow for a roofing-materials inventory scenario. The dataset is illustrative and must not be represented as actual company records or proof of business savings.

## Data
`data/illustrative_weekly_sales.csv` contains 96 rows: 24 weekly observations for each of four product groups. Fields include week, product, units sold, illustrative unit price, and assumed supplier lead time.

The cleaned dataset is saved as `outputs/clean_weekly_sales.csv`.

## Environment
The project was developed and tested using Python 3.12.10.

## Run the project
Activate the virtual environment and install dependencies:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Run these scripts from the project root in this order:

```powershell
python src/data_preparation.py
python src/train_evaluate.py
python src/extended_evaluation.py
python src/forecast_future.py
```

Results are saved in the `outputs` folder.

## Evaluation protocol

### Chronological holdout evaluation
For each product, the last four weekly observations are held out for testing, while earlier observations are used for fitting. The models compared are:
- Naive last observation
- Three-week moving average
- Holt linear trend

Mean Absolute Error (MAE) and Root Mean Squared Error (RMSE) are used for evaluation.

### Rolling-origin validation
The extended evaluation uses five expanding training windows of 12, 14, 16, 18, and 20 observations. Each window forecasts the following four weeks. It compares naive, moving-average, Holt linear trend, and damped Holt trend models.

### Sensitivity analysis
Moving-average windows of 2, 3, 4, and 6 weeks are compared. Damped and undamped Holt trends are also evaluated using the chronological holdout period.

The rolling-origin and chronological holdout results are separate evaluation exercises and should be interpreted separately.

## Data quality
The workflow checks for missing values, duplicate records, negative sales, invalid prices, invalid supplier lead times, irregular weekly intervals, and potential sales outliers.

Potential outliers are flagged for investigation rather than automatically removed.

## Forecast interpretation
The four-week forecast is generated using Holt linear trend fitted to the full available dataset. The supplied dataset ends on 15 June 2026, so the existing forecast covers 22 June to 13 July 2026. These are historical illustrative forecasts based on that dataset cutoff, not current operational forecasts.

## Architecture
The architecture diagram shows proposed cloud integration targets, including BigQuery, Databricks/Spark, MLflow, a containerized forecast service, Airflow, and monitoring. These are design recommendations; the prototype does not claim that these services have been deployed.

## Reproducibility and governance
- Preserve the chronological order of time-series observations.
- Record data and model versions.
- Review unusual sales values before deciding how to handle them.
- Do not treat illustrative forecasts as confirmed demand.
- Use forecasts as decision-support information, with human approval for replenishment decisions.