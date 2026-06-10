# ---------------- plotly_graph.py ----------------
import pandas as pd
import plotly.graph_objects as go

def generate_plotly_graph(df, topic):
    if df.empty:
        return "<p>No data available to plot.</p>"

    # Color points: green = positive, red = negative
    colors = ['green' if x > 0 else 'red' for x in df['polarity']]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['polarity'],
        mode='lines+markers',
        marker=dict(size=8, color=colors),
        line=dict(width=2)
    ))

    fig.add_hline(y=0, line_dash="dot")  # Reference line at zero

    fig.update_layout(
        title=f"Sentiment Trend - {topic}",
        xaxis_title="Date",
        yaxis_title="Sentiment",
        template="plotly_white"
    )

    return fig.to_html(full_html=False)
