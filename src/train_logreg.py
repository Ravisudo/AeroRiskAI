import os
import sys
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score, recall_score, roc_auc_score, f1_score, confusion_matrix

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

class ScratchLogisticRegression:
    def __init__(self, learning_rate=0.01, num_iterations=1000, threshold=0.5):
        self.lr = learning_rate
        self.num_iterations = num_iterations
        self.threshold = threshold
        self.weights = None
        self.bias = None
        self.losses = []

    def _sigmoid(self, z):
        return 1.0 / (1.0 + np.exp(-np.clip(z, -25, 25)))

    def fit(self, X, y):
        n_samples, n_features = X.shape
        self.weights = np.zeros(n_features)
        self.bias = 0.0

        for i in range(self.num_iterations):
            linear_model = np.dot(X, self.weights) + self.bias
            y_predicted = self._sigmoid(linear_model)

            eps = 1e-15
            loss = - (1 / n_samples) * np.sum(y * np.log(y_predicted + eps) + (1 - y) * np.log(1 - y_predicted + eps))
            self.losses.append(loss)

            dw = (1 / n_samples) * np.dot(X.T, (y_predicted - y))
            db = (1 / n_samples) * np.sum(y_predicted - y)

            self.weights -= self.lr * dw
            self.bias -= self.lr * db

    def predict_proba(self, X):
        linear_model = np.dot(X, self.weights) + self.bias
        return self._sigmoid(linear_model)

    def predict(self, X, threshold=None):
        t = self.threshold if threshold is None else threshold
        y_proba = self.predict_proba(X)
        return (y_proba >= t).astype(int)

    def get_odds_ratios(self, feature_names):
        odds_ratios = np.exp(self.weights)
        return pd.DataFrame({
            'Feature': feature_names,
            'Coefficient (Weight)': np.round(self.weights, 4),
            'Odds Ratio': np.round(odds_ratios, 4),
            'Impact Percentage (%)': np.round((odds_ratios - 1) * 100, 2)
        }).sort_values(by='Odds Ratio', ascending=False)

def find_optimal_cost_threshold(y_true, y_probs, cost_fn=1000.0, cost_fp=100.0):
    thresholds = np.linspace(0.05, 0.95, 191)
    best_thresh = 0.5
    min_cost = float('inf')
    cost_history = []

    for t in thresholds:
        preds = (y_probs >= t).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_true, preds).ravel()
        total_cost = (fn * cost_fn) + (fp * cost_fp)
        cost_history.append((t, total_cost, fn, fp))
        if total_cost < min_cost:
            min_cost = total_cost
            best_thresh = t

    return best_thresh, min_cost, cost_history

def train_and_evaluate_models():
    data_path = config.PROCESSED_DATA_PATH
    if not os.path.exists(data_path):
        from src.preprocess import preprocess_cpcb_data
        preprocess_cpcb_data()

    df = pd.read_csv(data_path)

    city_cols = [c for c in df.columns if c.startswith('city_')]
    feature_cols = [
        'pm25', 'pm10', 'no2', 'so2', 'o3', 'co', 'temperature', 'humidity', 'wind_speed',
        'aqi_lag1', 'aqi_lag2', 'aqi_lag3', 'pm25_lag1', 'rolling_3d_aqi_mean', 'rolling_3d_aqi_std',
        'is_stubble_season', 'is_winter_inversion', 'is_diwali_window', 'is_weekend',
        'news_sentiment_score', 'news_mention_count'
    ] + city_cols

    X = df[feature_cols].values
    y = df['unhealthy_tomorrow'].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    scratch_model = ScratchLogisticRegression(learning_rate=0.05, num_iterations=1500)
    scratch_model.fit(X_train_scaled, y_train)

    scratch_probs = scratch_model.predict_proba(X_test_scaled)
    scratch_preds = scratch_model.predict(X_test_scaled)

    sk_logreg = LogisticRegression(max_iter=1000, C=1.0)
    sk_logreg.fit(X_train_scaled, y_train)
    sk_probs = sk_logreg.predict_proba(X_test_scaled)[:, 1]
    sk_preds = sk_logreg.predict(X_test_scaled)

    rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_model.fit(X_train_scaled, y_train)
    rf_probs = rf_model.predict_proba(X_test_scaled)[:, 1]

    best_t, min_c, _ = find_optimal_cost_threshold(y_test, scratch_probs)
    scratch_model.threshold = best_t
    scratch_preds_opt = scratch_model.predict(X_test_scaled)

    os.makedirs(config.MODELS_DIR, exist_ok=True)
    with open(config.SCRATCH_MODEL_PATH, 'wb') as f:
        pickle.dump(scratch_model, f)
    with open(config.SKLEARN_MODEL_PATH, 'wb') as f:
        pickle.dump({'logreg': sk_logreg, 'rf': rf_model, 'features': feature_cols}, f)
    with open(config.SCALER_PATH, 'wb') as f:
        pickle.dump(scaler, f)

    print("\n--- MODEL PERFORMANCE COMPARISON ---")
    print(f"Scratch LogReg Default Thresh (0.50) -> AUC: {roc_auc_score(y_test, scratch_probs):.4f}, Recall: {recall_score(y_test, scratch_preds):.4f}, Precision: {precision_score(y_test, scratch_preds):.4f}")
    print(f"Scratch LogReg Cost-Optimal ({best_t:.2f}) -> AUC: {roc_auc_score(y_test, scratch_probs):.4f}, Recall: {recall_score(y_test, scratch_preds_opt):.4f}, Precision: {precision_score(y_test, scratch_preds_opt):.4f}")
    print(f"Sklearn LogReg (Default)             -> AUC: {roc_auc_score(y_test, sk_probs):.4f}, Recall: {recall_score(y_test, sk_preds):.4f}, Precision: {precision_score(y_test, sk_preds):.4f}")

    return scratch_model, sk_logreg, scaler

if __name__ == '__main__':
    train_and_evaluate_models()
