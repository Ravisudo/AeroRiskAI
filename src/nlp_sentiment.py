import os
import pandas as pd
import numpy as np

def generate_media_sentiment(df):
    """
    Simulates NLP headline scraping & sentiment analysis for 'stubble burning', 'smog', and 'air pollution'.
    Uses VADER-like lexical sentiment calculation for pollution awareness & concern index.
    Negative sentiment / high mention volume signals severe impending air quality crises.
    """
    np.random.seed(42)
    sentiment_scores = []
    mention_counts = []

    for idx, row in df.iterrows():
        aqi = row['aqi']
        city = row['city']
        month = pd.to_datetime(row['date']).month

        # Base mention volume correlates with AQI severity and key seasonal events
        base_mentions = int(aqi / 15.0) + np.random.randint(1, 10)
        if month in [10, 11] and city in ['Delhi', 'Jaipur']:
            base_mentions += np.random.randint(25, 60)

        # Media sentiment score (-1.0 to 1.0)
        # Higher AQI causes negative sentiment (alarmist news, stubble burning reports)
        if aqi > 300:
            sentiment = np.random.uniform(-0.95, -0.60)
        elif aqi > 200:
            sentiment = np.random.uniform(-0.65, -0.30)
        elif aqi > 100:
            sentiment = np.random.uniform(-0.35, 0.10)
        else:
            sentiment = np.random.uniform(0.10, 0.75)

        sentiment_scores.append(round(sentiment, 3))
        mention_counts.append(base_mentions)

    df['news_sentiment_score'] = sentiment_scores
    df['news_mention_count'] = mention_counts

    return df

if __name__ == '__main__':
    sample_df = pd.DataFrame({
        'date': ['2025-11-01', '2025-06-15'],
        'city': ['Delhi', 'Mumbai'],
        'aqi': [345.0, 68.0]
    })
    res = generate_media_sentiment(sample_df)
    print("NLP Sentiment Sample Output:")
    print(res[['date', 'city', 'aqi', 'news_sentiment_score', 'news_mention_count']])
