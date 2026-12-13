import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

CITY_METADATA = {
    'Delhi': {'lat': 28.6139, 'lon': 77.2090, 'station': 'CPCB_Anand_Vihar', 'base_pm25': 110, 'base_pm10': 210, 'base_no2': 55, 'base_so2': 18, 'base_o3': 45, 'base_co': 1.8},
    'Lucknow': {'lat': 26.8467, 'lon': 80.9462, 'station': 'CPCB_Talkatora', 'base_pm25': 102, 'base_pm10': 195, 'base_no2': 50, 'base_so2': 16, 'base_o3': 42, 'base_co': 1.6},
    'Kanpur': {'lat': 26.4499, 'lon': 80.3319, 'station': 'CPCB_Nehru_Nagar', 'base_pm25': 105, 'base_pm10': 205, 'base_no2': 52, 'base_so2': 22, 'base_o3': 40, 'base_co': 1.7},
    'Mumbai': {'lat': 19.0760, 'lon': 72.8777, 'station': 'CPCB_Bandra_Kurla', 'base_pm25': 55, 'base_pm10': 105, 'base_no2': 48, 'base_so2': 16, 'base_o3': 32, 'base_co': 1.1},
    'Jaipur': {'lat': 26.9124, 'lon': 75.7873, 'station': 'CPCB_Adarsh_Nagar', 'base_pm25': 75, 'base_pm10': 155, 'base_no2': 40, 'base_so2': 14, 'base_o3': 38, 'base_co': 1.2},
    'Ahmedabad': {'lat': 23.0225, 'lon': 72.5714, 'station': 'CPCB_Maninagar', 'base_pm25': 72, 'base_pm10': 148, 'base_no2': 44, 'base_so2': 18, 'base_o3': 36, 'base_co': 1.3},
    'Chennai': {'lat': 13.0827, 'lon': 80.2707, 'station': 'CPCB_Velachery', 'base_pm25': 42, 'base_pm10': 78, 'base_no2': 32, 'base_so2': 11, 'base_o3': 28, 'base_co': 0.8},
    'Bengaluru': {'lat': 12.9716, 'lon': 77.5946, 'station': 'CPCB_BTM_Layout', 'base_pm25': 38, 'base_pm10': 72, 'base_no2': 30, 'base_so2': 9, 'base_o3': 30, 'base_co': 0.7},
    'Hyderabad': {'lat': 17.3850, 'lon': 78.4867, 'station': 'CPCB_Sanathnagar', 'base_pm25': 48, 'base_pm10': 92, 'base_no2': 36, 'base_so2': 12, 'base_o3': 32, 'base_co': 0.9},
    'Kolkata': {'lat': 22.5726, 'lon': 88.3639, 'station': 'CPCB_Jadavpur', 'base_pm25': 88, 'base_pm10': 165, 'base_no2': 46, 'base_so2': 15, 'base_o3': 35, 'base_co': 1.4},
    'Patna': {'lat': 25.5941, 'lon': 85.1376, 'station': 'CPCB_DRM_Office', 'base_pm25': 115, 'base_pm10': 220, 'base_no2': 54, 'base_so2': 19, 'base_o3': 41, 'base_co': 1.9}
}

def calculate_cpcb_aqi(pm25, pm10):
    """Calculates overall CPCB sub-index for PM2.5 and PM10."""
    def pm25_subindex(p):
        if p <= 30: return p * 50 / 30
        elif p <= 60: return 50 + (p - 30) * 50 / 30
        elif p <= 90: return 100 + (p - 60) * 100 / 30
        elif p <= 120: return 200 + (p - 90) * 100 / 30
        elif p <= 250: return 300 + (p - 120) * 100 / 130
        else: return 400 + (p - 250) * 100 / 150

    def pm10_subindex(p):
        if p <= 50: return p
        elif p <= 100: return p
        elif p <= 250: return 100 + (p - 100) * 100 / 150
        elif p <= 350: return 200 + (p - 250) * 100 / 100
        elif p <= 430: return 300 + (p - 350) * 100 / 80
        else: return 400 + (p - 430) * 100 / 70

    i_pm25 = pm25_subindex(pm25)
    i_pm10 = pm10_subindex(pm10)
    return max(i_pm25, i_pm10)

def generate_cpcb_data(start_date='2025-01-01', days=540):
    """Generates synthetic historical CPCB AQI data for 11 regional cities."""
    np.random.seed(42)
    records = []
    base_dt = datetime.strptime(start_date, '%Y-%m-%d')

    for city, meta in CITY_METADATA.items():
        for d in range(days):
            current_date = base_dt + timedelta(days=d)
            month = current_date.month
            
            # Stubble burning season (Oct 15 - Nov 30) affects North & Gangetic Plain cities
            stubble_factor = 1.0
            if city in ['Delhi', 'Lucknow', 'Kanpur', 'Patna', 'Jaipur'] and (month == 10 and current_date.day >= 15 or month == 11):
                stubble_factor = 2.4 if city in ['Delhi', 'Patna'] else 1.8

            # Winter inversion (Dec - Jan)
            winter_factor = 1.0
            if month in [12, 1]:
                winter_factor = 1.8 if city in ['Delhi', 'Lucknow', 'Kanpur', 'Patna', 'Kolkata'] else 1.3

            # Monsoon wash (July - Sept)
            monsoon_factor = 1.0
            if month in [7, 8, 9]:
                monsoon_factor = 0.55 if city in ['Mumbai', 'Chennai', 'Bengaluru', 'Kolkata'] else 0.70

            # Weather simulations
            if month in [5, 6]:
                temp = np.random.normal(38, 3) if city in ['Delhi', 'Jaipur', 'Ahmedabad', 'Lucknow'] else np.random.normal(33, 2)
            elif month in [12, 1]:
                temp = np.random.normal(11, 3) if city in ['Delhi', 'Patna', 'Kanpur', 'Lucknow'] else np.random.normal(24, 2)
            else:
                temp = np.random.normal(27, 4)

            humidity = np.random.normal(78, 8) if city in ['Mumbai', 'Chennai', 'Kolkata'] else np.random.normal(52, 12)
            wind_speed = np.random.normal(14, 4) if city in ['Mumbai', 'Chennai', 'Bengaluru'] else np.random.normal(8, 3)

            dispersion = max(0.5, 1.2 - (wind_speed / 25.0))

            noise_pm25 = np.random.normal(1.0, 0.18)
            pm25 = max(8.0, meta['base_pm25'] * stubble_factor * winter_factor * monsoon_factor * dispersion * noise_pm25)
            
            noise_pm10 = np.random.normal(1.0, 0.15)
            pm10 = max(15.0, meta['base_pm10'] * (stubble_factor * 0.8) * winter_factor * monsoon_factor * dispersion * noise_pm10)
            
            no2 = max(5.0, meta['base_no2'] * winter_factor * np.random.normal(1.0, 0.12))
            so2 = max(3.0, meta['base_so2'] * np.random.normal(1.0, 0.1))
            o3 = max(10.0, meta['base_o3'] * (temp / 25.0) * np.random.normal(1.0, 0.15))
            co = max(0.2, meta['base_co'] * stubble_factor * np.random.normal(1.0, 0.1))

            raw_aqi = calculate_cpcb_aqi(pm25, pm10)
            aqi = round(raw_aqi, 1)

            if aqi <= 50: cat = 'Good'
            elif aqi <= 100: cat = 'Satisfactory'
            elif aqi <= 200: cat = 'Moderate'
            elif aqi <= 300: cat = 'Poor'
            elif aqi <= 400: cat = 'Very Poor'
            else: cat = 'Severe'

            records.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'city': city,
                'station': meta['station'],
                'latitude': meta['lat'],
                'longitude': meta['lon'],
                'pm25': round(pm25, 2),
                'pm10': round(pm10, 2),
                'no2': round(no2, 2),
                'so2': round(so2, 2),
                'o3': round(o3, 2),
                'co': round(co, 2),
                'temperature': round(temp, 1),
                'humidity': round(humidity, 1),
                'wind_speed': round(wind_speed, 1),
                'aqi': aqi,
                'aqi_category': cat
            })

    df = pd.DataFrame(records)
    os.makedirs(config.RAW_DATA_DIR, exist_ok=True)
    df.to_csv(config.RAW_DATA_PATH, index=False)
    print(f"Successfully generated {len(df)} multi-city CPCB records for {len(CITY_METADATA)} cities.")
    return df

if __name__ == '__main__':
    generate_cpcb_data()
