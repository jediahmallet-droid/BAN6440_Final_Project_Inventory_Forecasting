from docx import Document
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

path = Path("report/proposal_plan.docx")
doc = Document(path)

# Avoid adding the same update twice.
if any(p.text.strip() == "Project Progress and Evidence Status" for p in doc.paragraphs):
    print("The progress section already exists. No changes made.")
    raise SystemExit

doc.add_heading("Project Progress and Evidence Status", level=1)

doc.add_paragraph(
    "This section records the evidence generated during development of the "
    "BAN6440 inventory forecasting prototype. The project uses synthetic "
    "illustrative data and does not represent verified company transactions."
)

doc.add_heading("Completed Work", level=2)

items = [
    "Prepared and cleaned a dataset containing 96 weekly observations across four roofing product groups.",
    "Checked missing values, duplicate records, invalid values, weekly intervals and potential outliers.",
    "Developed and evaluated naive, moving-average and Holt trend forecasting approaches.",
    "Completed chronological holdout evaluation using the final four observations for each product.",
    "Completed per-product model comparisons.",
    "Completed five-window expanding rolling-origin validation.",
    "Completed sensitivity analysis for moving-average windows and damped versus undamped Holt models.",
    "Generated forecast outputs, evaluation metrics, comparison files and supporting charts.",
    "Updated the model card with actual results, limitations, data-quality evidence and monitoring recommendations.",
]

for item in items:
    doc.add_paragraph(item, style="List Bullet")

doc.add_heading("Evidence Generated", level=2)

table = doc.add_table(rows=1, cols=2)
table.style = "Table Grid"

headers = ["Evidence", "Project location"]
for i, value in enumerate(headers):
    cell = table.rows[0].cells[i]
    cell.text = value
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "D9E2F3")
    cell._tc.get_or_add_tcPr().append(shd)
    for run in cell.paragraphs[0].runs:
        run.bold = True
        run.font.name = "Arial"
        run.font.size = Pt(9)

evidence = [
    ("Cleaned dataset", "outputs/clean_weekly_sales.csv"),
    ("Expanded data-quality checks", "outputs/expanded_data_quality_summary.csv"),
    ("Holdout predictions and metrics", "outputs/forecast_test_predictions.csv; outputs/model_metrics.csv"),
    ("Overall and per-product comparisons", "outputs/overall_model_comparison.csv; outputs/per_product_model_comparison.csv"),
    ("Rolling-origin validation", "outputs/rolling_origin_predictions.csv; outputs/rolling_origin_metrics.csv; outputs/rolling_origin_overall_comparison.csv"),
    ("Sensitivity analysis", "outputs/sensitivity_analysis.csv"),
    ("Forecast chart", "outputs/holdout_forecast_plot.png"),
    ("Future forecast generated from the June 2026 data cutoff", "outputs/four_week_future_forecast.csv"),
    ("Updated model card", "model_card/model_card.docx"),
]

for left, right in evidence:
    cells = table.add_row().cells
    cells[0].text = left
    cells[1].text = right
    for cell in cells:
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.name = "Arial"
                run.font.size = Pt(8)

doc.add_heading("Outstanding Work Before Submission", level=2)

remaining = [
    "Prepare the final project report and align it with the assignment instructions and marking rubric.",
    "Verify references against the original official documentation and format them consistently.",
    "Complete the Nexford AI Disclosure Form accurately, describing AI assistance, verification and personal contributions.",
    "Review the final charts, tables and generated files to ensure that the evidence is readable and consistent.",
    "Capture any required screenshots of the project structure, scripts and outputs.",
    "Confirm that all conclusions distinguish synthetic academic results from real company performance.",
]

for item in remaining:
    doc.add_paragraph(item, style="List Bullet")

doc.add_heading("Important Reporting Note", level=2)
doc.add_paragraph(
    "The chronological holdout and rolling-origin validation are separate "
    "evaluation procedures and must be presented separately in the final report. "
    "The four-week forecast generated from data ending 15 June 2026 covers "
    "22 June to 13 July 2026. These forecast dates are historical relative to "
    "November 2026 and must not be presented as current operational forecasts."
)

doc.save(path)
print(f"SUCCESS: Updated existing proposal plan: {path}")
print(f"Paragraphs: {len(doc.paragraphs)}")
print(f"Tables: {len(doc.tables)}")
print(f"File size: {path.stat().st_size:,} bytes")
