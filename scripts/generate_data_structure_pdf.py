"""
Generate ALDBMS Data Structure PDF (NDVI, Climate, Classification Output).

Run: python scripts/generate_data_structure_pdf.py
Output: docs/reports/ALDBMS_Data_Structure.pdf
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

REPORT_DIR = PROJECT_ROOT / "docs" / "reports"
OUTPUT_PDF = REPORT_DIR / "ALDBMS_Data_Structure.pdf"

COLOR_PRIMARY = "#1e5631"
COLOR_TABLE_HEADER = "#1e5631"
COLOR_TABLE_ALT = "#f4f9f5"
COLOR_MUTED = "#666666"


def build_data_structure_pdf() -> Path:
    """Build and save the data structure PDF."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm, mm
    from reportlab.platypus import (
        HRFlowable,
        PageBreak,
        Paragraph,
        Preformatted,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report_date = datetime.now().strftime("%B %d, %Y")

    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="ALDBMS Data Structure",
        author="NIAI NETSOL Institute of Artificial Intelligence",
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="CoverTitle",
        parent=styles["Title"],
        fontSize=20,
        leading=26,
        textColor=colors.HexColor(COLOR_PRIMARY),
        alignment=TA_CENTER,
        spaceAfter=10,
    ))
    styles.add(ParagraphStyle(
        name="CoverSubtitle",
        parent=styles["Normal"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#2c3e50"),
        alignment=TA_CENTER,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading1"],
        fontSize=13,
        leading=17,
        textColor=colors.white,
        backColor=colors.HexColor(COLOR_PRIMARY),
        spaceBefore=14,
        spaceAfter=8,
        leftIndent=6,
        borderPadding=(5, 5, 5, 5),
    ))
    styles.add(ParagraphStyle(
        name="SubHeading",
        parent=styles["Heading2"],
        fontSize=10.5,
        leading=13,
        textColor=colors.HexColor(COLOR_PRIMARY),
        spaceBefore=8,
        spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="Body",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13,
        alignment=TA_JUSTIFY,
        spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="BulletItem",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=12,
        leftIndent=12,
        spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        name="CodeBlock",
        parent=styles["Code"],
        fontSize=8,
        leading=10,
        leftIndent=8,
        backColor=colors.HexColor("#f5f5f5"),
        borderPadding=6,
    ))
    styles.add(ParagraphStyle(
        name="FooterNote",
        parent=styles["Normal"],
        fontSize=8,
        textColor=colors.HexColor(COLOR_MUTED),
        alignment=TA_CENTER,
    ))

    story: list = []

    def section(title: str) -> None:
        story.append(Paragraph(title, styles["SectionHeading"]))

    def sub(title: str) -> None:
        story.append(Paragraph(title, styles["SubHeading"]))

    def body(text: str) -> None:
        story.append(Paragraph(text, styles["Body"]))

    def bullet(text: str) -> None:
        story.append(Paragraph(f"&bull; {text}", styles["BulletItem"]))

    def code(text: str) -> None:
        story.append(Preformatted(text, styles["CodeBlock"]))
        story.append(Spacer(1, 4))

    def schema_table(headers: list, rows: list, col_widths: list) -> None:
        data = [headers] + rows
        t = Table(data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(COLOR_TABLE_HEADER)),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(COLOR_TABLE_ALT)]),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(t)
        story.append(Spacer(1, 6))

    # ── COVER ──
    story.append(Spacer(1, 2.5 * cm))
    story.append(Paragraph("ALDBMS Data Structure Reference", styles["CoverTitle"]))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "NDVI &bull; Climate &bull; Classification Output",
        styles["CoverSubtitle"],
    ))
    story.append(Spacer(1, 10 * mm))
    story.append(HRFlowable(width="55%", thickness=2, color=colors.HexColor("#27ae60"), hAlign="CENTER"))
    story.append(Spacer(1, 10 * mm))

    meta = [
        ["System", "AI-Based Land Degradation & Biodiversity Monitoring System"],
        ["Document Type", "Data Structure & Schema Reference"],
        ["Region", "Punjab, Pakistan (27.7°–34.2°N, 69.3°–75.4°E)"],
        ["SDG Alignment", "Goal 15 — Life on Land"],
        ["Version", "1.0"],
        ["Date", report_date],
    ]
    mt = Table(meta, colWidths=[4.2 * cm, 10.8 * cm])
    mt.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor(COLOR_PRIMARY)),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(mt)
    story.append(PageBreak())

    # ── 1. OVERVIEW ──
    section("1. Data Architecture Overview")
    body(
        "ALDBMS organises environmental intelligence into three primary data domains: "
        "<b>NDVI (vegetation)</b>, <b>Climate</b>, and <b>Classification Output</b>. "
        "Raw time-series data is stored in CSV sample files under data/samples/. "
        "Derived features feed the machine learning classifier. API responses expose "
        "classification results in a standard JSON envelope."
    )
    sub("1.1 Data Domains")
    schema_table(
        ["Domain", "Primary Source", "Storage File", "Update Frequency"],
        [
            ["NDVI", "Sentinel-2 / Agro API", "ndvi_timeseries.csv", "Monthly"],
            ["Climate", "OpenWeatherMap / ERA5", "climate_records.csv", "Monthly"],
            ["Land Records", "Merged NDVI + Climate + ML", "land_records.csv", "Per observation"],
            ["Classification", "Random Forest / XGBoost", "API response (JSON)", "On demand"],
        ],
        [2.8 * cm, 3.5 * cm, 4.2 * cm, 3.5 * cm],
    )

    sub("1.2 Supported Districts")
    body(
        "Lahore, Faisalabad, Multan, Rawalpindi, Gujranwala — 100 records per district "
        "(500 total land records)."
    )

    sub("1.3 Data Flow")
    code(
        "Satellite/Agro API  -->  ndvi_timeseries.csv  --+\n"
        "OpenWeatherMap API   -->  climate_records.csv  --+--> land_records.csv\n"
        "                                                      |\n"
        "Feature Engineering (12 features)  <----------------+\n"
        "         |\n"
        "Random Forest Classifier  -->  Classification Output (JSON)\n"
        "MLPRegressor Forecaster   -->  6-Month Forecast Output (JSON)"
    )

    # ── 2. NDVI ──
    section("2. NDVI Data Structure")
    sub("2.1 Definition")
    body(
        "Normalized Difference Vegetation Index (NDVI) measures vegetation health from "
        "satellite reflectance. Valid range: <b>0.0 to 1.0</b> (ALDBMS clips to 0.1–0.9 in time series)."
    )
    body(
        "<b>Formula:</b> NDVI = (NIR − RED) / (NIR + RED) &nbsp;|&nbsp; "
        "Sentinel-2 bands: NIR = B8, RED = B4"
    )

    sub("2.2 NDVI Time Series Schema — ndvi_timeseries.csv")
    schema_table(
        ["Field", "Type", "Required", "Description", "Example"],
        [
            ["district", "string", "Yes", "Punjab district name", "Lahore"],
            ["date", "date (YYYY-MM-DD)", "Yes", "Monthly observation date", "2024-06-10"],
            ["ndvi", "float", "Yes", "NDVI value [0, 1]", "0.5510"],
            ["latitude", "float", "Yes", "District centre latitude (WGS84)", "31.5204"],
            ["longitude", "float", "Yes", "District centre longitude (WGS84)", "74.3587"],
        ],
        [2.2 * cm, 2.5 * cm, 1.5 * cm, 5.5 * cm, 2.3 * cm],
    )
    body("Records: 120 rows (24 months × 5 districts). Coordinate system: EPSG:4326 (WGS84).")

    sub("2.3 NDVI Classification Thresholds")
    schema_table(
        ["Land Status", "NDVI Range", "Dashboard Colour", "Risk Level"],
        [
            ["healthy", "NDVI ≥ 0.55", "Green (#2ECC71)", "low"],
            ["at_risk", "0.35 ≤ NDVI < 0.55", "Orange (#F39C12)", "medium"],
            ["degraded", "NDVI < 0.35", "Red (#E74C3C)", "high"],
        ],
        [2.5 * cm, 3.5 * cm, 3.5 * cm, 3.5 * cm],
    )

    sub("2.4 Derived NDVI Features (Feature Engineering)")
    schema_table(
        ["Feature", "Type", "Range", "Formula / Source"],
        [
            ["ndvi_value", "float", "0–1", "Point-in-time NDVI at observation"],
            ["seasonal_ndvi", "float", "0–1", "District mean NDVI from time series"],
            ["ndvi_trend", "float", "−1 to 1", "ndvi_value − seasonal_ndvi"],
            ["ndvi_volatility", "float", "0–1", "District NDVI standard deviation"],
            ["ndvi_category", "int", "0, 1, 2", "Viz only: 0=Degraded, 1=At Risk, 2=Healthy"],
        ],
        [2.8 * cm, 1.5 * cm, 2 * cm, 7.7 * cm],
    )
    body(
        "<b>Important:</b> ndvi_category is excluded from ML training to prevent target leakage."
    )

    story.append(PageBreak())

    # ── 3. CLIMATE ──
    section("3. Climate Data Structure")
    sub("3.1 Climate Records Schema — climate_records.csv")
    schema_table(
        ["Field", "Type", "Required", "Unit", "Description", "Example"],
        [
            ["district", "string", "Yes", "—", "Punjab district name", "Lahore"],
            ["latitude", "float", "Yes", "degrees", "WGS84 latitude", "31.5204"],
            ["longitude", "float", "Yes", "degrees", "WGS84 longitude", "74.3587"],
            ["date", "date", "Yes", "YYYY-MM-DD", "Monthly observation", "2024-06-10"],
            ["temperature", "float", "Yes", "°C", "Mean monthly temperature", "35.54"],
            ["rainfall", "float", "Yes", "mm", "Monthly rainfall total", "0.00"],
            ["humidity", "float", "Yes", "%", "Relative humidity", "58.75"],
        ],
        [2 * cm, 1.8 * cm, 1.2 * cm, 1.2 * cm, 4.5 * cm, 2.3 * cm],
    )
    body("Records: 120 rows (24 months × 5 districts). Source: OpenWeatherMap API with synthetic fallback.")

    sub("3.2 Aggregated Climate Features (Land Records)")
    schema_table(
        ["Feature", "Type", "Unit", "Description"],
        [
            ["avg_temperature", "float", "°C", "District mean temperature (24-month aggregate)"],
            ["avg_rainfall", "float", "mm", "District mean monthly rainfall"],
            ["avg_humidity", "float", "%", "District mean relative humidity"],
        ],
        [3 * cm, 1.8 * cm, 1.5 * cm, 7.7 * cm],
    )

    sub("3.3 Derived Climate Indices")
    schema_table(
        ["Index", "Type", "Range", "Formula (Summary)"],
        [
            ["drought_index", "float", "0–1", "0.45×rain_deficit + 0.40×veg_stress + 0.15×heat_stress"],
            ["soil_moisture_index", "float", "0–1", "0.5×rain + 0.3×humidity + 0.2×(1−temp_penalty)"],
            ["risk_score", "float", "0–1", "0.35×low_ndvi + 0.30×drought + 0.20×trend + 0.15×humidity_stress"],
        ],
        [3 * cm, 1.5 * cm, 1.5 * cm, 8 * cm],
    )
    body(
        "risk_score is computed independently of land_status — it is predictive, not deterministic."
    )

    # ── 4. LAND RECORDS ──
    section("4. Land Records Schema — land_records.csv")
    body(
        "Master observation table merging geolocation, NDVI, climate aggregates, "
        "derived features, and ground-truth labels for training and dashboard display."
    )
    schema_table(
        ["Field", "Type", "Nullable", "Description"],
        [
            ["latitude", "float", "No", "Parcel latitude (WGS84, Punjab bounds)"],
            ["longitude", "float", "No", "Parcel longitude (WGS84)"],
            ["district", "string", "No", "One of 5 Punjab districts"],
            ["ndvi_value", "float", "No", "Point NDVI [0, 1]"],
            ["land_status", "enum", "No", "Target label: healthy | at_risk | degraded"],
            ["risk_score", "float", "No", "Environmental risk index [0, 1]"],
            ["ndvi_category", "int", "No", "Visualization bin (0/1/2) — NOT used in training"],
            ["avg_temperature", "float", "No", "District climate aggregate (°C)"],
            ["avg_rainfall", "float", "No", "District climate aggregate (mm)"],
            ["avg_humidity", "float", "No", "District climate aggregate (%)"],
            ["seasonal_ndvi", "float", "No", "District mean NDVI"],
            ["ndvi_trend", "float", "No", "NDVI deviation from seasonal mean"],
            ["ndvi_volatility", "float", "No", "District NDVI standard deviation"],
            ["drought_index", "float", "No", "Composite drought stress [0, 1]"],
            ["recorded_at", "datetime", "No", "ISO 8601 observation timestamp"],
        ],
        [3 * cm, 1.8 * cm, 1.5 * cm, 8.7 * cm],
    )
    body("Total records: 500. Class distribution: ~66% healthy, ~24% at_risk, ~10% degraded.")

    story.append(PageBreak())

    # ── 5. ML INPUT ──
    section("5. Classification Input Features (ML Model)")
    body(
        "The production classifier (Random Forest) consumes 12 numeric features. "
        "Saved in feature_columns.pkl after training."
    )
    schema_table(
        ["#", "Feature", "Type", "Source", "Used in Training"],
        [
            ["1", "ndvi_value", "float", "Satellite / Agro API", "Yes"],
            ["2", "latitude", "float", "User input / GPS", "Yes"],
            ["3", "longitude", "float", "User input / GPS", "Yes"],
            ["4", "district_encoded", "int", "LabelEncoder(district)", "Yes"],
            ["5", "seasonal_ndvi", "float", "ndvi_timeseries.csv aggregate", "Yes"],
            ["6", "avg_temperature", "float", "climate_records.csv aggregate", "Yes"],
            ["7", "avg_rainfall", "float", "climate_records.csv aggregate", "Yes"],
            ["8", "avg_humidity", "float", "climate_records.csv aggregate", "Yes"],
            ["9", "drought_index", "float", "Computed from climate + NDVI", "Yes"],
            ["10", "ndvi_trend", "float", "ndvi_value − seasonal_ndvi", "Yes"],
            ["11", "ndvi_volatility", "float", "District NDVI std dev", "Yes"],
            ["12", "risk_score", "float", "Environmental risk index", "Yes"],
            ["—", "ndvi_category", "int", "NDVI bin for viz", "No (leakage)"],
            ["—", "land_status", "enum", "Target label", "No (target)"],
        ],
        [0.8 * cm, 2.8 * cm, 1.5 * cm, 5.5 * cm, 2.4 * cm],
    )

    sub("5.1 Target Variable")
    schema_table(
        ["Field", "Type", "Values", "Encoding"],
        [
            ["land_status", "categorical", "healthy, at_risk, degraded", "LabelEncoder → 0, 1, 2"],
        ],
        [3 * cm, 2.5 * cm, 4.5 * cm, 4 * cm],
    )

    # ── 6. CLASSIFICATION OUTPUT ──
    section("6. Classification Output Structure")
    sub("6.1 API Request — POST /api/v1/analyze")
    schema_table(
        ["Field", "Type", "Required", "Constraints", "Description"],
        [
            ["latitude", "float", "Yes", "27.7 – 34.2", "Punjab latitude (WGS84)"],
            ["longitude", "float", "Yes", "69.3 – 75.4", "Punjab longitude (WGS84)"],
            ["date", "string", "No", "YYYY-MM-DD", "Analysis date"],
            ["district", "string", "No", "5 districts", "District name hint"],
        ],
        [2.5 * cm, 1.5 * cm, 1.5 * cm, 2.5 * cm, 5 * cm],
    )

    sub("6.2 API Response — Classification Result")
    code(
        '{\n'
        '  "success": true,\n'
        '  "data": {\n'
        '    "latitude": 31.5204,\n'
        '    "longitude": 74.3587,\n'
        '    "ndvi": 0.6751,\n'
        '    "land_status": "healthy",\n'
        '    "confidence": 0.9706,\n'
        '    "risk_score": 0.3526,\n'
        '    "probabilities": {\n'
        '      "healthy": 0.9706,\n'
        '      "at_risk": 0.0200,\n'
        '      "degraded": 0.0094\n'
        '    },\n'
        '    "district": "Lahore",\n'
        '    "analyzed_at": "2026-05-26"\n'
        '  },\n'
        '  "message": "Land classified as \'healthy\' with 97% confidence",\n'
        '  "timestamp": "2026-05-26T12:00:00Z"\n'
        '}'
    )

    sub("6.3 Classification Output Fields")
    schema_table(
        ["Field", "Type", "Range", "Description"],
        [
            ["ndvi", "float", "0–1", "Retrieved NDVI at analysis point"],
            ["land_status", "enum", "3 values", "Predicted class: healthy | at_risk | degraded"],
            ["confidence", "float", "0–1", "Max class probability from classifier"],
            ["risk_score", "float", "0–1", "Environmental risk index (not label-derived)"],
            ["probabilities", "object", "sum=1", "Per-class probability map"],
            ["probabilities.healthy", "float", "0–1", "P(healthy)"],
            ["probabilities.at_risk", "float", "0–1", "P(at_risk)"],
            ["probabilities.degraded", "float", "0–1", "P(degraded)"],
        ],
        [3.2 * cm, 1.8 * cm, 2 * cm, 7 * cm],
    )

    sub("6.4 Model Internal Output (LandClassifier.predict)")
    schema_table(
        ["Field", "Type", "Description"],
        [
            ["land_status", "string", "Inverse-transformed label from LabelEncoder"],
            ["confidence", "float", "Maximum softmax/probability score"],
            ["probabilities", "dict[str, float]", "Class name → probability mapping"],
        ],
        [3.5 * cm, 2.5 * cm, 8 * cm],
    )

    story.append(PageBreak())

    # ── 7. FORECAST OUTPUT ──
    section("7. Forecast Output Structure")
    sub("7.1 Forecast Response — GET /api/v1/forecast")
    schema_table(
        ["Field", "Type", "Description"],
        [
            ["forecast_months", "int", "Prediction horizon (default: 6)"],
            ["trend", "enum", "declining | stable | improving"],
            ["degradation_risk", "float", "1 − mean(predicted NDVI), range 0–1"],
            ["model_type", "string", "MLPRegressor or LinearRegression fallback"],
            ["predictions", "array", "List of monthly forecast objects"],
        ],
        [3.5 * cm, 2.5 * cm, 8 * cm],
    )

    sub("7.2 Forecast Point Object (predictions[])")
    schema_table(
        ["Field", "Type", "Range", "Description"],
        [
            ["date", "string", "YYYY-MM-DD", "Forecast month (1st of month)"],
            ["ndvi", "float", "0.15–0.80", "Predicted NDVI value"],
            ["lower_bound", "float", "ndvi − 0.05", "Confidence band lower limit"],
            ["upper_bound", "float", "ndvi + 0.05", "Confidence band upper limit"],
            ["risk_level", "enum", "low/medium/high", "Derived from NDVI thresholds"],
            ["label", "string", "Healthy/At Risk/Degraded", "Human-readable status"],
            ["land_status", "string", "healthy/at_risk/degraded", "API-compatible label"],
        ],
        [2.5 * cm, 1.8 * cm, 2.5 * cm, 6.2 * cm],
    )

    # ── 8. ENUMS ──
    section("8. Enumerations & Constants")
    schema_table(
        ["Constant", "Value", "Usage"],
        [
            ["NDVI_HEALTHY_MIN", "0.55", "Healthy classification threshold"],
            ["NDVI_AT_RISK_MIN", "0.35", "At Risk lower bound"],
            ["NOISE_STD_NDVI", "0.03", "Synthetic data Gaussian noise σ"],
            ["LABEL_NOISE_RATE", "3–7%", "Adjacent-class label flipping"],
            ["CONFIDENCE_MARGIN", "±0.05", "Forecast NDVI confidence band"],
            ["SEQUENCE_LENGTH", "12 months", "Forecaster input window"],
            ["FORECAST_HORIZON", "6 months", "Forecaster output horizon"],
            ["PUNJAB_LAT", "27.7 – 34.2", "Valid latitude bounds"],
            ["PUNJAB_LON", "69.3 – 75.4", "Valid longitude bounds"],
        ],
        [3.5 * cm, 2.5 * cm, 8 * cm],
    )

    # ── 9. FILE REFERENCE ──
    section("9. File & Artifact Reference")
    schema_table(
        ["Path", "Format", "Purpose"],
        [
            ["data/samples/ndvi_timeseries.csv", "CSV", "Monthly NDVI by district"],
            ["data/samples/climate_records.csv", "CSV", "Monthly climate by district"],
            ["data/samples/land_records.csv", "CSV", "Master labelled observations"],
            ["data/samples/training_features.csv", "CSV", "Training export (same as land_records)"],
            ["src/models/saved_models/best_classifier.pkl", "joblib", "Production classifier"],
            ["src/models/saved_models/feature_columns.pkl", "joblib", "12 ML input feature names"],
            ["src/models/saved_models/label_encoder.pkl", "joblib", "land_status encoding map"],
            ["src/models/saved_models/sklearn_forecaster.pkl", "joblib", "NDVI forecaster model"],
            ["src/api/models/schemas.py", "Python", "Pydantic request/response schemas"],
        ],
        [5.5 * cm, 1.5 * cm, 7 * cm],
    )

    story.append(Spacer(1, 1 * cm))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cccccc")))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        f"Document generated {report_date} | ALDBMS Data Structure v1.0 | "
        "NIAI NETSOL Institute of Artificial Intelligence",
        styles["FooterNote"],
    ))

    def _footer(canvas, doc_obj):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor(COLOR_MUTED))
        canvas.drawString(1.8 * cm, 1.1 * cm, "ALDBMS Data Structure Reference — NDVI, Climate, Classification")
        canvas.drawRightString(A4[0] - 1.8 * cm, 1.1 * cm, f"Page {doc_obj.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return OUTPUT_PDF


if __name__ == "__main__":
    path = build_data_structure_pdf()
    print(f"Data structure report saved: {path}")
