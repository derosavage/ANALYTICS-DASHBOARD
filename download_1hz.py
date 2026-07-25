import asyncio, json, os
from datetime import datetime, timedelta, timezone
import pandas as pd
import websockets

SYMBOLS = ["1HZ25V", "1HZ50V", "1HZ75V", "1HZ100V"]
OUTPUT_DIR = r"C:\Users\Administrator\Documents\Default Project\deriv_data"
URL = "wss://ws.derivws.com/websockets/v3?app_id=1089"

async def get_one(sym):
    start = int((datetime.now(timezone.utc) - timedelta(days=180)).timestamp())
    end = "latest"
    all_c = []
    for attempt in range(5):
        try:
            async with websockets.connect(URL, ping_interval=30, close_timeout=10) as ws:
                while True:
                    req = json.dumps({"ticks_history": sym, "granularity": 60, "end": end, "start": start, "style": "candles", "adjust_start_time": 1})
                    await ws.send(req)
                    resp = await asyncio.wait_for(ws.recv(), timeout=15)
                    data = json.loads(resp)
                    if "error" in data:
                        print(f"{sym}: {data['error']['message']}")
                        return
                    candles = data.get("candles", [])
                    if not candles:
                        print(f"{sym}: done, {len(all_c)} total")
                        break
                    all_c.extend(candles)
                    o = candles[0]["epoch"]
                    print(f"{sym}: +{len(candles)} oldest={datetime.fromtimestamp(o, tz=timezone.utc)} total={len(all_c)}")
                    if o <= start:
                        break
                    end = o - 1
                    await asyncio.sleep(0.3)
            break
        except Exception as e:
            print(f"{sym}: attempt {attempt+1}/5 failed: {e}")
            await asyncio.sleep(3)
    if all_c:
        path = os.path.join(OUTPUT_DIR, f"{sym}.csv")
        rows = [{"timestamp": c["epoch"], "open": c["open"], "high": c["high"], "low": c["low"], "close": c["close"], "volume": c.get("volume", 0), "symbol": sym} for c in all_c]
        df = pd.DataFrame(rows)
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s")
        df = df.sort_values("timestamp").drop_duplicates(subset="timestamp").reset_index(drop=True)
        df.to_csv(path, index=False)
        print(f"{sym}: saved {len(df)} rows")

async def main():
    for s in SYMBOLS:
        print(f"\n--- {s} ---")
        await get_one(s)

asyncio.run(main())
