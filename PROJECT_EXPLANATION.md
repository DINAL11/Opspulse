# OpsPulse Project - Complete Explanation

## What Is This Project?

**OpsPulse** is a **read-only dashboard** that helps track investment portfolios. Think of it like a **financial tracking app** that shows:
- What assets you own (stocks, crypto, forex)
- How much they're worth right now
- Your profit/loss on each investment
- A history of all your trades
- Daily reports showing your portfolio performance

**Key Point**: It's **read-only** - you can't buy or sell through it. It just **shows information** about your investments.

---

## Why Was It Built?

Imagine you're trading stocks/crypto and you want to:
- See all your positions in one place
- Know if you're making or losing money
- Keep track of every trade you made
- Get daily summaries of your portfolio

That's what OpsPulse does. It's like having a **personal finance dashboard** that automatically updates and organizes your trading data.

---

## How Does It Work? (The Big Picture)

```
┌─────────────┐         ┌─────────────┐         ┌─────────────┐
│   Browser   │  ────>  │  React App  │  ────>  │ Flask API   │
│  (You see)  │  <────  │  (Frontend) │  <────  │  (Backend)  │
└─────────────┘         └─────────────┘         └─────────────┘
                                                       │
                                                       ▼
                                                ┌─────────────┐
                                                │   SQLite    │
                                                │  Database   │
                                                │ (Stores all)│
                                                └─────────────┘
```

1. **You open the website** in your browser
2. **React frontend** displays the dashboard
3. **React asks Flask backend** for data
4. **Flask reads from SQLite database** and sends data back
5. **React displays the data** in a nice table/format

---

## When/Where Is It Used?

- **Development**: Runs on your Mac (localhost)
- **Backend**: `http://localhost:5001` (Flask server)
- **Frontend**: `http://localhost:5173` (React app)
- **Database**: `backend/portfolio.db` (SQLite file on your computer)

---

## Step-by-Step: Building From Scratch

### PHASE 1: Backend Foundation (Python/Flask)

#### Step 1: Database Models (`backend/models.py`)
**Purpose**: Define what data we store (the "shapes" of our data)

**What we define**:
- `Asset` - Current portfolio positions (what you own)
- `Trade` - Historical trades (buy/sell records)
- `PriceSnapshot` - Price history over time

**Why first**: Everything else needs to know what data structure we're using.

**Key code**:
```python
class Asset(Base):
    symbol = "BTC-USD"  # What asset
    quantity = 0.5      # How much you own
    average_price = 42000  # What you paid
    current_price = 45000  # What it's worth now
```

---

#### Step 2: Database Setup (`backend/database.py`)
**Purpose**: Initialize the database file

**What it does**:
- Creates `portfolio.db` SQLite file if it doesn't exist
- Creates all the tables (assets, trades, price_snapshots)

**Why next**: Before we can store anything, we need the database structure.

---

#### Step 3: Seed Data Script (`backend/scripts/seed_data.py`)
**Purpose**: Create sample data for testing/demo

**What it does**:
- Creates fake portfolio positions (BTC, AAPL, etc.)
- Creates fake trade history
- Populates the database so we have data to display

**Why important**: Without data, the dashboard would be empty!

**When to run**: Once, before starting the app for the first time.

---

#### Step 4: API Routes (Backend Endpoints)

**4a. Portfolio Route** (`backend/routes/portfolio.py`)
**Purpose**: Handle requests for portfolio data

**What it does**:
- When frontend asks: "Show me my portfolio"
- Queries database for all assets
- Calculates total value, profit/loss
- Returns JSON data

**Example endpoint**: `GET /api/portfolio`

---

**4b. Trades Route** (`backend/routes/trades.py`)
**Purpose**: Handle requests for trade history

**What it does**:
- When frontend asks: "Show me my trades"
- Queries database for all trades
- Returns them in chronological order

**Example endpoint**: `GET /api/trades?symbol=BTC-USD`

---

**4c. Reports Route** (`backend/routes/reports.py`)
**Purpose**: Handle requests for daily reports and exports

**What it does**:
- Calculates daily P&L summary
- Breaks down exposure by asset
- Can export data as JSON or CSV

**Example endpoints**: 
- `GET /api/reports/daily`
- `GET /api/reports/export?format=csv`

---

#### Step 5: Main Flask App (`backend/app.py`)
**Purpose**: The "orchestrator" that ties everything together

**What it does**:
1. Creates Flask application
2. Registers all the route blueprints (portfolio, trades, reports)
3. Enables CORS (so React can talk to it)
4. Starts the web server on port 5001

**Why last in backend**: It needs all the routes and models to exist first.

**Flow**:
```
Request comes in → Flask checks route → Calls appropriate route function → Returns data
```

---

### PHASE 2: Background Scripts (Automation)

#### Step 6: Price Fetcher (`backend/scripts/price_fetcher.py`)
**Purpose**: Automatically update asset prices

**What it does**:
1. Runs every 5 minutes (or continuously)
2. Fetches current price for each asset
3. Updates `current_price` in database
4. Stores price snapshot for history
5. Flags large price changes (>10%)

**Why separate**: Runs independently, doesn't slow down the web server.

**When it runs**: 
- Manually: `python scripts/price_fetcher.py`
- Continuously: `python scripts/price_fetcher.py --continuous`

---

### PHASE 3: Frontend (React/TypeScript)

#### Step 7: TypeScript Types (`frontend/src/types.ts`)
**Purpose**: Define what data structures the frontend expects

**What we define**:
- `Asset` type - What an asset object looks like
- `Trade` type - What a trade object looks like
- `PortfolioResponse` - What the API returns

**Why first**: TypeScript needs to know data shapes for type checking.

---

#### Step 8: API Client (`frontend/src/api.ts`)
**Purpose**: All functions that talk to the backend

**What it does**:
- `portfolioAPI.getPortfolio()` - Fetches portfolio data
- `tradesAPI.getTrades()` - Fetches trade data
- `reportsAPI.getDailyReport()` - Fetches report data

**Why next**: Components need these functions to get data.

**Example**:
```typescript
portfolioAPI.getPortfolio() 
  → Makes HTTP request to http://localhost:5001/api/portfolio
  → Returns portfolio data
```

---

#### Step 9: React Components

**9a. Portfolio Component** (`frontend/src/components/Portfolio.tsx`)
**Purpose**: Display portfolio overview page

**What it does**:
1. Calls `portfolioAPI.getPortfolio()` when page loads
2. Displays data in a table
3. Shows summary (total value, P&L)
4. Allows filtering by symbol

**How it works**:
```typescript
useEffect(() => {
  fetchPortfolio();  // Get data from API
}, []);

// Display data in table
return <table>...</table>
```

---

**9b. Trade Log Component** (`frontend/src/components/TradeLog.tsx`)
**Purpose**: Display trade history page

**What it does**:
1. Calls `tradesAPI.getTrades()` when page loads
2. Displays trades in chronological table
3. Shows buy/sell badges
4. Allows filtering by symbol

---

**9c. Reports Component** (`frontend/src/components/Reports.tsx`)
**Purpose**: Display daily reports page

**What it does**:
1. Calls `reportsAPI.getDailyReport()` when page loads
2. Shows daily summary (P&L, trade count)
3. Shows exposure breakdown
4. Provides export buttons (JSON/CSV)

---

#### Step 10: Main App Component (`frontend/src/App.tsx`)
**Purpose**: The "shell" that contains everything

**What it does**:
1. Renders header with title
2. Renders navigation tabs (Portfolio, Trade Log, Reports)
3. Shows the active component based on selected tab
4. Handles tab switching

**Why last**: It needs all components to exist first.

**Flow**:
```
App renders → User clicks "Portfolio" tab → App shows Portfolio component
```

---

#### Step 11: Styling (`frontend/src/App.css`)
**Purpose**: Make everything look good

**What it does**:
- Defines colors, fonts, spacing
- Creates gradient backgrounds
- Styles tables, buttons, cards
- Makes it visually appealing

---

#### Step 12: Entry Point (`frontend/src/main.tsx`)
**Purpose**: The starting point that React needs

**What it does**:
1. Renders the App component
2. Attaches it to the HTML page
3. Starts React

**Very simple**:
```typescript
ReactDOM.render(<App />, document.getElementById('root'))
```

---

## How Everything Connects Together

### Complete Data Flow Example:

**User wants to see portfolio:**

1. **User opens browser** → Goes to `http://localhost:5173`
2. **React loads** → `main.tsx` renders `App.tsx`
3. **App shows Portfolio tab** → Renders `Portfolio.tsx` component
4. **Portfolio component loads** → Calls `portfolioAPI.getPortfolio()`
5. **API client** → Makes HTTP GET to `http://localhost:5001/api/portfolio`
6. **Flask receives request** → Routes to `routes/portfolio.py`
7. **Portfolio route** → Queries database using `models.Asset`
8. **Database** → Returns asset data from `portfolio.db`
9. **Route calculates** → Total value, P&L for each asset
10. **Route returns JSON** → `{assets: [...], summary: {...}}`
11. **API client receives** → Returns data to Portfolio component
12. **Component renders** → Displays beautiful table with data
13. **User sees portfolio** → On their screen!

---

### File Creation Order (The Right Way):

```
BACKEND:
1. models.py              → Define data structures
2. database.py            → Database initialization
3. routes/portfolio.py    → Portfolio API endpoint
4. routes/trades.py       → Trades API endpoint
5. routes/reports.py      → Reports API endpoint
6. app.py                 → Main Flask app (ties it all together)
7. scripts/seed_data.py   → Sample data
8. scripts/price_fetcher.py → Background automation

FRONTEND:
1. types.ts               → TypeScript type definitions
2. api.ts                 → API client functions
3. components/Portfolio.tsx → Portfolio page
4. components/TradeLog.tsx  → Trade log page
5. components/Reports.tsx   → Reports page
6. App.tsx                → Main app shell
7. App.css                → Styling
8. main.tsx               → React entry point
```

---

## Key Technologies Explained Simply

### Backend (Python Flask)
- **Flask**: Web framework - handles HTTP requests/responses
- **SQLAlchemy**: ORM - makes database queries easier
- **SQLite**: Database - stores all data in a file

### Frontend (React TypeScript)
- **React**: JavaScript library - builds interactive UI
- **TypeScript**: JavaScript with types - catches errors early
- **Vite**: Build tool - runs development server, bundles code

### How They Talk
- **REST API**: Backend exposes URLs like `/api/portfolio`
- **HTTP**: Frontend sends GET/POST requests
- **JSON**: Data format they exchange

---

## Real-World Analogy

Think of OpsPulse like a **restaurant**:

- **Database (SQLite)**: The **kitchen pantry** - stores all ingredients (data)
- **Backend (Flask)**: The **kitchen** - prepares food (processes requests)
- **API Routes**: Different **stations** (grill, salad, dessert) - each handles specific requests
- **Frontend (React)**: The **dining room** - where customers (users) sit and see menus (UI)
- **Components**: Different **menus** (portfolio, trades, reports)
- **API Client**: The **waiter** - takes orders from dining room, brings to kitchen, returns with food

---

## Summary

**What**: A portfolio tracking dashboard
**How**: React frontend talks to Flask backend, which reads from SQLite database
**Why**: To track investments and see portfolio performance easily
**When**: Run locally on your Mac during development

**The flow**: 
```
User → React → Flask → Database → Process → Return → Display
```

**Key files**:
- `models.py` - Data shapes
- `app.py` - Backend orchestrator
- `routes/*.py` - API endpoints
- `App.tsx` - Frontend orchestrator
- `components/*.tsx` - UI pages
- `api.ts` - Frontend-backend bridge

Everything connects through **HTTP requests** and **JSON data**!

