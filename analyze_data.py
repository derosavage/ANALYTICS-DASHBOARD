import pandas as pd
import numpy as np
import os
from datetime import datetime

DATA_DIR = "deriv_data"
files = [f for f in os.listdir(DATA_DIR) if f.endswith(".csv") and f != "all_volatilities.csv"]
files.sort()

print("=" * 80)
print("DERIV VOLATILITY INDICES — DATA ANALYSIS REPORT")
print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 80)

all_dfs = []
stats_rows = []

for fname in files:
    path = os.path.join(DATA_DIR, fname)
    df = pd.read_csv(path, parse_dates=["timestamp"])
    symbol = df["symbol"].iloc[0]
    all_dfs.append(df)

    # Basic stats
    period = f"{df['timestamp'].min()} to {df['timestamp'].max()}"
    days = (df["timestamp"].max() - df["timestamp"].min()).days
    n = len(df)
    price_mean = df["close"].mean()
    price_std = df["close"].std()
    price_min = df["close"].min()
    price_max = df["close"].max()
    gaps = (df["close"].diff().abs() > 0.001).sum()
    missing = (df["close"].diff().abs() > 0.001).sum()

    stats_rows.append({
        "symbol": symbol,
        "rows": n,
        "days": days,
        "mean": round(price_mean, 2),
        "std": round(price_std, 2),
        "min": round(price_min, 2),
        "max": round(price_max, 2),
        "range": round(price_max - price_min, 2),
        "period": period,
    })

stats = pd.DataFrame(stats_rows)
print("\n--- OVERVIEW ---")
print(stats[["symbol", "rows", "days", "mean", "std", "min", "max", "range"]].to_string(index=False))

print("\n--- PRICE DIFFERENCES (1-minute returns) ---")
for fname in files:
    path = os.path.join(DATA_DIR, fname)
    df = pd.read_csv(path, parse_dates=["timestamp"])
    symbol = df["symbol"].iloc[0]
    df["ret"] = df["close"].pct_change() * 100
    df["abs_ret"] = df["ret"].abs()
    print(f"\n{symbol}:")
    print(f"  Mean 1-min return:  {df['ret'].mean():.4f}%")
    print(f"  Std 1-min return:   {df['ret'].std():.4f}%")
    print(f"  Skewness:           {df['ret'].skew():.4f}")
    print(f"  Kurtosis:           {df['ret'].kurtosis():.4f}")
    print(f"  Min return:         {df['ret'].min():.4f}%")
    print(f"  Max return:         {df['ret'].max():.4f}%")
    print(f"  Avg |return|:       {df['abs_ret'].mean():.4f}%")
    # Over/Under counts
    up = (df["ret"] > 0).sum()
    down = (df["ret"] < 0).sum()
    flat = (df["ret"] == 0).sum()
    print(f"  Up minutes:         {up} ({up/n*100:.1f}%)")
    print(f"  Down minutes:       {down} ({down/n*100:.1f}%)")
    print(f"  Flat minutes:       {flat} ({flat/n*100:.1f}%)")

print("\n--- CROSS-CORRELATIONS (close prices) ---")
close_prices = {}
for fname in files:
    path = os.path.join(DATA_DIR, fname)
    df = pd.read_csv(path, parse_dates=["timestamp"])
    symbol = df["symbol"].iloc[0]
    ser = df.set_index("timestamp")["close"]
    ser.name = symbol
    close_prices[symbol] = ser

combined = pd.concat(close_prices.values(), axis=1, keys=close_prices.keys())
# Align on timestamp
combined = combined.dropna()
corr = combined.corr()
print(corr.to_string())

print("\n--- CORRELATION OF RETURNS ---")
ret_prices = {}
for fname in files:
    path = os.path.join(DATA_DIR, fname)
    df = pd.read_csv(path, parse_dates=["timestamp"])
    symbol = df["symbol"].iloc[0]
    ser = df.set_index("timestamp")["close"].pct_change()
    ser.name = symbol
    ret_prices[symbol] = ser

ret_combined = pd.concat(ret_prices.values(), axis=1, keys=ret_prices.keys())
ret_combined = ret_combined.dropna()
ret_corr = ret_combined.corr()
print(ret_corr.to_string())

print("\n--- OVER/UNDER NEXT-MINUTE PREDICTABILITY ---")
print("How often does a price increase predict another increase?")
for fname in files:
    path = os.path.join(DATA_DIR, fname)
    df = pd.read_csv(path, parse_dates=["timestamp"])
    symbol = df["symbol"].iloc[0]
    df["ret"] = df["close"].pct_change()
    df["up"] = df["ret"] > 0
    df["up_next"] = df["up"].shift(-1)
    valid = df.dropna()
    if len(valid) > 0:
        # Prob of up after up
        up_after_up = ((valid["up"]) & (valid["up_next"])).sum()
        total_up = valid["up"].sum()
        prob_up_up = up_after_up / total_up * 100 if total_up > 0 else 0
        # Prob of up after down
        up_after_down = ((~valid["up"]) & (valid["up_next"])).sum()
        total_down = (~valid["up"]).sum()
        prob_down_up = up_after_down / total_down * 100 if total_down > 0 else 0
        print(f"  {symbol:10s}  P(up|up): {prob_up_up:5.1f}%   P(up|down): {prob_down_up:5.1f}%   Baseline: {valid['up'].mean()*100:.1f}%")

print("\n--- HOURLY VOLATILITY PATTERN ---")
for fname in files:
    path = os.path.join(DATA_DIR, fname)
    df = pd.read_csv(path, parse_dates=["timestamp"])
    symbol = df["symbol"].iloc[0]
    df["hour"] = df["timestamp"].dt.hour
    df["abs_ret"] = df["close"].pct_change().abs() * 100
    hourly = df.groupby("hour")["abs_ret"].mean()
    max_hour = hourly.idxmax()
    min_hour = hourly.idxmin()
    print(f"  {symbol:10s}  Peak vol hour: {max_hour:02d}:00 ({hourly[max_hour]:.4f}%)  Low vol hour: {min_hour:02d}:00 ({hourly[min_hour]:.4f}%)")

print("\n--- DONE ---")
