#!/usr/bin/env python3
"""
Background price fetcher and exposure monitor.

Why this design:
- Runs as a separate process (can be scheduled via cron or systemd)
- Fetches prices periodically and stores snapshots
- Detects large exposure changes (>10% threshold)
- Updates current_price in assets table for fast reads
- Can flag anomalies for review

Usage:
    python scripts/price_fetcher.py
    # Or run continuously:
    python scripts/price_fetcher.py --continuous
"""
import sys
import os
import time
import argparse
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from models import Asset, PriceSnapshot, SessionLocal
from sqlalchemy import desc


def fetch_mock_price(symbol: str, previous_price: float = None) -> float:
    """
    Mock price fetcher. In production, replace with real API call.
    
    Why mock:
    - No external dependencies for demo
    - Predictable for testing
    - Can be swapped with real API easily
    
    Real implementation would use:
    - Alpha Vantage, Yahoo Finance, or exchange APIs
    - Error handling and retries
    """
    # Simple mock: slight random variation from previous price
    import random
    
    if previous_price is None:
        # Initial price based on symbol
        base_prices = {
            'BTC-USD': 45000,
            'ETH-USD': 2500,
            'AAPL': 175,
            'GOOGL': 140,
            'TSLA': 250,
            'EURUSD': 1.08,
            'GBPUSD': 1.27
        }
        base = base_prices.get(symbol, 100)
    else:
        base = previous_price
    
    # Random walk: -2% to +2% change
    change_pct = random.uniform(-0.02, 0.02)
    return round(base * (1 + change_pct), 2)


def check_exposure_changes(db, symbol: str, new_price: float, threshold_pct: float = 10.0):
    """
    Check if price change represents a large exposure shift.
    
    Compares latest snapshot to previous one. Flags if change > threshold.
    """
    # Get latest snapshot
    latest = db.query(PriceSnapshot).filter(
        PriceSnapshot.symbol == symbol
    ).order_by(desc(PriceSnapshot.timestamp)).first()
    
    if latest:
        change_pct = abs((new_price - latest.price) / latest.price) * 100
        if change_pct > threshold_pct:
            print(f"⚠️  Large exposure change detected for {symbol}: {change_pct:.2f}%")
            return True
    return False


def update_prices():
    """Fetch prices for all assets and update database."""
    db = SessionLocal()
    
    try:
        # Get all assets with positions
        assets = db.query(Asset).filter(Asset.quantity > 0).all()
        
        if not assets:
            print("No assets in portfolio. Run seed_data.py first.")
            return
        
        print(f"Fetching prices for {len(assets)} assets...")
        
        for asset in assets:
            # Get previous price snapshot
            previous_snapshot = db.query(PriceSnapshot).filter(
                PriceSnapshot.symbol == asset.symbol
            ).order_by(desc(PriceSnapshot.timestamp)).first()
            
            previous_price = previous_snapshot.price if previous_snapshot else None
            
            # Fetch new price
            new_price = fetch_mock_price(asset.symbol, previous_price)
            
            # Check for exposure changes
            flagged = check_exposure_changes(db, asset.symbol, new_price)
            
            # Create price snapshot
            snapshot = PriceSnapshot(
                symbol=asset.symbol,
                price=new_price,
                exposure_change_flagged=flagged
            )
            db.add(snapshot)
            
            # Update asset current_price for fast reads
            asset.current_price = new_price
            asset.last_updated = datetime.utcnow()
            
            print(f"  {asset.symbol}: ${new_price:.2f}" + (" ⚠️" if flagged else ""))
        
        db.commit()
        print("✓ Prices updated successfully")
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error updating prices: {e}")
        raise
    finally:
        db.close()


def run_continuous(interval_seconds: int = 300):
    """
    Run price fetcher continuously at specified interval.
    
    Why this approach:
    - Simple and reliable
    - Can be run as a background service
    - No complex scheduling dependencies
    """
    print(f"Starting continuous price fetcher (interval: {interval_seconds}s)")
    print("Press Ctrl+C to stop")
    
    try:
        while True:
            update_prices()
            print(f"Waiting {interval_seconds} seconds until next update...\n")
            time.sleep(interval_seconds)
    except KeyboardInterrupt:
        print("\nStopping price fetcher...")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Fetch prices and monitor exposure')
    parser.add_argument(
        '--continuous',
        action='store_true',
        help='Run continuously at 5-minute intervals'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=300,
        help='Interval in seconds for continuous mode (default: 300)'
    )
    
    args = parser.parse_args()
    
    if args.continuous:
        run_continuous(args.interval)
    else:
        update_prices()

