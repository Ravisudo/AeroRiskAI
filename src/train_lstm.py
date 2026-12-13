import os
import sys
import numpy as np
import pandas as pd
import pickle

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

try:
    import torch
    import torch.nn as nn
    from torch.utils.data import Dataset, DataLoader
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

class FallbackSequenceForecaster:
    """NumPy & Scikit-learn based sequence forecaster fallback when PyTorch is not present."""
    def __init__(self, input_dim=11, output_dim=3):
        self.weights = np.random.normal(0, 0.1, (input_dim, output_dim))
        self.bias = np.zeros(output_dim)

    def fit(self, X_seq, y_seq):
        # Flatten sequence dimension (batch, seq_len, features) -> (batch, seq_len * features)
        b, s, f = X_seq.shape
        X_flat = X_seq.reshape(b, s * f)
        # Ridge regression solution W = (X^T X + alpha I)^-1 X^T Y
        alpha = 1.0
        I = np.eye(s * f)
        self.W_flat = np.linalg.inv(X_flat.T @ X_flat + alpha * I) @ X_flat.T @ y_seq

    def predict(self, X_seq):
        b, s, f = X_seq.shape
        X_flat = X_seq.reshape(b, s * f)
        return X_flat @ self.W_flat

if HAS_TORCH:
    class AQISequenceDataset(Dataset):
        def __init__(self, X_seq, y_seq):
            self.X = torch.tensor(X_seq, dtype=torch.float32)
            self.y = torch.tensor(y_seq, dtype=torch.float32)

        def __len__(self):
            return len(self.X)

        def __getitem__(self, idx):
            return self.X[idx], self.y[idx]

    class AQILSTMForecaster(nn.Module):
        def __init__(self, input_dim, hidden_dim=64, num_layers=2, output_dim=3):
            super(AQILSTMForecaster, self).__init__()
            self.hidden_dim = hidden_dim
            self.num_layers = num_layers
            self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers, batch_first=True, dropout=0.1)
            self.fc = nn.Sequential(
                nn.Linear(hidden_dim, 32),
                nn.ReLU(),
                nn.Linear(32, output_dim)
            )

        def forward(self, x):
            h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_dim)
            c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_dim)
            out, _ = self.lstm(x, (h0, c0))
            out = self.fc(out[:, -1, :])
            return out

def create_sequences(df, feature_cols, target_cols, seq_len=7):
    X_seq, y_seq = [], []
    for city, group in df.groupby('city'):
        group_features = group[feature_cols].values
        group_targets = group[target_cols].values
        for i in range(len(group) - seq_len + 1):
            X_seq.append(group_features[i:i+seq_len])
            y_seq.append(group_targets[i+seq_len-1])
    return np.array(X_seq), np.array(y_seq)

def train_lstm_model():
    from sklearn.preprocessing import MinMaxScaler
    data_path = config.PROCESSED_DATA_PATH
    if not os.path.exists(data_path):
        from src.preprocess import preprocess_cpcb_data
        preprocess_cpcb_data()

    df = pd.read_csv(data_path)

    feature_cols = ['pm25', 'pm10', 'no2', 'so2', 'o3', 'co', 'temperature', 'humidity', 'wind_speed', 'aqi', 'news_sentiment_score']
    target_cols = ['target_aqi_tomorrow', 'target_aqi_day2', 'target_aqi_day3']

    feature_scaler = MinMaxScaler()
    target_scaler = MinMaxScaler()

    scaled_features = feature_scaler.fit_transform(df[feature_cols])
    scaled_targets = target_scaler.fit_transform(df[target_cols])

    df_scaled = df[['city']].copy()
    for idx, col in enumerate(feature_cols):
        df_scaled[col] = scaled_features[:, idx]
    for idx, col in enumerate(target_cols):
        df_scaled[col] = scaled_targets[:, idx]

    X_seq, y_seq = create_sequences(df_scaled, feature_cols, target_cols, seq_len=7)

    split = int(len(X_seq) * 0.8)
    X_train, X_test = X_seq[:split], X_seq[split:]
    y_train, y_test = y_seq[:split], y_seq[split:]

    if HAS_TORCH:
        train_dataset = AQISequenceDataset(X_train, y_train)
        train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
        model = AQILSTMForecaster(input_dim=len(feature_cols), hidden_dim=64, num_layers=2, output_dim=3)
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=0.005)

        model.train()
        for epoch in range(30):
            for X_batch, y_batch in train_loader:
                optimizer.zero_grad()
                outputs = model(X_batch)
                loss = criterion(outputs, y_batch)
                loss.backward()
                optimizer.step()

        model.eval()
        with torch.no_grad():
            test_preds_scaled = model(torch.tensor(X_test, dtype=torch.float32)).numpy()
            test_preds = target_scaler.inverse_transform(test_preds_scaled)
            y_test_orig = target_scaler.inverse_transform(y_test)
            mae = np.mean(np.abs(test_preds - y_test_orig))
            print(f"PyTorch LSTM 3-Day Forecast MAE: {mae:.2f} AQI points")
        
        torch.save(model.state_dict(), config.LSTM_MODEL_PATH)
    else:
        model = FallbackSequenceForecaster(input_dim=len(feature_cols), output_dim=3)
        model.fit(X_train, y_train)
        test_preds_scaled = model.predict(X_test)
        test_preds = target_scaler.inverse_transform(test_preds_scaled)
        y_test_orig = target_scaler.inverse_transform(y_test)
        mae = np.mean(np.abs(test_preds - y_test_orig))
        print(f"Sequence Forecaster MAE (Ridge Sequence Fallback): {mae:.2f} AQI points")

        with open(config.LSTM_MODEL_PATH, 'wb') as f:
            pickle.dump(model, f)

    os.makedirs(config.MODELS_DIR, exist_ok=True)
    scaler_metadata = {
        'feature_scaler': feature_scaler,
        'target_scaler': target_scaler,
        'feature_cols': feature_cols,
        'target_cols': target_cols,
        'has_torch': HAS_TORCH
    }
    with open(os.path.join(config.MODELS_DIR, 'lstm_scalers.pkl'), 'wb') as f:
        pickle.dump(scaler_metadata, f)

    print("LSTM / Sequence Forecaster artifacts saved successfully.")
    return model, feature_scaler, target_scaler

if __name__ == '__main__':
    train_lstm_model()
