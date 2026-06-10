# ---------------- scraper.py ----------------

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import pandas as pd

def scrape_news(topic, max_days_back=7):
    topic_query = topic.replace(" ", "+")
    url = f"https://news.google.com/rss/search?q={topic_query}&hl=en-IN&gl=IN&ceid=IN:en"

    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        return pd.DataFrame()

    soup = BeautifulSoup(response.text, "lxml-xml")
    items = soup.find_all("item")

    news_list = []

    for item in items:
        title = item.title.text
        link = item.link.text
        pub_date = item.pubDate.text

        # Convert pubDate to date only
        pub_dt = datetime.strptime(pub_date, "%a, %d %b %Y %H:%M:%S %Z").date()

        news_list.append({
            "headline": title,
            "link": link,
            "date": pub_dt
        })

    df = pd.DataFrame(news_list)
    if df.empty:
        return df

    df = df.sort_values("date").reset_index(drop=True)
    return df
