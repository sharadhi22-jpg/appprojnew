# ---------------- app.py ----------------
from flask import Flask, render_template, request, redirect, session
import os
from compare_insights import compare_insights

import numpy as np
from database import (
    init_db, add_user, validate_user,get_topic_name,get_user_name,
    get_user_id, add_topic, get_topics,
    sentiment_exists_today, save_sentiment, get_full_sentiment_history
)
from scraper import scrape_news
from sentiment import add_sentiment, generate_insights
from plotly_graph import generate_plotly_graph  # NEW FILE

app = Flask(__name__)
app.secret_key = "secret123"

# Create DB tables when app starts
init_db()


@app.route("/")
def home():
    if "email" in session:
        return redirect("/dashboard")
    return redirect("/login")


# ========== REGISTER ==========
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name=request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        add_user(email, password,name)
        return redirect("/login")
    return render_template("register.html", register=True)


# ========== LOGIN ==========
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if validate_user(email, password):
            session["email"] = email
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid login")
    return render_template("login.html")


# ========== DASHBOARD ==========
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "email" not in session:
        return redirect("/login")

    email = session["email"]
    username = get_user_name(email)
    topics = get_topics(email)  # get saved topics
    print("DEBUG TOPICS:", topics)

    # Only search, no saving
    if request.method == "POST":
        topic = request.form["topic"]
        return redirect(f"/analyze_temp/{topic}")

    return render_template("dashboard.html", topics=topics,username=username)


# ========== TEMPORARY ANALYSIS ==========
@app.route("/analyze_temp/<topic>")
def analyze_temp(topic):
    df = scrape_news(topic)
    df = add_sentiment(df)
    insights = generate_insights(df)

    graph_html = generate_plotly_graph(df, topic)

    return render_template("analysis.html",
                          topic=topic,
                          table=df.to_html(),
                          insights=insights,
                          plot=graph_html,
                          show_save=True)


# ========== PERMANENT ANALYSIS ==========
@app.route("/analyze/<int:topic_id>")
def analyze(topic_id):
    if "email" not in session:
        return redirect("/login")

    email = session["email"]
    topic_name = get_topic_name(topic_id)

    # check if data exists already
    if sentiment_exists_today(topic_id):
        df = get_full_sentiment_history(topic_id)
    else:
        df = scrape_news(topic_name)
        df = add_sentiment(df)
        save_sentiment(topic_id, df)

    graph_html = generate_plotly_graph(df, topic_name)
    insights = generate_insights(df)

    return render_template("analysis.html",
                          topic=topic_name,
                          table=df.to_html(),
                          insights=insights,
                          plot=graph_html,
                          show_save=False)


# ========== SAVE TOPIC ==========
@app.route("/save_topic/<topic>")
def save_topic(topic):
    email = session["email"]
    add_topic(email, topic)
    return redirect("/dashboard")
  
#compare 
@app.route("/compare_input")
def compare_input():
    if "email" not in session:
        return redirect("/login")
    return render_template("compare_input.html")



@app.route("/compare_custom", methods=["POST"])
def compare_custom():
    if "email" not in session:
        return redirect("/login")

    topic1 = request.form["topic1"]
    topic2 = request.form["topic2"]

    
    df1 = scrape_news(topic1)  
    df1=add_sentiment(df1)
    df2 = scrape_news(topic2)
    df2=add_sentiment(df2)

    if df1.empty or df2.empty:
        return "Not enough data to compare!"

    # Plot using Plotly
    import plotly.graph_objects as go

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df1['date'], y=df1['polarity'], mode='lines+markers', name=topic1))
    fig.add_trace(go.Scatter(x=df2['date'], y=df2['polarity'], mode='lines+markers', name=topic2))
    fig.add_hline(y=0, line_dash="dash")
    fig.update_layout(title="Topic Comparison", xaxis_title="Date", yaxis_title="Sentiment")

    graph_html = fig.to_html(full_html=False)
    insight_data = compare_insights(topic1, df1, topic2, df2)
    return render_template("compare.html",insights=insight_data, topic1=topic1, topic2=topic2,
                table1=df1.to_html(), table2=df2.to_html(), plot=graph_html,)




# ========== LOGOUT ==========
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)