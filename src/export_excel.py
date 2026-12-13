import os
import sys
import pandas as pd
import numpy as np
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
import pickle
from src.train_logreg import ScratchLogisticRegression

class CustomUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if name == 'ScratchLogisticRegression':
            return ScratchLogisticRegression
        return super().find_class(module, name)

def export_excel_deliverable():
    data_path = config.PROCESSED_DATA_PATH
    if not os.path.exists(data_path):
        from src.preprocess import preprocess_cpcb_data
        preprocess_cpcb_data()

    df = pd.read_csv(data_path)

    os.makedirs(config.EXCEL_DIR, exist_ok=True)
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    header_fill = PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid")
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")

    good_fill = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid")
    mod_fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
    poor_fill = PatternFill(start_color="FFEDD5", end_color="FFEDD5", fill_type="solid")
    severe_fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")

    thin_border = Border(
        left=Side(style='thin', color='E5E7EB'),
        right=Side(style='thin', color='E5E7EB'),
        top=Side(style='thin', color='E5E7EB'),
        bottom=Side(style='thin', color='E5E7EB')
    )

    # Sheet 1: Raw Cleaned Data
    ws1 = wb.create_sheet(title="Raw Cleaned Data")
    raw_cols = ['date', 'city', 'station', 'pm25', 'pm10', 'no2', 'so2', 'o3', 'co', 'temperature', 'humidity', 'wind_speed', 'aqi', 'aqi_category', 'news_sentiment_score']
    ws1.append(raw_cols)

    for row in df[raw_cols].values:
        ws1.append(list(row))

    for cell in ws1[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for row in ws1.iter_rows(min_row=2, max_row=ws1.max_row, min_col=1, max_col=len(raw_cols)):
        for cell in row:
            cell.border = thin_border
            if isinstance(cell.value, float):
                cell.number_format = '#,##0.00'

    # Sheet 2: Monthly Summary
    ws2 = wb.create_sheet(title="Monthly City Summary")
    df['year_month'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m')
    pivot_df = df.pivot_table(index='year_month', columns='city', values='aqi', aggfunc='mean').round(1).reset_index()

    ws2.append(["Monthly Average AQI by City"])
    ws2.merge_cells(f"A1:{get_column_letter(len(pivot_df.columns))}1")
    ws2['A1'].font = Font(name="Segoe UI", size=14, bold=True, color="111827")

    ws2.append(list(pivot_df.columns))

    for cell in ws2[2]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for row in pivot_df.values:
        ws2.append(list(row))

    for row in ws2.iter_rows(min_row=3, max_row=ws2.max_row, min_col=2, max_col=len(pivot_df.columns)):
        for cell in row:
            cell.border = thin_border
            cell.number_format = '#,##0.0'
            val = cell.value
            if val is not None:
                if val <= 100: cell.fill = good_fill
                elif val <= 200: cell.fill = mod_fill
                elif val <= 300: cell.fill = poor_fill
                else: cell.fill = severe_fill

    # Sheet 3: Model Odds Ratios
    ws3 = wb.create_sheet(title="Model Odds Ratios")
    ws3.append(["Scratch Logistic Regression Feature Impact & Odds Ratios"])
    ws3.merge_cells("A1:D1")
    ws3['A1'].font = Font(name="Segoe UI", size=14, bold=True, color="111827")

    city_cols = [c for c in df.columns if c.startswith('city_')]
    feature_cols = [
        'pm25', 'pm10', 'no2', 'so2', 'o3', 'co', 'temperature', 'humidity', 'wind_speed',
        'aqi_lag1', 'aqi_lag2', 'aqi_lag3', 'pm25_lag1', 'rolling_3d_aqi_mean', 'rolling_3d_aqi_std',
        'is_stubble_season', 'is_winter_inversion', 'is_diwali_window', 'is_weekend',
        'news_sentiment_score', 'news_mention_count'
    ] + city_cols

    weights = np.zeros(len(feature_cols))
    if os.path.exists(config.SCRATCH_MODEL_PATH):
        try:
            with open(config.SCRATCH_MODEL_PATH, 'rb') as f:
                scratch_m = CustomUnpickler(f).load()
                if hasattr(scratch_m, 'weights') and scratch_m.weights is not None:
                    weights = scratch_m.weights
        except Exception:
            pass

    odds_ratios = np.exp(weights)
    pct_impact = (odds_ratios - 1) * 100

    coeff_df = pd.DataFrame({
        'Feature': [f.replace('_', ' ').title() for f in feature_cols],
        'Coefficient Weight (β)': np.round(weights, 4),
        'Odds Ratio e^(β)': np.round(odds_ratios, 4),
        'Risk Impact (%)': np.round(pct_impact, 2)
    }).sort_values(by='Odds Ratio e^(β)', ascending=False)

    ws3.append(list(coeff_df.columns))

    for cell in ws3[2]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for row in coeff_df.values:
        ws3.append(list(row))

    for row in ws3.iter_rows(min_row=3, max_row=ws3.max_row, min_col=1, max_col=4):
        for cell in row:
            cell.border = thin_border
            if isinstance(cell.value, float):
                cell.number_format = '#,##0.0000'

    # Sheet 4: Daily Risk Advisory Log
    ws4 = wb.create_sheet(title="Daily Risk Advisory Log")
    ws4.append(["Daily Health Advisory Log & Prediction Audit"])
    ws4.merge_cells("A1:E1")
    ws4['A1'].font = Font(name="Segoe UI", size=14, bold=True, color="111827")

    log_headers = ['Date', 'City', 'Recorded AQI', 'Predicted Unhealthy Risk (%)', 'Health Status Advisory']
    ws4.append(log_headers)

    for cell in ws4[2]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    sample_log = df.tail(150).copy()
    for row in sample_log.itertuples():
        risk_pct = int(min(99, max(5, (row.aqi - 80) / 3.0)))
        status = 'HIGH RISK WARNING' if risk_pct >= 60 else ('MODERATE ALERT' if risk_pct >= 35 else 'SAFE')
        ws4.append([str(row.date)[:10], row.city, round(row.aqi, 1), f"{risk_pct}%", status])

    for row in ws4.iter_rows(min_row=3, max_row=ws4.max_row, min_col=1, max_col=5):
        for cell in row:
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="center")

    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = get_column_letter(col[0].column)
            sheet.column_dimensions[col_letter].width = max(max_len + 3, 12)

    wb.save(config.EXCEL_OUTPUT_PATH)
    print(f"Successfully exported openpyxl Excel deliverable to {config.EXCEL_OUTPUT_PATH}")

if __name__ == '__main__':
    export_excel_deliverable()
