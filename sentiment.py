# ---------------- sentiment.py ----------------

import pandas as pd
from nltk.sentiment.vader import SentimentIntensityAnalyzer

# Download once (only required first time)
# import nltk
# nltk.download('vader_lexicon')

sia = SentimentIntensityAnalyzer()

def add_sentiment(df):
    if df.empty:
        return df

    # Apply polarity score to each headline
    df["polarity"] = df["headline"].apply(lambda x: sia.polarity_scores(x)["compound"])

    # Daily average sentiment
    daily_df = df.groupby("date")["polarity"].mean().reset_index()
    return daily_df


def generate_insights(df):
    """Return summary insights as a readable paragraph."""
    if df.empty:
        return "No sentiment data found."

    avg = df["polarity"].mean().round(2)
    best = df.loc[df["polarity"].idxmax()]
    worst = df.loc[df["polarity"].idxmin()]

    trend = (
        "rising" if df["polarity"].iloc[-1] > df["polarity"].iloc[0] else "falling"
    )

    return (
        f"This week's average sentiment is {avg}. \n "
        f"The best day was {best['date']} with polarity {best['polarity']:.2f}, \n "
        f"while the worst day was {worst['date']} with polarity {worst['polarity']:.2f}. \n"
        f"Overall, sentiment seems to be {trend}."
    )
