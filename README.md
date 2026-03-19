# OpsPulse - Internal Portfolio Tracking Dashboard

## What It Is

OpsPulse is a read-only internal dashboard for tracking portfolio positions, trade activity, and daily reports. It's designed as a simple, production-minded operations tool - not a trading platform, but a monitoring and reporting system.

**Purpose**: Track positions, view trade history, and generate daily reports for portfolio management.

## Why It Was Built

This project started as a tool to help track portfolio positions and trades. The goal was to build something:
- **Simple**: Easy to understand and explain in a 5-10 minute demo
- **Reliable**: Uses boring, proven technologies
- **Read-only**: No trading execution, just tracking and reporting
- **Internal**: Designed for operations teams, not end users

## Architecture Overview

```
OpsPulse/
├── backend/              # Python Flask API
│   ├── models.py        # Database models (SQLAlchemy)
│   ├── app.py           # Flask app entry point
│   ├── database.py      # DB initialization
│   ├── routes/          # API endpoints
│   │   ├── portfolio.py
│   │   ├── trades.py
│   │   └── reports.py
│   └── scripts/
│       ├── seed_data.py        # Sample data generator
│       └── price_fetcher.py    # Background price updater
├── frontend/            # React + TypeScript
│   └── src/
│       ├── components/  # React components
│       ├── api.ts       # API client
│       └── types.ts     # TypeScript types
└── portfolio.db         # SQLite database (created on first run)
```

### Technology Stack

- **Backend**: Python 3.9+, Flask, SQLAlchemy
- **Database**: SQLite (local file-based, simple setup)
- **Frontend**: React 19, TypeScript, Vite
- **API**: REST (no GraphQL)
- **Background Jobs**: Python script (can be cron'd or run continuously)

## Database Schema

### Tables

1. **`assets`** - Current portfolio positions
   - `symbol` (unique): Asset identifier (e.g., "BTC-USD", "AAPL")
   - `quantity`: Current holdings
   - `average_price`: Cost basis
   - `current_price`: Latest price (updated by background script)
   - `last_updated`: Timestamp

2. **`trades`** - Historical trade log (append-only)
   - `symbol`: Asset traded
   - `trade_type`: "BUY" or "SELL"
   - `quantity`, `price`: Trade details
   - `timestamp`: When trade occurred
   - `notes`: Optional context

3. **`price_snapshots`** - Historical price data
   - `symbol`, `price`, `timestamp`
   - `exposure_change_flagged`: Boolean flag for large changes (>10%)

### Design Decisions

- **Denormalized current_price**: Stored in `assets` for fast reads, updated by background script
- **Separate price_snapshots**: Keeps price history decoupled from positions
- **Simple schema**: Three tables are enough for core features
- **SQLite**: No external dependencies, works locally

## API Endpoints

All endpoints are prefixed with `/api`.

### Portfolio
- `GET /api/portfolio` - Get all positions
  - Query params: `symbol` (optional filter)
  - Returns: List of assets with current values and P&L

### Trades
- `GET /api/trades` - Get trade activity log
  - Query params: `symbol` (optional), `limit` (default: 100), `offset`
  - Returns: Chronological list of trades (newest first)

### Reports
- `GET /api/reports/daily` - Daily P&L summary
  - Query params: `date` (optional, default: today)
  - Returns: Daily summary + asset exposure breakdown
  
- `GET /api/reports/export` - Export report
  - Query params: `format` ("json" or "csv"), `date` (optional)
  - Returns: Downloadable file

### Health
- `GET /api/health` - Health check

## Setup Instructions (macOS)

### Prerequisites
- Python 3.9+ (check: `python3 --version`)
- Node.js 18+ (check: `node --version`)
- npm (comes with Node.js)

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment (if not exists):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Seed sample data:**
   ```bash
   python scripts/seed_data.py
   ```

5. **Start Flask server:**
   ```bash
   python app.py
   ```
   
   Server runs on `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm run dev
   ```
   
   Frontend runs on `http://localhost:5173` (or similar Vite port)

### Background Script (Optional)

The price fetcher updates asset prices periodically:

```bash
# One-time price update
cd backend
python scripts/price_fetcher.py

# Run continuously (updates every 5 minutes)
python scripts/price_fetcher.py --continuous

# Custom interval (e.g., 10 minutes = 600 seconds)
python scripts/price_fetcher.py --continuous --interval 600
```

**For production**, you might want to run this as a cron job:
```bash
# Add to crontab (runs every 5 minutes)
*/5 * * * * cd /path/to/OpsPulse/backend && /path/to/venv/bin/python scripts/price_fetcher.py
```

## Running the Application

1. **Terminal 1 - Backend:**
   ```bash
   cd backend
   source venv/bin/activate
   python app.py
   ```

2. **Terminal 2 - Frontend:**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Terminal 3 - Price Fetcher (optional):**
   ```bash
   cd backend
   source venv/bin/activate
   python scripts/price_fetcher.py --continuous
   ```

4. **Open browser:** `http://localhost:5173`

## Features

### Portfolio Overview
- View all current positions
- See total portfolio value and unrealized P&L
- Filter by asset symbol
- Real-time price updates (when background script runs)

### Trade Activity Log
- Chronological list of all trades
- Filter by symbol
- See buy/sell transactions with notes

### Daily Reports
- Daily P&L summary
- Asset exposure breakdown (percentage allocation)
- Export as JSON or CSV

### Background Monitoring
- Automatic price updates
- Large exposure change detection (>10% threshold)
- Price history snapshots

## Tradeoffs Made

### What We Chose

- **SQLite over PostgreSQL**: Simpler setup, no external DB required, sufficient for single-user/internal tool
- **Mock price API**: No external dependencies for demo; easy to swap with real API
- **Simple React components**: No complex state management (Redux); useState/useEffect is enough
- **Flask over FastAPI**: Team familiarity, simpler for basic REST APIs
- **File-based SQLite**: No connection pooling needed, works out of the box

### What We Skipped

- **Authentication**: Internal tool; add if needed for production
- **Real-time updates**: Polling is simpler than WebSockets for this use case
- **Advanced charts**: Tables are clearer for internal tools
- **Trading execution**: Explicitly out of scope (read-only dashboard)
- **Multiple portfolios**: Single portfolio is enough to demonstrate concepts

## Development Notes

### Adding Real Price Data

Replace `fetch_mock_price()` in `backend/scripts/price_fetcher.py` with real API calls:

```python
import requests

def fetch_real_price(symbol: str) -> float:
    # Example: Alpha Vantage API
    api_key = "YOUR_API_KEY"
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={api_key}"
    response = requests.get(url)
    data = response.json()
    return float(data['Global Quote']['05. price'])
```

### Database Location

Database file is created at: `backend/portfolio.db`

To reset the database:
```bash
rm backend/portfolio.db
python backend/scripts/seed_data.py
```

### Adding New Endpoints

1. Create route file in `backend/routes/`
2. Register blueprint in `backend/app.py`
3. Add API function in `frontend/src/api.ts`
4. Create component if needed

## Project Structure Rationale

- **`backend/models.py`**: All database models in one place for easy reference
- **`backend/routes/`**: One file per domain (portfolio, trades, reports)
- **`backend/scripts/`**: Standalone utilities (can run independently)
- **`frontend/src/components/`**: One component per feature
- **`frontend/src/api.ts`**: Centralized API client (easy to mock/test)

## Interview Talking Points

When explaining this project:

1. **Database Design**: "I chose a denormalized approach for current_price to optimize reads. Price snapshots are separate for historical analysis."

2. **API Design**: "REST endpoints follow standard conventions. Filtering and pagination are built in for scalability."

3. **Background Script**: "The price fetcher runs independently, updating prices and flagging anomalies. It's designed to be cron'd or run as a service."

4. **Frontend**: "Simple React components with TypeScript for type safety. No overengineering - just what's needed."

5. **Tradeoffs**: "SQLite instead of PostgreSQL because this is an internal tool. Mock prices to avoid external dependencies during demo."

## Troubleshooting

**Backend won't start:**
- Check Python version: `python3 --version` (need 3.9+)
- Activate venv: `source backend/venv/bin/activate`
- Install deps: `pip install -r backend/requirements.txt`

**Frontend can't connect to backend:**
- Ensure backend is running on port 5000
- Check CORS is enabled (it is by default)
- Verify `API_BASE_URL` in `frontend/src/api.ts`

**Database errors:**
- Run `python backend/scripts/seed_data.py` to initialize
- Check file permissions on `portfolio.db`

**Price fetcher errors:**
- Make sure database is initialized (run seed_data.py first)
- Check you have assets with quantity > 0

## License

Internal tool - use as needed.

## Next Steps (If Extending)

- Add authentication (Flask-JWT or session-based)
- Real price API integration
- Email/Slack alerts for large exposure changes
- Historical charts (using existing price_snapshots)
- Multi-portfolio support
- Docker containerization
- Unit tests (pytest for backend, Jest for frontend)

