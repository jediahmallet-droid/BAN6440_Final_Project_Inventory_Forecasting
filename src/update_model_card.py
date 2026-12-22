from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

path = Path("model_card/model_card.docx")
if not path.exists():
    raise FileNotFoundError(f"Could not find {path}")

doc = Document(path)

# Clear existing content while retaining the document's section settings.
body = doc._element.body
for child in list(body):
    if child.tag != qn("w:sectPr"):
        body.remove(child)

# Simple document formatting.
section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)

styles = doc.styles
styles["Normal"].font.name = "Arial"
styles["Normal"].font.size = Pt(9)
styles["Normal"].paragraph_format.space_after = Pt(4)

for style_name in ["Heading 1", "Heading 2"]:
    styles[style_name].font.name = "Arial"

styles["Heading 1"].font.size = Pt(12)
styles["Heading 2"].font.size = Pt(10)

def shade_cell(cell, fill="D9E2F3"):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)

def add_table(headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = str(header)
        shade_cell(cell)
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.name = "Arial"
            run.font.size = Pt(8)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            for paragraph in cells[i].paragraphs:
                for run in paragraph.runs:
                    run.font.name = "Arial"
                    run.font.size = Pt(8)
    doc.add_paragraph()
    return table

def heading(text, level=1):
    doc.add_heading(text, level=level)

def paragraph(text):
    doc.add_paragraph(text)

# Title
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("Model Card: Roofing Product Demand Forecast Prototype")
run.bold = True
run.font.name = "Arial"
run.font.size = Pt(15)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = subtitle.add_run(
    "Version 1.0 | Academic prototype | Synthetic illustrative data | "
    "Raincoat Roofing Systems Ltd."
)
r.italic = True
r.font.size = Pt(9)

heading("1. Intended Use")
paragraph(
    "The prototype estimates weekly demand for four roofing product groups "
    "to demonstrate how forecasting can support inventory and reorder planning. "
    "It is intended for academic demonstration and decision support only. "
    "Forecasts must not trigger automatic purchasing or replace planner judgement."
)

heading("2. Data Used")
paragraph(
    "The dataset contains 96 synthetic observations: 24 weekly records for "
    "each of four product groups, covering 5 January to 15 June 2026. The fields "
    "are week, product, units_sold, unit_price_GHS and "
    "supplier_lead_time_weeks. The forecasting models use the historical "
    "units_sold sequence for each product. The data is illustrative and is "
    "not verified company transaction data."
)

heading("3. Models Evaluated")
paragraph(
    "The prototype compares four forecasting approaches: a naive forecast "
    "(the latest observed value), moving averages, Holt's linear trend "
    "exponential smoothing, and damped Holt trend. The moving-average "
    "sensitivity tests use windows of 2, 3, 4 and 6 observations. Holt models "
    "use an additive trend without a seasonal component."
)

heading("4. Chronological Holdout Evaluation")
paragraph(
    "For each product, the first 20 observations were used for model fitting "
    "and the final four observations were held out for testing. MAE and RMSE "
    "were calculated from these four test observations. These results are "
    "reported separately from rolling-origin validation."
)

add_table(
    ["Model", "Overall MAE", "Overall RMSE"],
    [
        ["Naive last observation", "5.50", "6.14"],
        ["Three-week moving average", "13.96", "14.66"],
        ["Holt linear trend", "11.46", "11.75"],
    ]
)

paragraph(
    "The naive model achieved the lowest overall holdout MAE and RMSE among "
    "the three models in the original holdout comparison. It also achieved "
    "the lowest holdout MAE for each product."
)

add_table(
    ["Product", "Best holdout model by MAE", "MAE", "RMSE"],
    [
        ["Aluzinc Roofing Sheet", "Naive", "6.00", "6.86"],
        ["Corrugated Roofing Sheet", "Naive", "7.25", "8.65"],
        ["Longspan Roofing Sheet", "Naive", "7.25", "7.47"],
        ["Roofing Accessories", "Naive", "1.50", "1.58"],
    ]
)

heading("5. Rolling-Origin Validation")
paragraph(
    "A separate expanding-window evaluation used five training windows of "
    "12, 14, 16, 18 and 20 observations, each followed by a four-week forecast "
    "period. This tests performance across multiple forecast origins rather "
    "than relying only on the final four-week holdout."
)

add_table(
    ["Model", "Rolling-origin MAE", "Rolling-origin RMSE"],
    [
        ["Naive last observation", "14.83", "19.12"],
        ["Three-week moving average", "16.08", "18.47"],
        ["Holt linear trend", "18.78", "23.77"],
        ["Damped Holt trend", "17.69", "22.86"],
    ]
)

paragraph(
    "The naive model had the lowest average rolling-origin MAE, while the "
    "three-week moving average had the lowest average rolling-origin RMSE. "
    "The preferred model therefore depends on which error measure is prioritised."
)

add_table(
    ["Product", "Best rolling-origin model by MAE", "MAE", "RMSE"],
    [
        ["Aluzinc Roofing Sheet", "Naive", "8.90", "10.35"],
        ["Corrugated Roofing Sheet", "Three-week moving average", "33.88", "38.88"],
        ["Longspan Roofing Sheet", "Damped Holt", "7.05", "9.81"],
        ["Roofing Accessories", "Naive", "5.85", "6.99"],
    ]
)

heading("6. Sensitivity Analysis")
paragraph(
    "The final four-week holdout was also used to examine how forecast errors "
    "changed when moving-average windows and Holt trend settings were adjusted. "
    "A two-week moving average produced the lowest MAE among the tested moving "
    "average windows for all four products. Damped Holt performed better than "
    "undamped Holt for Aluzinc, Corrugated and Accessories, while undamped "
    "Holt performed better for Longspan."
)

add_table(
    ["Product", "MA window 2 MAE", "Holt MAE", "Damped Holt MAE"],
    [
        ["Aluzinc Roofing Sheet", "5.50", "7.47", "4.63"],
        ["Corrugated Roofing Sheet", "6.50", "29.34", "28.73"],
        ["Longspan Roofing Sheet", "9.75", "7.43", "9.85"],
        ["Roofing Accessories", "1.50", "1.61", "1.48"],
    ]
)

paragraph(
    "Sensitivity results are based on the same final four-week holdout and "
    "should not be treated as independent validation. They show that model "
    "settings can affect results, particularly for individual products."
)

heading("7. Data Quality")
paragraph(
    "The expanded data-quality checks were applied to the 96-row dataset. "
    "The checks covered missing values, duplicate records, invalid sales, "
    "prices and lead times, weekly date intervals, and potential IQR outliers."
)

add_table(
    ["Check", "Result"],
    [
        ["Missing cells", "0"],
        ["Duplicate full rows", "0"],
        ["Duplicate product-week records", "0"],
        ["Negative sales values", "0"],
        ["Non-positive prices", "0"],
        ["Invalid supplier lead times", "0"],
        ["Invalid weekly intervals", "0"],
        ["Potential IQR outliers", "1"],
    ]
)

paragraph(
    "One potential outlier was identified for Corrugated Roofing Sheet on "
    "4 May 2026: 220 units sold, above the calculated upper IQR boundary of "
    "160.25. It was retained rather than automatically removed because it "
    "could represent a genuine bulk order or an unusual demand event. "
    "The record should be checked against source records if real data becomes available."
)

heading("8. Limitations and Risks")
paragraph(
    "The dataset contains only 24 weeks per product and is synthetic. It does "
    "not include verified stock levels, stockouts, lost sales, promotions, "
    "weather, customer orders or supplier disruptions. The available history "
    "is insufficient to establish annual seasonality. The four-observation "
    "holdout is small, so individual error estimates are uncertain. "
    "Performance on this dataset does not demonstrate performance on actual "
    "company operations."
)

paragraph(
    "The four-week forecast file was generated using data ending 15 June 2026 "
    "and covers 22 June to 13 July 2026. These are historical forecast dates "
    "relative to November 2026, not current operational forecasts."
)

heading("9. Fairness, Privacy and Governance")
paragraph(
    "The prototype uses aggregate product-level demand and contains no "
    "personal customer information. Its main risks relate to forecast "
    "reliability, data quality and potential inventory decisions. Any future "
    "deployment should document data sources, access permissions, changes to "
    "the model and approval responsibilities."
)

heading("10. Monitoring, Human Oversight and Rollback")
paragraph(
    "If developed further, the system should monitor MAE, RMSE, forecast bias, "
    "data freshness, missing records and stockout outcomes. Results should be "
    "compared with a simple baseline at regular intervals. A planner should "
    "review forecasts alongside stock on hand, supplier lead times, minimum "
    "order quantities, budget and supplier constraints. If forecast errors "
    "exceed agreed limits or data quality deteriorates, users should revert "
    "to the baseline or a planner-approved manual process."
)

heading("11. Reproducibility and Evidence")
paragraph(
    "The project scripts generate the cleaned dataset, model metrics, "
    "per-product comparisons, rolling-origin results, sensitivity analysis, "
    "data-quality summaries and forecast outputs in the outputs folder. "
    "The results in this card describe the current synthetic dataset and "
    "should be regenerated after any changes to the data or code."
)

doc.save(path)
print(f"SUCCESS: Updated existing model card: {path}")
print(f"File size: {path.stat().st_size:,} bytes")
