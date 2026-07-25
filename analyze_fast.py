import pandas as pd
import numpy as np
import os

DATA_DIR = "deriv_data"
files = sorted(f for f in os.listdir(DATA_DIR) if f.endswith(".csv") and f != "all_volatilities.csv")

print("--- OVER/UNDER NEXT-MINUTE PREDICTABILITY ---")
for fname in files:
    df = pd.read_csv(os.path.join(DATA_DIR, fname), parse_dates=["timestamp"])
    symbol = df["symbol"].iloc[0]
    df["ret"] = df["close"].pct_change()
    df["up"] = df["ret"] > 0
    df["up_next"] = df["up"].shift(-1)
    valid = df.dropna()
    if len(valid) > 0:
        up_up = ((valid["up"]) & (valid["up_next"])).sum()
        total_up = valid["up"].sum()
        p_up_up = up_up / total_up * 100 if total_up > 0 else 0
        up_down = ((~valid["up"]) & (valid["up_next"])).sum()
        total_down = (~valid["up"]).sum()
        p_down_up = up_down / total_down * 100 if total_down > 0 else 0
        baseline = valid["up"].mean() * 100
        print(f"  {symbol:10s}  P(up|up): {p_up_up:5.1f}%   P(up|down): {p_down_up:5.1f}%   Baseline: {baseline:.1f}%")

print()
print("--- HOURLY VOLATILITY PATTERN ---")
for fname in files:
    df = pd.read_csv(os.path.join(DATA_DIR, fname), parse_dates=["timestamp"])
    symbol = df["symbol"].iloc[0]
    df["hour"] = df["timestamp"].dt.hour
    df["abs_ret"] = df["close"].pct_change().abs() * 100
    hourly = df.groupby("hour")["abs_ret"].mean()
    max_h = hourly.idxmax()
    min_h = hourly.idxmin()
    print(f"  {symbol:10s}  Peak: {max_h:02d}:00 ({hourly[max_h]:.4f}%)  Low: {min_h:02d}:00 ({hourly[min_h]:.4f}%)")

print()
print("--- VOLATILITY RANKING (avg absolute 1-min return) ---")
rows = []
for fname in files:
    df = pd.read_csv(os.path.join(DATA_DIR, fname), parse_dates=["timestamp"])
    symbol = df["symbol"].iloc[0]
    avg_abs_ret = df["close"].pct_change().abs().mean() * 100
    rows.append({"symbol": symbol, "avg_abs_return_pct": round(avg_abs_ret, 4)})
vr = pd.DataFrame(rows).sort_values("avg_abs_return_pct", ascending=False)
print(vr.to_string(index=False))
