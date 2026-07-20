# Trading Analytics Dashboard

Professional-grade trading performance analytics platform. Upload trade data and get 20+ institutional-grade metrics and interactive visualizations.

## Stack

- **Frontend**: React 18, Vite, TypeScript, Tailwind CSS, Plotly.js
- **Backend**: FastAPI, Pandas, NumPy, SciPy
- **Formats**: CSV, Excel (.xlsx), JSON, Parquet

## 20 Analytics Features

| # | Feature | Description |
|---|---------|-------------|
| 1 | **Equity Curve** | Account growth over time with starting/ending balance, net profit, ROI, CAGR |
| 2 | **PnL Curve** | Cumulative profit/loss over time |
| 3 | **Drawdown** | Max/average drawdown with recovery time |
| 4 | **Trade Distribution** | Histogram of trade returns - detect fat tails |
| 5 | **Win/Loss Pie** | Win rate breakdown |
| 6 | **Profit by Month** | Monthly PnL bar chart |
| 7 | **Profit by Symbol** | Performance per trading pair |
| 8 | **Profit by Strategy** | Performance per strategy/setup |
| 9 | **Long vs Short** | Side-by-side long/short performance |
| 10 | **Holding Time** | Distribution of trade durations |
| 11 | **Hour of Day** | Performance by trading hour |
| 12 | **Day of Week** | Performance by weekday |
| 13 | **Risk/Reward Scatter** | Each trade plotted by risk vs reward |
| 14 | **Underwater Chart** | Drawdown from peak equity |
| 15 | **Rolling Sharpe** | Sharpe ratio over time |
| 16 | **Consecutive Streaks** | Longest win/loss streaks |
| 17 | **Trade Timeline** | Entry/exit prices plotted |
| 18 | **Heatmap** | PnL by day x hour and month x hour |
| 19 | **Monte Carlo Simulation** | 1000+ randomized simulations, survival probability, VaR |
| 20 | **Key Metrics Panel** | 17 key metrics at a glance |

## Quick Start

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8765
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**, upload a trade file, and explore the dashboard.

## Project Structure

```
backend/
  app/
    main.py                # FastAPI entry point
    api/                   # Upload & analysis endpoints
    services/              # Analytics, charts, Monte Carlo, risk
    metrics/               # Performance, drawdown, sharpe, timing, etc.
    models/                # Pydantic models
    utils/                 # Preprocessing & column detection

frontend/
  src/
    components/            # 21 chart & metric components
    pages/                 # Upload & Dashboard pages
    api/                   # Axios client
    store/                 # Zustand state management
    lib/                   # Utility functions
```

## Expected Columns

The system auto-detects common column names. At minimum, provide a **PnL** column. Recommended columns:

- `timestamp` / `date` - Trade time
- `pnl` / `profit` - Trade profit/loss
- `symbol` / `pair` - Trading instrument
- `side` / `direction` - Long/Short
- `strategy` / `setup` - Strategy name
- `entry_price` / `exit_price` - Trade prices
- `quantity` / `size` - Position size
