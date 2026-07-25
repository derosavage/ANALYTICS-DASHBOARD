import asyncio
import json
import os
import sys
from datetime import datetime, timedelta, timezone
import pandas as pd
import websockets

DERIV_WS_URL = "wss://ws.derivws.com/websockets/v3?app_id=1089"

SYMBOLS = [
    "R_10", "R_25", "R_50", "R_75", "R_100",
    "1HZ10V", "1HZ25V", "1HZ50V", "1HZ75V", "1HZ100V",
]

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "deriv_data")
DELAY = 0.3
GRANULARITY = 60

def p(*args, **kwargs):
    print(*args, **kwargs, flush=True)

def get_start_epoch():
    return int((datetime.now(timezone.utc) - timedelta(days=180)).timestamp())

def load_existing(symbol):
    path = os.path.join(OUTPUT_DIR, f"{symbol}.csv")
    if os.path.exists(path):
        df = pd.read_csv(path)
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        oldest = df["timestamp"].min()
        p(f"  Loaded existing {len(df)} rows for {symbol}, oldest: {oldest}")
        return df, int(oldest.timestamp())
    return None, None

def save_csv(symbol, rows):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, f"{symbol}.csv")
    if rows and "epoch" in rows[0]:
        for r in rows:
            r["timestamp"] = r.pop("epoch")
    df = pd.DataFrame(rows)
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s")
    df = df.sort_values("timestamp").drop_duplicates(subset="timestamp").reset_index(drop=True)
    df["symbol"] = symbol
    df.to_csv(path, index=False)
    p(f"  Saved {len(df)} rows to {path}")
    return df

async def download_symbol(symbol):
    p(f"\nDownloading {symbol}...")
    existing_df, existing_oldest = load_existing(symbol)
    all_rows = []
    start_epoch = get_start_epoch()

    if existing_df is not None:
        end = existing_oldest - 1
        p(f"  Resuming: fetching data before {datetime.fromtimestamp(existing_oldest, tz=timezone.utc)}")
    else:
        end = "latest"

    max_attempts = 5
    attempt = 0
    while attempt < max_attempts:
        try:
            async with websockets.connect(DERIV_WS_URL, ping_interval=30, close_timeout=10) as ws:
                while True:
                    req = {
                        "ticks_history": symbol,
                        "granularity": GRANULARITY,
                        "end": end,
                        "start": start_epoch,
                        "style": "candles",
                        "adjust_start_time": 1,
                    }
                    await ws.send(json.dumps(req))
                    resp = await asyncio.wait_for(ws.recv(), timeout=30)
                    data = json.loads(resp)

                    if "error" in data:
                        p(f"  Error for {symbol}: {data['error']['message']}")
                        return None

                    candles = data.get("candles", [])
                    if not candles:
                        p(f"  No more data for {symbol}")
                        break

                    all_rows.extend(candles)
                    oldest = candles[0]["epoch"]
                    newest = candles[-1]["epoch"]

                    p(f"  {symbol}: +{len(candles)} candles [{datetime.fromtimestamp(oldest, tz=timezone.utc)} -> {datetime.fromtimestamp(newest, tz=timezone.utc)}] total={len(all_rows)}")

                    if oldest <= start_epoch:
                        p(f"  Reached 6-month target for {symbol}")
                        break

                    end = oldest - 1
                    await asyncio.sleep(DELAY)
            break
        except (websockets.ConnectionClosed, asyncio.TimeoutError, OSError) as e:
            attempt += 1
            p(f"  Connection issue (attempt {attempt}/{max_attempts}): {e}")
            if attempt >= max_attempts:
                p(f"  Failed after {max_attempts} attempts")
                break
            await asyncio.sleep(2)

    if not all_rows and existing_df is None:
        p(f"  No data for {symbol}")
        return None

    if existing_df is not None:
        existing_rows = [{"epoch": int(r["timestamp"].timestamp()), "open": r["open"], "high": r["high"], "low": r["low"], "close": r["close"], "volume": r.get("volume", 0)} for _, r in existing_df.iterrows()]
        all_rows.extend(existing_rows)

    df = save_csv(symbol, all_rows)
    return df

async def main():
    p(f"Starting download at {datetime.now(timezone.utc)}")
    p(f"Target: 6 months back = {datetime.fromtimestamp(get_start_epoch(), tz=timezone.utc)}")
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    all_dfs = []
    for symbol in SYMBOLS:
        df = await download_symbol(symbol)
        if df is not None:
            all_dfs.append(df)

    if all_dfs:
        combined = pd.concat(all_dfs, ignore_index=True)
        combined_path = os.path.join(OUTPUT_DIR, "all_volatilities.csv")
        combined.to_csv(combined_path, index=False)
        p(f"\nCombined {len(combined)} rows saved to {combined_path}")
    p("\nDone!")

if __name__ == "__main__":
    asyncio.run(main())
