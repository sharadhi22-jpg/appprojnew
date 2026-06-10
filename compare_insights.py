import numpy as np

def compare_insights(topic1, df1, topic2, df2):
    insights = {}

    avg1 = df1['polarity'].mean()
    avg2 = df2['polarity'].mean()

    insights["average"] = {
        topic1: round(avg1, 3),
        topic2: round(avg2, 3)
    }

    insights["better_topic"] = topic1 if avg1 > avg2 else topic2

    trend1 = "increasing" if df1['polarity'].iloc[-1] > df1['polarity'].iloc[0] else "declining"
    trend2 = "increasing" if df2['polarity'].iloc[-1] > df2['polarity'].iloc[0] else "declining"
    insights["trends"] = {
        topic1: trend1,
        topic2: trend2
    }

    vol1 = np.std(df1['polarity'])
    vol2 = np.std(df2['polarity'])
    insights["volatility"] = {
        topic1: round(vol1, 3),
        topic2: round(vol2, 3)
    }

    insights["more_volatile"] = topic1 if vol1 > vol2 else topic2

    return insights
