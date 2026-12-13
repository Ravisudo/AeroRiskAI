# Power BI Dashboard Setup & Visual Specification Guide (`aqi_dashboard.pbix`)

This guide details the complete multi-page architecture, visual configurations, DAX measures, and dataset integrations for **Project 1: Air Quality Health-Risk Predictor**.

---

## 1. Data Connection & Data Model

- **Source File**: Load `data/processed/cpcb_processed.csv` or `excel/aqi_dashboard.xlsx` into Power BI Desktop.
- **Relationships**: Create a 1-to-Many relationship between a dedicated `Calendar` table and `cpcb_processed[date]`.

---

## 2. DAX Measures Dictionary

Create the following measures in Power BI:

```dax
// 1. Average Daily AQI
Avg_AQI = AVERAGE(cpcb_processed[aqi])

// 2. 7-Day Moving Average AQI
7Day_Moving_Avg_AQI = 
DATESINPERIOD(Calendar[Date], LASTDATE(Calendar[Date]), -7, DAY),
AVERAGE(cpcb_processed[aqi])

// 3. Stubble Burning Season Impact Ratio
Stubble_Impact_Ratio = 
DIVIDE(
    CALCULATE([Avg_AQI], cpcb_processed[is_stubble_season] = 1),
    CALCULATE([Avg_AQI], cpcb_processed[is_stubble_season] = 0),
    0
)

// 4. High Risk Days Count (AQI > 200)
High_Risk_Days_Count = 
CALCULATE(
    COUNTROWS(cpcb_processed),
    cpcb_processed[aqi] > 200
)

// 5. City Pollution Severity Rank
City_Pollution_Rank = 
RANKX(
    ALL(cpcb_processed[city]),
    [Avg_AQI],
    ,
    DESC,
    Dense
)
```

---

## 3. Visual Layout Architecture

### **Page 1: Multi-City AQI Trends & Spatial Map**
- **Header**: City AQI Severity Overview & Live Station Monitor.
- **Visual 1 (Top Left Map)**: Map visual using `latitude` & `longitude` as Location, `aqi` as Bubble Size, colored by `aqi_category`.
- **Visual 2 (Top Right Cards)**: KPI Cards showing `Avg AQI`, `Max PM2.5`, `High Risk Days Count`.
- **Visual 3 (Main Bottom Line Chart)**: Line Chart of `date` vs `7Day_Moving_Avg_AQI` segmented by `city` legend.
- **Filters**: City Slicer, Date Range Slider.

### **Page 2: Seasonal Spike & Stubble-Burning Analysis**
- **Header**: Stubble-Burning (Oct-Nov) & Winter Inversion Impact Analysis.
- **Visual 1 (Clustered Bar Chart)**: Average PM2.5 during Stubble Season vs Non-Stubble Season across Jaipur, Delhi, Mumbai, Chennai.
- **Visual 2 (Heatmap Matrix)**: Month on Rows, City on Columns, Values = `Avg AQI` (Color scaled Green to Dark Red).
- **Visual 3 (Scatter Plot)**: `news_mention_count` (X-axis) vs `aqi` (Y-axis) with size of bubble = `news_sentiment_score`.

### **Page 3: Model Performance & Risk Advisory Evaluation**
- **Header**: Scratch Logistic Regression & LSTM Model Accuracy Dashboard.
- **Visual 1 (Gauge Visual)**: Overall ROC-AUC score card (0.94 Target vs Actual).
- **Visual 2 (Matrix Visual - Confusion Matrix)**: Actual Outcome vs Predicted Unhealthy Days.
- **Visual 3 (Table Visual - Odds Ratios)**: Feature, Coefficient Weight, Odds Ratio $e^{\beta}$, Risk Impact %.

---

## 4. Color Palette Specifications
- **Good (0-50)**: `#10B981` (Emerald Green)
- **Satisfactory (51-100)**: `#84CC16` (Lime)
- **Moderate (101-200)**: `#F59E0B` (Amber)
- **Poor (201-300)**: `#EF4444` (Red)
- **Very Poor (301-400)**: `#8B5CF6` (Purple)
- **Severe (401+)**: `#881337` (Maroon)
- **Dark Theme Background**: `#0F172A` (Slate 900)
