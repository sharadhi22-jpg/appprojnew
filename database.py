# ---------------- database.py ----------------
import sqlite3
import os
import pandas as pd

# Ensure 'data' folder exists
os.makedirs("data", exist_ok=True)

# ---------------- INIT DB ----------------
def init_db():
    conn = sqlite3.connect("data/sentiment.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            name TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT,
            topic_name TEXT,
            FOREIGN KEY(email) REFERENCES users(email)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sentiment_history (
            topic_id INTEGER,
            date TEXT,
            polarity REAL,
            PRIMARY KEY(topic_id, date)
        )
    """)

    conn.commit()
    conn.close()

# ---------------- USER FUNCTIONS ----------------
def add_user(email, password,name):
    conn = sqlite3.connect("data/sentiment.db")
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO users VALUES (?, ?,?)", (email, password,name))
    conn.commit()
    conn.close()

def validate_user(email, password):
    conn = sqlite3.connect("data/sentiment.db")
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM users WHERE email=? AND password=?", (email, password))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def get_user_id(email):
    conn = sqlite3.connect("data/sentiment.db")
    cursor = conn.cursor()
    cursor.execute("SELECT email FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None

# ---------------- TOPIC FUNCTIONS ----------------
def add_topic(email, topic_name):
    conn = sqlite3.connect("data/sentiment.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO topics (email, topic_name) VALUES (?, ?)", (email, topic_name))
    conn.commit()
    conn.close()

def get_topics(email):
    conn = sqlite3.connect("data/sentiment.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, topic_name FROM topics WHERE email = ?", (email,))
    topics = cursor.fetchall()
    conn.close()
    return topics


def get_topic_name(topic_id):
    conn = sqlite3.connect("data/sentiment.db")
    cursor = conn.cursor()
    cursor.execute("SELECT topic_name FROM topics WHERE id = ?", (topic_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None

# ---------------- SENTIMENT STORAGE ----------------
def sentiment_exists_today(topic_id):
    conn = sqlite3.connect("data/sentiment.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 1 FROM sentiment_history
        WHERE topic_id = ? AND date = DATE('now')
    """, (topic_id,))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def save_sentiment(topic_id, df):
    conn = sqlite3.connect("data/sentiment.db")
    cursor = conn.cursor()
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT OR REPLACE INTO sentiment_history (topic_id, date, polarity)
            VALUES (?, ?, ?)
        """, (topic_id, str(row['date']), row['polarity']))
    conn.commit()
    conn.close()

def get_full_sentiment_history(topic_id):
    conn = sqlite3.connect("data/sentiment.db")
    df = pd.read_sql("""
        SELECT date, polarity
        FROM sentiment_history
        WHERE topic_id = ?
        ORDER BY date
    """, conn, params=(topic_id,))
    conn.close()
    return df

def get_user_name(email):
    conn = sqlite3.connect("data/sentiment.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None
