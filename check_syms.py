import asyncio, json, sys, websockets

async def check_sym(sym):
    try:
        async with websockets.connect("wss://ws.derivws.com/websockets/v3?app_id=1089", ping_interval=30) as ws:
            req = json.dumps({"ticks_history": sym, "granularity": 60, "end": "latest", "start": 1000000000, "style": "candles", "adjust_start_time": 1})
            await ws.send(req)
            resp = await asyncio.wait_for(ws.recv(), timeout=10)
            data = json.loads(resp)
            if "error" in data:
                print(f"{sym}: NOT AVAILABLE - {data['error']['message']}")
            else:
                n = len(data.get("candles", []))
                print(f"{sym}: AVAILABLE ({n} candles)")
    except Exception as e:
        print(f"{sym}: ERROR - {e}")

async def main():
    for s in ["1HZ25V", "1HZ50V", "1HZ75V", "1HZ100V", "1HZ10V"]:
        await check_sym(s)

asyncio.run(main())
