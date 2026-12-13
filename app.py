import os
import sys
import pandas as pd
from flask import Flask, render_template, request, jsonify, send_file

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import config
from src.predict import AQIPredictionEngine

app = Flask(__name__)
prediction_engine = AQIPredictionEngine()

@app.route('/')
def home():
    """Project Overview, Methodology, Problem Statement, Tech Badges."""
    return render_template('home.html')

@app.route('/dashboard')
def dashboard():
    """Interactive Live Predictor & Chart.js Trends Page."""
    return render_template('dashboard.html')

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """
    REST Endpoint: Receives environmental/weather features in JSON,
    runs Scratch Logistic Regression & LSTM sequence forecasting,
    returns risk percentage, advisories, and top risk drivers.
    """
    try:
        data = request.get_json(force=True) or {}
        city = data.get('city', 'Delhi')
        pm25 = float(data.get('pm25', 145.0))
        pm10 = float(data.get('pm10', 260.0))
        no2 = float(data.get('no2', 48.0))
        so2 = float(data.get('so2', 16.0))
        co = float(data.get('co', 1.5))
        temp = float(data.get('temp', 24.0))
        humidity = float(data.get('humidity', 65.0))
        wind_speed = float(data.get('wind_speed', 9.0))
        is_stubble = int(data.get('is_stubble', 0))
        is_diwali = int(data.get('is_diwali', 0))

        result = prediction_engine.predict(
            city=city, pm25=pm25, pm10=pm10, no2=no2, so2=so2, co=co,
            temp=temp, humidity=humidity, wind_speed=wind_speed,
            is_stubble=is_stubble, is_diwali=is_diwali
        )

        return jsonify({'status': 'success', 'prediction': result})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/api/history/<city>')
def api_history(city):
    """Returns 30-day historical time-series for Chart.js visualization."""
    data_path = config.PROCESSED_DATA_PATH
    if not os.path.exists(data_path):
        from src.fetch_cpcb import generate_cpcb_data
        from src.preprocess import preprocess_cpcb_data
        generate_cpcb_data()
        preprocess_cpcb_data()

    df = pd.read_csv(data_path)
    city_df = df[df['city'].str.lower() == city.lower()].sort_values('date').tail(30)

    dates = city_df['date'].astype(str).tolist()
    aqi_values = city_df['aqi'].round(1).tolist()

    return jsonify({
        'city': city,
        'dates': dates,
        'aqi_values': aqi_values
    })

@app.route('/download/<file_type>')
def download_file(file_type):
    """Serves Excel workbook, Power BI dashboard template, or sample dataset."""
    if file_type == 'excel':
        file_path = config.EXCEL_OUTPUT_PATH
        if not os.path.exists(file_path):
            from src.export_excel import export_excel_deliverable
            export_excel_deliverable()
        return send_file(file_path, as_attachment=True, download_name='aqi_dashboard.xlsx')
    
    elif file_type == 'powerbi':
        file_path = config.POWERBI_PBIX_PATH
        return send_file(file_path, as_attachment=True, download_name='aqi_dashboard.pbix')

    elif file_type == 'sample_data':
        file_path = config.PROCESSED_DATA_PATH
        return send_file(file_path, as_attachment=True, download_name='cpcb_processed.csv')

    return "File not found", 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
