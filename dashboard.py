import io
import os
import base64
from datetime import datetime

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from flask import Flask, Response, send_file

DATA_DIR = "deriv_data"

DPI = 100
FIGSIZE = (12, 6)
plt.rcParams.update({
    "figure.facecolor": "#0e1117",
    "axes.facecolor": "#0e1117",
    "axes.edgecolor": "#555",
    "axes.labelcolor": "#ccc",
    "axes.titlecolor": "#fff",
    "xtick.color": "#999",
    "ytick.color": "#999",
    "grid.color": "#222",
    "text.color": "#ccc",
    "legend.facecolor": "#1a1d23",
    "legend.edgecolor": "#333",
    "legend.labelcolor": "#ccc",
    "figure.titlesize": 18,
})

# Preload all data
print("Loading data...")
DATA = {}
FILES = sorted(f for f in os.listdir(DATA_DIR) if f.endswith(".csv") and f != "all_volatilities.csv")
for fname in FILES:
    df = pd.read_csv(os.path.join(DATA_DIR, fname), parse_dates=["timestamp"])
    df["ret"] = df["close"].pct_change()
    df["abs_ret"] = df["ret"].abs()
    DATA[df["symbol"].iloc[0]] = df
print(f"Loaded {len(DATA)} symbols")

app = Flask(__name__)

def fig_to_png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=DPI, bbox_inches="tight", pad_inches=0.3)
    buf.seek(0)
    plt.close(fig)
    return buf

def build_overview():
    rows = []
    for sym, df in DATA.items():
        rows.append({
            "Symbol": sym,
            "Rows": f"{len(df):,}",
            "Days": (df["timestamp"].max() - df["timestamp"].min()).days,
            "Mean": f"{df['close'].mean():.2f}",
            "Std": f"{df['close'].std():.2f}",
            "Min": f"{df['close'].min():.2f}",
            "Max": f"{df['close'].max():.2f}",
            "Avg|Ret|%": f"{df['abs_ret'].mean()*100:.4f}%",
            "Up%": f"{(df['ret']>0).mean()*100:.1f}%",
        })
    return pd.DataFrame(rows)

@app.route("/")
def index():
    overview = build_overview()
    table_html = overview.to_html(index=False, border=0, classes="data-table", escape=False)

    return f"""<!DOCTYPE html>
<html>
<head>
    <title>Deriv Volatility Dashboard</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
               background: #0e1117; color: #ccc; padding: 20px; }}
        h1 {{ color: #fff; font-size: 28px; margin-bottom: 4px; }}
        .subtitle {{ color: #888; font-size: 14px; margin-bottom: 24px; }}
        .nav {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 24px; }}
        .nav a {{ padding: 8px 18px; background: #1a1d23; color: #ccc; text-decoration: none;
                  border-radius: 6px; font-size: 14px; border: 1px solid #333; }}
        .nav a:hover {{ background: #252830; border-color: #555; }}
        .data-table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
        .data-table th {{ background: #1a1d23; color: #999; padding: 10px 12px; text-align: left;
                         border-bottom: 2px solid #333; }}
        .data-table td {{ padding: 8px 12px; border-bottom: 1px solid #222; font-variant-numeric: tabular-nums; }}
        .data-table tr:hover {{ background: #1a1d23; }}
        .chart-container {{ margin-top: 30px; }}
        .chart-container img {{ width: 100%; max-width: 1100px; border-radius: 8px; border: 1px solid #333; }}
        .footer {{ color: #555; font-size: 12px; margin-top: 30px; text-align: center; }}
    </style>
</head>
<body>
    <h1>Deriv Volatility Indices — Analytics Dashboard</h1>
    <div class="subtitle">Generated {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | {len(DATA)} symbols, 6 months of 1-min OHLC data</div>
    <div class="nav">
        <a href="/">Overview</a>
        <a href="/price_trends">Price Trends</a>
        <a href="/volatility">Volatility Analysis</a>
        <a href="/returns">Return Distributions</a>
        <a href="/over_under">Over/Under Analysis</a>
        <a href="/correlation">Correlation</a>
    </div>
    <div class="chart-container" style="overflow-x:auto;">
        {table_html}
    </div>
    <div class="chart-container">
        <img src="/chart/price_overview" alt="Price Overview">
    </div>
    <div class="chart-container">
        <img src="/chart/vol_ranking" alt="Volatility Ranking">
    </div>
    <div class="footer">Dashboard built with Flask + Matplotlib</div>
</body>
</html>"""

@app.route("/chart/price_overview")
def chart_price_overview():
    fig, axes = plt.subplots(5, 2, figsize=(14, 12), sharex=False)
    axes = axes.flatten()
    for i, (sym, df) in enumerate(sorted(DATA.items())):
        ax = axes[i]
        ax.plot(df["timestamp"], df["close"], linewidth=0.4, alpha=0.8)
        ax.set_title(sym, fontsize=10, color="#fff")
        ax.tick_params(axis="x", rotation=45, labelsize=7)
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    for j in range(i + 1, len(axes)):
        fig.delaxes(axes[j])
    fig.suptitle("Price Trends — All Symbols", fontsize=16, y=1.01)
    fig.tight_layout()
    return send_file(fig_to_png(fig), mimetype="image/png")

@app.route("/chart/vol_ranking")
def chart_vol_ranking():
    syms = sorted(DATA.keys())
    means = [DATA[s]["abs_ret"].mean() * 100 for s in syms]
    colors = plt.cm.plasma(np.linspace(0.2, 0.9, len(syms)))
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(syms, means, color=colors, height=0.6)
    for bar, v in zip(bars, means):
        ax.text(bar.get_width() + 0.001, bar.get_y() + bar.get_height()/2,
                f"{v:.4f}%", va="center", fontsize=9, color="#ccc")
    ax.set_xlabel("Avg |1-min Return| (%)")
    ax.set_title("Volatility Ranking")
    ax.invert_yaxis()
    fig.tight_layout()
    return send_file(fig_to_png(fig), mimetype="image/png")

@app.route("/chart/returns/<symbol>")
def chart_returns(symbol):
    if symbol not in DATA:
        return "Symbol not found", 404
    df = DATA[symbol]
    rets = df["ret"].dropna() * 100
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    # Histogram
    axes[0].hist(rets, bins=200, color="#4a9eff", alpha=0.7, edgecolor="none")
    axes[0].axvline(0, color="red", linewidth=0.8, linestyle="--")
    axes[0].set_xlabel("1-min Return (%)")
    axes[0].set_ylabel("Frequency")
    axes[0].set_title(f"{symbol} Return Distribution")
    # Q-Q style / time series
    axes[1].plot(df["timestamp"][1:], rets, linewidth=0.3, alpha=0.6, color="#4a9eff")
    axes[1].axhline(0, color="red", linewidth=0.5, linestyle="--")
    axes[1].set_title(f"{symbol} Returns Over Time")
    axes[1].set_ylabel("Return (%)")
    axes[1].xaxis.set_major_locator(mdates.MonthLocator())
    axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    fig.tight_layout()
    return send_file(fig_to_png(fig), mimetype="image/png")

@app.route("/chart/correlation")
def chart_correlation():
    close_prices = {}
    for sym, df in DATA.items():
        close_prices[sym] = df.set_index("timestamp")["close"]
    combined = pd.concat(close_prices.values(), axis=1, keys=close_prices.keys()).dropna()
    ret_combined = combined.pct_change().dropna()
    corr = ret_combined.corr()

    fig, ax = plt.subplots(figsize=(8, 7))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-0.05, vmax=0.05, aspect="auto")
    ax.set_xticks(range(len(corr.columns)))
    ax.set_yticks(range(len(corr.columns)))
    ax.set_xticklabels(corr.columns, rotation=90, fontsize=8, color="#ccc")
    ax.set_yticklabels(corr.columns, fontsize=8, color="#ccc")
    for i in range(len(corr.columns)):
        for j in range(len(corr.columns)):
            val = corr.values[i, j]
            color = "white" if abs(val) > 0.02 else "#ccc"
            ax.text(j, i, f"{val:.4f}", ha="center", va="center", fontsize=6, color=color)
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title("Return Correlation Matrix", fontsize=14)
    fig.tight_layout()
    return send_file(fig_to_png(fig), mimetype="image/png")

@app.route("/chart/over_under")
def chart_over_under():
    labels = []
    prob_up_up = []
    prob_down_up = []
    baseline = []
    for sym, df in sorted(DATA.items()):
        df = df.copy()
        df["up"] = df["ret"] > 0
        df["up_next"] = df["up"].shift(-1)
        valid = df.dropna()
        labels.append(sym)
        up_up = ((valid["up"]) & (valid["up_next"])).sum()
        total_up = valid["up"].sum()
        prob_up_up.append(up_up / total_up * 100 if total_up > 0 else 50)
        down_up = ((~valid["up"]) & (valid["up_next"])).sum()
        total_down = (~valid["up"]).sum()
        prob_down_up.append(down_up / total_down * 100 if total_down > 0 else 50)
        baseline.append(valid["up"].mean() * 100)

    x = np.arange(len(labels))
    w = 0.25
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(x - w, prob_up_up, w, label="P(up | prev=up)", color="#4a9eff", alpha=0.8)
    ax.bar(x, prob_down_up, w, label="P(up | prev=down)", color="#ff6b6b", alpha=0.8)
    ax.bar(x + w, baseline, w, label="Baseline P(up)", color="#aaa", alpha=0.5)
    ax.axhline(50, color="white", linestyle="--", linewidth=0.6, alpha=0.4)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Probability (%)")
    ax.set_title("Over/Under Next-Minute Predictability")
    ax.legend(fontsize=9)
    fig.tight_layout()
    return send_file(fig_to_png(fig), mimetype="image/png")

@app.route("/chart/hourly_vol")
def chart_hourly_vol():
    fig, axes = plt.subplots(5, 2, figsize=(14, 10), sharey=True)
    axes = axes.flatten()
    for i, (sym, df) in enumerate(sorted(DATA.items())):
        ax = axes[i]
        h = df["timestamp"].dt.hour
        hr_vol = df.groupby(h)["abs_ret"].mean() * 100
        ax.bar(hr_vol.index, hr_vol.values, color="#4a9eff", alpha=0.7, width=0.8)
        ax.set_title(sym, fontsize=10)
        ax.set_xlabel("Hour (UTC)")
        ax.set_ylabel("Avg |Ret| %")
        ax.set_xticks(range(0, 24, 4))
    for j in range(i + 1, len(axes)):
        fig.delaxes(axes[j])
    fig.suptitle("Hourly Volatility Patterns", fontsize=16)
    fig.tight_layout()
    return send_file(fig_to_png(fig), mimetype="image/png")

# Nav pages
@app.route("/price_trends")
def page_price_trends():
    return nav_page("Price Trends", [
        ("All Symbols Overview", "/chart/price_overview"),
    ] + [(s, f"/chart/returns/{s}") for s in sorted(DATA.keys())])

@app.route("/volatility")
def page_volatility():
    return nav_page("Volatility Analysis", [
        ("Volatility Ranking", "/chart/vol_ranking"),
        ("Hourly Volatility Patterns", "/chart/hourly_vol"),
    ])

@app.route("/returns")
def page_returns():
    items = []
    for s in sorted(DATA.keys()):
        items.append((s + " Return Distribution", f"/chart/returns/{s}"))
    return nav_page("Return Distributions", items)

@app.route("/over_under")
def page_over_under():
    return nav_page("Over/Under Analysis", [
        ("Next-Minute Predictability", "/chart/over_under"),
    ])

@app.route("/correlation")
def page_correlation():
    return nav_page("Correlation", [
        ("Return Correlation Matrix", "/chart/correlation"),
    ])

def nav_page(title, charts):
    nav_links = """
        <a href="/">Overview</a>
        <a href="/price_trends">Price Trends</a>
        <a href="/volatility">Volatility Analysis</a>
        <a href="/returns">Return Distributions</a>
        <a href="/over_under">Over/Under Analysis</a>
        <a href="/correlation">Correlation</a>
    """
    charts_html = "".join(f'<div class="chart-container"><h2>{label}</h2><img src="{src}" alt="{label}"></div>'
                          for label, src in charts)
    return f"""<!DOCTYPE html>
<html>
<head><title>{title} — Deriv Dashboard</title>
<style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
           background: #0e1117; color: #ccc; padding: 20px; }}
    h1 {{ color: #fff; font-size: 24px; margin-bottom: 16px; }}
    h2 {{ color: #ddd; font-size: 16px; margin: 20px 0 8px; }}
    .nav {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 24px; }}
    .nav a {{ padding: 8px 18px; background: #1a1d23; color: #ccc; text-decoration: none;
              border-radius: 6px; font-size: 14px; border: 1px solid #333; }}
    .nav a:hover {{ background: #252830; }}
    .chart-container img {{ width: 100%; max-width: 1100px; border-radius: 8px; border: 1px solid #333; }}
    .footer {{ color: #555; font-size: 12px; margin-top: 30px; text-align: center; }}
</style>
</head>
<body>
    <h1>{title}</h1>
    <div class="nav">{nav_links}</div>
    {charts_html}
    <div class="footer">Dashboard built with Flask + Matplotlib</div>
</body>
</html>"""

if __name__ == "__main__":
    print("Starting dashboard at http://localhost:5050")
    app.run(host="0.0.0.0", port=5050, threaded=True)
