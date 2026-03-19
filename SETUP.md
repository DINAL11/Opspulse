# Quick Setup Guide

## Step 1: Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python scripts/seed_data.py
python app.py
```

Backend should now be running on `http://localhost:5000`

## Step 2: Frontend Setup

In a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend should now be running on `http://localhost:5173`

## Step 3: (Optional) Start Price Fetcher

In another terminal:

```bash
cd backend
source venv/bin/activate
python scripts/price_fetcher.py --continuous
```

This will update prices every 5 minutes.

## Verify It Works

1. Open `http://localhost:5173` in your browser
2. You should see the dashboard with:
   - Portfolio tab showing 6 sample assets
   - Trades tab showing historical trades
   - Reports tab with daily summary

## Troubleshooting

- **Backend port 5000 in use?** Change port in `backend/app.py`
- **Frontend can't connect?** Make sure backend is running first
- **No data showing?** Run `python backend/scripts/seed_data.py` again
- **Database errors?** Delete `backend/portfolio.db` and re-run seed_data.py

