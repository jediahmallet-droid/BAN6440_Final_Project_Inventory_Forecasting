# BAN6440 Final Project — Inventory Forecasting Prototype

## Purpose
This academic prototype demonstrates a reproducible demand-forecasting workflow for a roofing-materials inventory scenario. The dataset is synthetic and must not be represented as actual company records or proof of business savings.

## Data
`data/illustrative_weekly_sales.csv` contains 96 rows: 24 weekly observations for each of four product groups. Fields include week, product, units sold, illustrative unit price, and assumed supplier lead time.

## Run locally
Use Python 3.11 in a virtual environment.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/data_preparation.py
python src/train_evaluate.py
python src/forecast_future.py
```

## Evaluation protocol
For each product, the last four weekly observations are held out for testing and earlier observations are used for fitting. The primary comparison is Holt's linear exponential smoothing against a naive forecast that repeats the final training observation. MAE and RMSE are reported. This is a small demonstration split, not a robust estimate of production performance.

## Architecture
The architecture diagram shows proposed cloud integration targets (BigQuery and Databricks/Spark), MLflow model tracking, a containerized forecast service, and monitoring. These cloud services are design recommendations; the prototype does not claim to have deployed them. Airflow and Docker are included in the production-ready plan as orchestration and packaging layers.

## Reproducibility and governance
- Do not randomly shuffle time-series rows.
- Preserve the chronological holdout.
- Record data and model versions.
- Review unusually high/low sales rather than automatically deleting them.
- Forecasts are decision support only; planners should approve replenishment actions.
