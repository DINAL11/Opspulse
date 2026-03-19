# Development Order - Step by Step

This document shows exactly what to build first, second, third, etc., and why.

## Phase 1: Backend Foundation

### 1. Start Here: `backend/models.py`
**Why First**: Everything else needs to know what data we're storing.

**What to write**:
- Import SQLAlchemy
- Define `Base` (database foundation)
- Create `Asset` class (portfolio positions)
- Create `Trade` class (trade history)
- Create `PriceSnapshot` class (price history)
- Set up database connection (`get_db()`)

**Test**: You can't really test yet, but you can import it to check for syntax errors:
```bash
cd backend
python -c "from models import Asset; print('OK')"
```

---

### 2. Next: `backend/database.py`
**Why Second**: We need to initialize the database before we can use it.

**What to write**:
- Import `init_db` from models
- Create `setup_database()` function

**Test**:
```bash
python -c "from database import setup_database; setup_database(); print('DB created')"
```
Check: `portfolio.db` file should appear in `backend/` folder

---

### 3. Then: `backend/requirements.txt`
**Why Third**: We need to list dependencies before we can install them.

**What to write**:
```
Flask==3.1.2
flask-cors==6.0.2
SQLAlchemy==2.0.45
```

**Test**:
```bash
pip install -r requirements.txt
```

---

## Phase 2: API Endpoints

### 4. Create: `backend/routes/portfolio.py`
**Why Fourth**: First API endpoint - simplest one (just reading data).

**What to write**:
- Import Flask Blueprint
- Create `portfolio_bp` blueprint
- Write `get_portfolio()` function that:
  - Gets database session
  - Queries Asset table
  - Calculates totals
  - Returns JSON

**Test**: Can't test yet - needs Flask app running

---

### 5. Create: `backend/routes/trades.py`
**Why Fifth**: Similar to portfolio, just different data.

**What to write**:
- Similar structure to portfolio.py
- Query Trade table instead
- Order by timestamp descending

---

### 6. Create: `backend/routes/reports.py`
**Why Sixth**: Most complex endpoint - needs calculations.

**What to write**:
- Daily report endpoint (calculates P&L, exposure)
- Export endpoint (JSON/CSV generation)

---

### 7. Create: `backend/app.py`
**Why Seventh**: Now we tie all routes together.

**What to write**:
- Import Flask
- Import all route blueprints
- Create Flask app
- Register blueprints
- Enable CORS
- Add health check endpoint
- Start server

**Test**:
```bash
python app.py
```
You should see: "Running on http://127.0.0.1:5001"
Test endpoint: `curl http://localhost:5001/api/health`

---

## Phase 3: Sample Data

### 8. Create: `backend/scripts/seed_data.py`
**Why Eighth**: We need data to display!

**What to write**:
- Import models
- Create sample assets (BTC, AAPL, etc.)
- Create sample trades
- Insert into database

**Test**:
```bash
python scripts/seed_data.py
```
Check: Database should have 6 assets and 11 trades

---

## Phase 4: Background Scripts

### 9. Create: `backend/scripts/price_fetcher.py`
**Why Ninth**: Automation - updates prices automatically.

**What to write**:
- Function to fetch prices (mock for now)
- Function to update database
- Function to check for large changes
- Main script logic

**Test**:
```bash
python scripts/price_fetcher.py
```
Check: `current_price` in assets table should update

---

## Phase 5: Frontend Foundation

### 10. Create: `frontend/package.json`
**Why Tenth**: Need to list frontend dependencies.

**What to write**:
- React, TypeScript, Vite
- axios (for HTTP requests)
- Dev dependencies

**Test**:
```bash
cd frontend
npm install
```

---

### 11. Create: `frontend/src/types.ts`
**Why Eleventh**: TypeScript needs type definitions.

**What to write**:
- `Asset` interface
- `Trade` interface
- `PortfolioResponse` interface
- `TradesResponse` interface
- `DailyReport` interface

**Test**: TypeScript compiler will check it when you build

---

### 12. Create: `frontend/src/api.ts`
**Why Twelfth**: Components need this to talk to backend.

**What to write**:
- axios instance with base URL
- `portfolioAPI.getPortfolio()`
- `tradesAPI.getTrades()`
- `reportsAPI.getDailyReport()`
- `reportsAPI.exportReport()`

**Test**: Can't test without components yet

---

## Phase 6: Frontend Components

### 13. Create: `frontend/src/components/Portfolio.tsx`
**Why Thirteenth**: First page users see.

**What to write**:
- useState hooks for data, loading, error
- useEffect to fetch data on mount
- JSX to render table
- Filter input
- Refresh button

**Test**: Need App.tsx to render it

---

### 14. Create: `frontend/src/components/TradeLog.tsx`
**Why Fourteenth**: Second page.

**What to write**:
- Similar structure to Portfolio
- Display trades instead of assets
- Add trade type badges (BUY/SELL)

---

### 15. Create: `frontend/src/components/Reports.tsx`
**Why Fifteenth**: Third page.

**What to write**:
- Display daily summary
- Show exposure breakdown
- Export buttons (JSON/CSV)

---

### 16. Create: `frontend/src/App.tsx`
**Why Sixteenth**: Main container that holds everything.

**What to write**:
- Import all components
- Tab navigation state
- Render header
- Render tabs
- Render active component based on tab

**Test**: Need main.tsx to bootstrap it

---

### 17. Create: `frontend/src/App.css`
**Why Seventeenth**: Make it look good.

**What to write**:
- Global styles
- Component styles
- Table styles
- Button styles
- Colors, gradients, shadows

---

### 18. Create: `frontend/src/main.tsx`
**Why Last**: Entry point that starts React.

**What to write**:
- Import React and ReactDOM
- Import App component
- Render App to DOM

**Test**:
```bash
npm run dev
```
Should start dev server and open browser

---

## Testing Order

### Backend Testing:
1. ✅ Models: Import test
2. ✅ Database: Create DB test
3. ✅ Routes: Start Flask, test each endpoint:
   ```bash
   curl http://localhost:5001/api/portfolio
   curl http://localhost:5001/api/trades
   curl http://localhost:5001/api/reports/daily
   ```
4. ✅ Seed data: Run script, check database
5. ✅ Price fetcher: Run script, check prices updated

### Frontend Testing:
1. ✅ Types: TypeScript compilation
2. ✅ API: Mock data test (or wait for backend)
3. ✅ Components: Render test (check browser)
4. ✅ Integration: Full flow test (frontend → backend → database)

---

## Common Issues & When They Appear

### Issue 1: "Module not found"
**When**: Importing before file exists
**Fix**: Create the file in the correct order

### Issue 2: "Table doesn't exist"
**When**: Using database before running `init_db()`
**Fix**: Run `setup_database()` first

### Issue 3: "Empty data"
**When**: Frontend loads but no data shows
**Fix**: Run `seed_data.py` to populate database

### Issue 4: "CORS error"
**When**: Frontend can't connect to backend
**Fix**: Make sure `CORS(app)` is in `app.py`

### Issue 5: "Port already in use"
**When**: Flask can't start
**Fix**: Change port in `app.py` or kill process using port 5001

---

## Quick Reference: File Dependencies

```
models.py
  ↓
database.py, routes/*.py, scripts/*.py
  ↓
app.py
  ↓
(Backend complete)
  ↓
types.ts
  ↓
api.ts
  ↓
components/*.tsx
  ↓
App.tsx
  ↓
main.tsx
  ↓
(Full stack complete!)
```

---

## The Minimal "Hello World" Version

Want to build the absolute minimum first?

1. `models.py` - Just the Asset model
2. `database.py` - Setup function
3. `app.py` - One route returning hardcoded data
4. `main.tsx` - Render simple text
5. `App.tsx` - Show hardcoded text

Then expand from there!

---

## Summary

**Backend First, Then Frontend:**
- Backend = Data and logic
- Frontend = Display and interaction

**Foundation First, Features Later:**
- Models → Routes → App
- Types → API → Components → App

**Test As You Go:**
- Each phase should work before moving to next
- Don't build everything then test at the end

**This order ensures:**
- No "undefined" errors
- Each piece builds on previous
- Easy to test incrementally
- Clear understanding of dependencies

