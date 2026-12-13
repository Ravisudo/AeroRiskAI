# AeroRiskAI — Air Quality Health-Risk Predictor

![Build Status](https://img.shields.io/badge/build-passing-brightgreen?style=for-the-badge&logo=github)
![Python Version](https://img.shields.io/badge/python-3.10%2B-blue?style=for-the-badge&logo=python)
![Framework](https://img.shields.io/badge/framework-Flask-black?style=for-the-badge&logo=flask)
![Deep Learning](https://img.shields.io/badge/DL-PyTorch-orange?style=for-the-badge&logo=pytorch)
![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)

A fully self-contained, enterprise-grade machine learning and deep learning platform to predict air quality health risks across major Indian urban centers (**Jaipur, Delhi, Mumbai, Chennai**). 

The platform integrates real-time and historical CPCB environmental telemetry, seasonal stubble-burning indicators, media sentiment analysis, and a custom **Scratch Logistic Regression** classifier to deliver 24-to-72-hour early health advisories.

---

## 🌟 Key Features & Production Enhancements

1. **Hero Visual Anchor & Interactive Telemetry**: Animated atmospheric particle canvas background, live mini AQI gauge monitor, and scroll-triggered stat counter animations.
2. **Interactive India City Map**: Clickable vector map with real-time station risk pins (Delhi, Jaipur, Mumbai, Chennai) synchronized with prediction parameters.
3. **Multi-City Telemetry & Seasonality**: Synthesizes 18 months (~2,160 observations) of CPCB data covering PM₂.₅, PM₁₀, NO₂, SO₂, O₃, CO, temperature, humidity, and wind speed.
4. **Scratch Logistic Regression (NumPy)**: Built from first principles using matrix calculus, vectorised sigmoid functions, binary cross-entropy loss, and gradient descent optimization (ROC-AUC: **0.9605**).
5. **Deep Learning Sequence Forecaster**: 2-layer LSTM sequence model processing 7-day historical windows to predict 3-day future AQI values.
6. **Cost-Matrix Health Optimization**: Evaluates health emergency cost asymmetries ($FN = \$1,000$ vs $FP = \$100$) to calculate the cost-optimal decision threshold $\tau^* = 0.06$, achieving **95.51% Recall** on high-risk days.
7. **Empirical Case Study Walkthrough**: Interactive November Stubble Crisis narrative and Chart.js dual-axis comparison chart.
8. **Model Comparison Table**: Benchmarks Scratch LogReg vs Sklearn LogReg vs PyTorch LSTM vs Random Forest.
9. **OpenPyXL Excel Deliverable (`aqi_dashboard.xlsx`)**: Multi-tab formatted Excel report featuring raw data tables, monthly city pivot summaries, odds ratio tables, and daily advisory audit logs.
10. **Power BI Blueprint (`powerbi_setup_guide.md`)**: Multi-page BI schema and DAX measure definitions (`Avg_AQI`, `7Day_Moving_Avg_AQI`, `Stubble_Impact_Ratio`).

---

## 📂 Repository Structure

```
air-quality-risk-predictor/
├── app.py                            # Flask application entrypoint & REST API
├── config.py                         # Application configuration & paths
├── requirements.txt                  # Python dependencies
├── README.md                         # Project documentation with Shields.io badges
├── templates/
│   ├── base.html                     # Main layout template with Lucide icons
│   ├── home.html                     # Hero visual, case study, comparison table, limitations
│   └── dashboard.html                # Interactive India Map, Live Predictor & Chart.js trends
├── static/
│   ├── css/style.css                 # Single cyan accent, semantic status colors, dark theme
│   └── js/charts.js                  # Particle canvas, count-up observer, skeleton loader & map sync
├── data/
│   ├── raw/cpcb_raw_multicity.csv    # Raw CPCB multi-city records
│   └── processed/cpcb_processed.csv # Processed dataset with lags & NLP sentiment
├── notebooks/
│   ├── 01_data_collection.ipynb     # CPCB API data collection & backfill
│   ├── 02_eda.ipynb                  # Multi-city exploratory data analysis
│   ├── 03_feature_engineering.ipynb  # Lags, rolling means, seasonal flags
│   ├── 04_logistic_regression_scratch.ipynb # Scratch Logistic Regression (NumPy GD)
│   ├── 05_sklearn_models.ipynb       # Sklearn classifiers benchmarking
│   ├── 06_lstm_forecast.ipynb        # LSTM deep learning time-series forecaster
│   ├── 07_news_sentiment_nlp.ipynb   # NLP news sentiment analysis
│   └── 08_evaluation_cost_matrix.ipynb # Cost matrix optimization & odds ratios
├── src/
│   ├── fetch_cpcb.py                 # Multi-city data synthesizer
│   ├── preprocess.py                 # Feature engineering & lag pipeline
│   ├── train_logreg.py               # Scratch & Sklearn model training
│   ├── train_lstm.py                 # Sequence forecaster training script
│   ├── nlp_sentiment.py              # NLP sentiment scoring module
│   ├── export_excel.py               # OpenPyXL Excel deliverable generator
│   └── predict.py                    # Inference engine loaded by Flask
├── models/
│   ├── logreg_scratch.pkl            # Scratch model weights & scaler
│   ├── sklearn_model.pkl             # Sklearn benchmark model
│   └── lstm_forecaster.pt            # Sequence forecaster model
├── excel/
│   └── aqi_dashboard.xlsx            # Generated OpenPyXL Excel deliverable
└── powerbi/
    └── powerbi_setup_guide.md        # Power BI setup documentation & DAX measures
```

---

## 🚀 Quick Start Guide

```bash
# Clone repository
git clone https://github.com/Ravisudo/AeroRiskAI.git
cd AeroRiskAI

# Install dependencies
pip install -r requirements.txt

# Run complete training and deliverable pipeline
python src/fetch_cpcb.py
python src/preprocess.py
python src/train_logreg.py
python src/train_lstm.py
python src/export_excel.py

# Launch Flask Web Application
python app.py
```
Open your browser to `http://127.0.0.1:5000` to interact with the application!
---

## 👤 Author & Connect

**Ravi Kumar** — AI / ML Engineer & Data Analyst  
- **GitHub:** [@Ravisudo](https://github.com/Ravisudo)
- **LinkedIn:** [linkedin.com/in/ravi-kumar-1217b8321](https://www.linkedin.com/in/ravi-kumar-1217b8321/)
- **Email:** raviyadav96440@gmail.com
