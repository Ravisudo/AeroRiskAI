import os
import sys
import pandas as pd
import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from src.nlp_sentiment import generate_media_sentiment

def preprocess_cpcb_data(raw_path=None, save_path=None):
    """Features engineering pipeline for multi-city AQI data."""
    if raw_path is None:
        raw_path = config.RAW_DATA_PATH
    if save_path is None:
        save_path = config.PROCESSED_DATA_PATH

    if not os.path.exists(raw_path):
        from src.fetch_cpcb import generate_cpcb_data
        generate_cpcb_data()

    df = pd.read_csv(raw_path)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values(by=['city', 'date']).reset_index(drop=True)

    # 1. NLP Sentiment Enrichment
    df = generate_media_sentiment(df)

    # 2. Per-City Time-Series Lags & Rolling Aggregations
    processed_dfs = []
    for city, group in df.groupby('city'):
        group = group.copy()
        
        group['aqi_lag1'] = group['aqi'].shift(1)
        group['aqi_lag2'] = group['aqi'].shift(2)
        group['aqi_lag3'] = group['aqi'].shift(3)
        group['pm25_lag1'] = group['pm25'].shift(1)
        group['pm10_lag1'] = group['pm10'].shift(1)

        group['rolling_3d_aqi_mean'] = group['aqi'].shift(1).rolling(window=3).mean()
        group['rolling_3d_aqi_std'] = group['aqi'].shift(1).rolling(window=3).std().fillna(0)
        group['rolling_7d_aqi_mean'] = group['aqi'].shift(1).rolling(window=7).mean()

        group['target_aqi_tomorrow'] = group['aqi'].shift(-1)
        group['target_aqi_day2'] = group['aqi'].shift(-2)
        group['target_aqi_day3'] = group['aqi'].shift(-3)
        group['unhealthy_tomorrow'] = (group['target_aqi_tomorrow'] > config.UNHEALTHY_THRESHOLD).astype(int)

        processed_dfs.append(group)

    df_processed = pd.concat(processed_dfs, ignore_index=True)

    # 3. Calendar & Seasonal Flags
    df_processed['month'] = df_processed['date'].dt.month
    df_processed['day_of_week'] = df_processed['date'].dt.dayofweek
    df_processed['is_weekend'] = df_processed['day_of_week'].isin([5, 6]).astype(int)

    # Stubble Burning (Oct 15 - Nov 30 in North & Gangetic belt)
    df_processed['is_stubble_season'] = (
        (df_processed['city'].isin(['Delhi', 'Lucknow', 'Kanpur', 'Patna', 'Jaipur'])) & 
        (((df_processed['month'] == 10) & (df_processed['date'].dt.day >= 15)) | (df_processed['month'] == 11))
    ).astype(int)

    # Winter Inversion (Dec - Jan)
    df_processed['is_winter_inversion'] = df_processed['month'].isin([12, 1]).astype(int)

    # Diwali Firework Surge Flag
    df_processed['is_diwali_window'] = (
        ((df_processed['month'] == 10) & (df_processed['date'].dt.day.between(28, 31))) |
        ((df_processed['month'] == 11) & (df_processed['date'].dt.day.between(1, 4)))
    ).astype(int)

    # 4. One-Hot Encoding for City
    city_dummies = pd.get_dummies(df_processed['city'], prefix='city', dtype=int)
    df_processed = pd.concat([df_processed, city_dummies], axis=1)

    df_processed = df_processed.dropna(subset=['aqi_lag3', 'rolling_7d_aqi_mean', 'target_aqi_tomorrow', 'target_aqi_day3']).reset_index(drop=True)

    os.makedirs(config.PROCESSED_DATA_DIR, exist_ok=True)
    df_processed.to_csv(save_path, index=False)
    print(f"Processed dataset saved to {save_path}. Total rows: {len(df_processed)}")
    return df_processed

if __name__ == '__main__':
    preprocess_cpcb_data()
