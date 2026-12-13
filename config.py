import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, 'data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')

RAW_DATA_PATH = os.path.join(RAW_DATA_DIR, 'cpcb_raw_multicity.csv')
PROCESSED_DATA_PATH = os.path.join(PROCESSED_DATA_DIR, 'cpcb_processed.csv')
DAILY_LOG_PATH = os.path.join(PROCESSED_DATA_DIR, 'daily_advisory_log.csv')

MODELS_DIR = os.path.join(BASE_DIR, 'models')
SCRATCH_MODEL_PATH = os.path.join(MODELS_DIR, 'logreg_scratch.pkl')
SKLEARN_MODEL_PATH = os.path.join(MODELS_DIR, 'sklearn_model.pkl')
LSTM_MODEL_PATH = os.path.join(MODELS_DIR, 'lstm_forecaster.pt')
SCALER_PATH = os.path.join(MODELS_DIR, 'feature_scaler.pkl')

EXCEL_DIR = os.path.join(BASE_DIR, 'excel')
EXCEL_OUTPUT_PATH = os.path.join(EXCEL_DIR, 'aqi_dashboard.xlsx')

POWERBI_DIR = os.path.join(BASE_DIR, 'powerbi')
POWERBI_PBIX_PATH = os.path.join(POWERBI_DIR, 'aqi_dashboard.pbix')

CITIES = [
    'Delhi', 'Lucknow', 'Kanpur',
    'Mumbai', 'Jaipur', 'Ahmedabad',
    'Chennai', 'Bengaluru', 'Hyderabad',
    'Kolkata', 'Patna'
]

REGIONAL_CITIES = {
    'North India': [
        {'city': 'Delhi', 'state': 'NCR', 'station': 'Anand Vihar', 'lat': 28.6139, 'lon': 77.2090},
        {'city': 'Lucknow', 'state': 'Uttar Pradesh', 'station': 'Talkatora', 'lat': 26.8467, 'lon': 80.9462},
        {'city': 'Kanpur', 'state': 'Uttar Pradesh', 'station': 'Nehru Nagar', 'lat': 26.4499, 'lon': 80.3319}
    ],
    'West India': [
        {'city': 'Mumbai', 'state': 'Maharashtra', 'station': 'Bandra Kurla', 'lat': 19.0760, 'lon': 72.8777},
        {'city': 'Jaipur', 'state': 'Rajasthan', 'station': 'Adarsh Nagar', 'lat': 26.9124, 'lon': 75.7873},
        {'city': 'Ahmedabad', 'state': 'Gujarat', 'station': 'Maninagar', 'lat': 23.0225, 'lon': 72.5714}
    ],
    'South India': [
        {'city': 'Chennai', 'state': 'Tamil Nadu', 'station': 'Velachery', 'lat': 13.0827, 'lon': 80.2707},
        {'city': 'Bengaluru', 'state': 'Karnataka', 'station': 'BTM Layout', 'lat': 12.9716, 'lon': 77.5946},
        {'city': 'Hyderabad', 'state': 'Telangana', 'station': 'Sanathnagar', 'lat': 17.3850, 'lon': 78.4867}
    ],
    'East India': [
        {'city': 'Kolkata', 'state': 'West Bengal', 'station': 'Jadavpur', 'lat': 22.5726, 'lon': 88.3639},
        {'city': 'Patna', 'state': 'Bihar', 'station': 'DRM Office', 'lat': 25.5941, 'lon': 85.1376}
    ]
}

# Thresholds for AQI categories (Indian CPCB standard)
AQI_BANDS = {
    'Good': (0, 50),
    'Satisfactory': (51, 100),
    'Moderate': (101, 200),
    'Poor': (201, 300),
    'Very Poor': (301, 400),
    'Severe': (401, 500)
}

# Binary classification target threshold: AQI > 200 is Unhealthy/High Risk
UNHEALTHY_THRESHOLD = 200

# Cost matrix weighting
COST_FALSE_NEGATIVE = 1000.0  # Missed high health risk warning
COST_FALSE_POSITIVE = 100.0   # Unnecessary advisory/alert cost
