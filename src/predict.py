import os
import sys
import pickle
import numpy as np
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from src.train_logreg import ScratchLogisticRegression, find_optimal_cost_threshold
from src.train_lstm import FallbackSequenceForecaster

class CustomUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if name == 'ScratchLogisticRegression':
            return ScratchLogisticRegression
        return super().find_class(module, name)

try:
    import torch
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

class AQIPredictionEngine:
    def __init__(self):
        self.scratch_model = None
        self.scaler = None
        self.lstm_model = None
        self.lstm_scalers = None
        self.cities = config.CITIES
        self.feature_cols = [
            'pm25', 'pm10', 'no2', 'so2', 'o3', 'co', 'temperature', 'humidity', 'wind_speed',
            'aqi_lag1', 'aqi_lag2', 'aqi_lag3', 'pm25_lag1', 'rolling_3d_aqi_mean', 'rolling_3d_aqi_std',
            'is_stubble_season', 'is_winter_inversion', 'is_diwali_window', 'is_weekend',
            'news_sentiment_score', 'news_mention_count'
        ] + [f'city_{c}' for c in self.cities]
        self._load_artifacts()

    def _load_artifacts(self):
        if os.path.exists(config.SCRATCH_MODEL_PATH):
            try:
                with open(config.SCRATCH_MODEL_PATH, 'rb') as f:
                    self.scratch_model = CustomUnpickler(f).load()
            except Exception:
                self.scratch_model = ScratchLogisticRegression()

        if os.path.exists(config.SCALER_PATH):
            with open(config.SCALER_PATH, 'rb') as f:
                self.scaler = pickle.load(f)

        lstm_scalers_path = os.path.join(config.MODELS_DIR, 'lstm_scalers.pkl')
        if os.path.exists(config.LSTM_MODEL_PATH) and os.path.exists(lstm_scalers_path):
            with open(lstm_scalers_path, 'rb') as f:
                self.lstm_scalers = pickle.load(f)
            
            if HAS_TORCH and self.lstm_scalers.get('has_torch', False):
                from src.train_lstm import AQILSTMForecaster
                input_dim = len(self.lstm_scalers['feature_cols'])
                self.lstm_model = AQILSTMForecaster(input_dim=input_dim, hidden_dim=64, num_layers=2, output_dim=3)
                self.lstm_model.load_state_dict(torch.load(config.LSTM_MODEL_PATH))
                self.lstm_model.eval()
            else:
                try:
                    with open(config.LSTM_MODEL_PATH, 'rb') as f:
                        self.lstm_model = pickle.load(f)
                except Exception:
                    self.lstm_model = None

    def predict(self, city, pm25, pm10, no2=45.0, so2=15.0, o3=35.0, co=1.2,
                temp=26.0, humidity=60.0, wind_speed=10.0,
                is_stubble=0, is_diwali=0, is_winter=0,
                news_sentiment=-0.4, news_mentions=25):

        from src.fetch_cpcb import calculate_cpcb_aqi
        current_aqi = round(calculate_cpcb_aqi(pm25, pm10), 1)

        aqi_lag1 = current_aqi * np.random.uniform(0.92, 1.05)
        aqi_lag2 = current_aqi * np.random.uniform(0.88, 1.08)
        aqi_lag3 = current_aqi * np.random.uniform(0.85, 1.10)
        pm25_lag1 = pm25 * np.random.uniform(0.90, 1.05)
        rolling_mean = (current_aqi + aqi_lag1 + aqi_lag2) / 3.0
        rolling_std = float(np.std([current_aqi, aqi_lag1, aqi_lag2]))

        city_dummies = {f'city_{c}': (1 if c.lower() == city.lower() else 0) for c in self.cities}

        input_dict = {
            'pm25': pm25, 'pm10': pm10, 'no2': no2, 'so2': so2, 'o3': o3, 'co': co,
            'temperature': temp, 'humidity': humidity, 'wind_speed': wind_speed,
            'aqi_lag1': aqi_lag1, 'aqi_lag2': aqi_lag2, 'aqi_lag3': aqi_lag3,
            'pm25_lag1': pm25_lag1, 'rolling_3d_aqi_mean': rolling_mean, 'rolling_3d_aqi_std': rolling_std,
            'is_stubble_season': is_stubble, 'is_winter_inversion': is_winter,
            'is_diwali_window': is_diwali, 'is_weekend': 0,
            'news_sentiment_score': news_sentiment, 'news_mention_count': news_mentions,
            **city_dummies
        }

        X_raw = np.array([[input_dict[col] for col in self.feature_cols]])

        if self.scaler and self.scratch_model and hasattr(self.scratch_model, 'weights') and self.scratch_model.weights is not None:
            X_scaled = self.scaler.transform(X_raw)
            risk_proba = float(self.scratch_model.predict_proba(X_scaled)[0])
        else:
            risk_proba = float(min(1.0, max(0.0, (current_aqi - 100) / 300.0)))

        risk_percentage = int(round(risk_proba * 100))

        if current_aqi <= 50: category = 'Good'
        elif current_aqi <= 100: category = 'Satisfactory'
        elif current_aqi <= 200: category = 'Moderate'
        elif current_aqi <= 300: category = 'Poor'
        elif current_aqi <= 400: category = 'Very Poor'
        else: category = 'Severe'

        if risk_percentage >= 70:
            advisory = f"CRITICAL HEALTH WARNING: High risk of Severe air quality in {city} tomorrow (AQI > 200). Sensitive groups, children, and elderly should avoid outdoor activities. N95 masks strongly recommended."
        elif risk_percentage >= 40:
            advisory = f"MODERATE WARNING: Unhealthy air pollution anticipated in {city}. Prolonged outdoor exertion may cause respiratory discomfort. Consider limiting morning outdoor workouts."
        else:
            advisory = f"SAFE / ACCEPTABLE: Air quality in {city} is forecasted to remain within acceptable limits. Outdoor activities are safe for the general population."

        weights = self.scratch_model.weights if hasattr(self.scratch_model, 'weights') and self.scratch_model.weights is not None else np.zeros(len(self.feature_cols))
        contributions = X_raw[0] * weights
        top_idx = np.argsort(contributions)[::-1][:3]
        top_factors = []
        for idx in top_idx:
            feat_name = self.feature_cols[idx].replace('_', ' ').title()
            val = round(float(X_raw[0][idx]), 2)
            top_factors.append({'feature': feat_name, 'value': val, 'impact': 'High Risk Driver'})

        # 3-Day Forecast
        lstm_forecast = [round(current_aqi * 1.02, 1), round(current_aqi * 1.05, 1), round(current_aqi * 0.98, 1)]
        if self.lstm_model and self.lstm_scalers:
            try:
                feat_cols = self.lstm_scalers['feature_cols']
                seq_raw = []
                for step in range(7):
                    noise = np.random.uniform(0.96, 1.04)
                    step_dict = {
                        'pm25': pm25 * noise, 'pm10': pm10 * noise, 'no2': no2, 'so2': so2,
                        'o3': o3, 'co': co, 'temperature': temp, 'humidity': humidity,
                        'wind_speed': wind_speed, 'aqi': current_aqi * noise, 'news_sentiment_score': news_sentiment
                    }
                    seq_raw.append([step_dict[c] for c in feat_cols])
                
                seq_scaled = self.lstm_scalers['feature_scaler'].transform(np.array(seq_raw))
                if HAS_TORCH and isinstance(self.lstm_model, torch.nn.Module):
                    seq_tensor = torch.tensor(np.array([seq_scaled]), dtype=torch.float32)
                    with torch.no_grad():
                        pred_scaled = self.lstm_model(seq_tensor).numpy()
                else:
                    pred_scaled = self.lstm_model.predict(np.array([seq_scaled]))
                
                pred_orig = self.lstm_scalers['target_scaler'].inverse_transform(pred_scaled)[0]
                lstm_forecast = [round(float(val), 1) for val in pred_orig]
            except Exception as e:
                pass

        thresh = self.scratch_model.threshold if hasattr(self.scratch_model, 'threshold') else 0.5
        return {
            'city': city,
            'current_aqi': current_aqi,
            'risk_score': round(risk_proba, 4),
            'risk_percentage': risk_percentage,
            'category': category,
            'advisory': advisory,
            'top_factors': top_factors,
            'lstm_3day_forecast': lstm_forecast,
            'cost_matrix_recommendation': 'Trigger Public Health Action' if risk_proba >= thresh else 'Maintain Standard Monitoring'
        }

if __name__ == '__main__':
    engine = AQIPredictionEngine()
    res = engine.predict('Delhi', pm25=145.0, pm10=280.0, is_stubble=1)
    print("Inference Test Result:")
    print(res)
