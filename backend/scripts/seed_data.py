#!/usr/bin/env python3
"""
Seed sample data for demo purposes.

Why sample data:
- Enables immediate demo without manual data entry
- Shows realistic portfolio scenarios
- Demonstrates all features working together
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models import Asset, Trade, SessionLocal, init_db


def seed_data():
    """Create sample portfolio and trade data."""
    # Initialize database
    init_db()
    db = SessionLocal()
    
    try:
        # Clear existing data (for fresh seed)
        db.query(Trade).delete()
        db.query(Asset).delete()
        db.commit()
        
        # Sample assets (portfolio positions)
        sample_assets = [
            {'symbol': 'BTC-USD', 'quantity': 0.5, 'average_price': 42000},
            {'symbol': 'ETH-USD', 'quantity': 10, 'average_price': 2400},
            {'symbol': 'AAPL', 'quantity': 50, 'average_price': 170},
            {'symbol': 'GOOGL', 'quantity': 25, 'average_price': 135},
            {'symbol': 'TSLA', 'quantity': 30, 'average_price': 245},
            {'symbol': 'EURUSD', 'quantity': 10000, 'average_price': 1.0850},
        ]
        
        print("Creating portfolio positions...")
        for asset_data in sample_assets:
            asset = Asset(
                symbol=asset_data['symbol'],
                quantity=asset_data['quantity'],
                average_price=asset_data['average_price'],
                current_price=asset_data['average_price'] * random.uniform(0.95, 1.05)  # ±5% initial variance
            )
            db.add(asset)
            print(f"  Added {asset.symbol}: {asset.quantity} @ ${asset.average_price}")
        
        # Sample trades (last 30 days)
        print("\nCreating trade history...")
        base_date = datetime.utcnow()
        
        # Generate trades for each asset
        trade_samples = [
            # BTC trades
            {'symbol': 'BTC-USD', 'type': 'BUY', 'qty': 0.2, 'price': 40000, 'days_ago': 25, 'notes': 'Initial position'},
            {'symbol': 'BTC-USD', 'type': 'BUY', 'qty': 0.3, 'price': 44000, 'days_ago': 15, 'notes': 'DCA'},
            {'symbol': 'ETH-USD', 'type': 'BUY', 'qty': 5, 'price': 2300, 'days_ago': 28, 'notes': None},
            {'symbol': 'ETH-USD', 'type': 'BUY', 'qty': 5, 'price': 2500, 'days_ago': 12, 'notes': None},
            {'symbol': 'AAPL', 'type': 'BUY', 'qty': 20, 'price': 165, 'days_ago': 20, 'notes': 'Long-term hold'},
            {'symbol': 'AAPL', 'type': 'BUY', 'qty': 30, 'price': 175, 'days_ago': 5, 'notes': None},
            {'symbol': 'GOOGL', 'type': 'BUY', 'qty': 25, 'price': 132, 'days_ago': 18, 'notes': None},
            {'symbol': 'TSLA', 'type': 'BUY', 'qty': 15, 'price': 240, 'days_ago': 22, 'notes': None},
            {'symbol': 'TSLA', 'type': 'BUY', 'qty': 15, 'price': 250, 'days_ago': 8, 'notes': 'Added on dip'},
            {'symbol': 'EURUSD', 'type': 'BUY', 'qty': 10000, 'price': 1.0800, 'days_ago': 14, 'notes': 'Forex position'},
            {'symbol': 'BTC-USD', 'type': 'SELL', 'qty': 0.1, 'price': 46000, 'days_ago': 3, 'notes': 'Take profit'},
        ]
        
        for trade_data in trade_samples:
            trade_date = base_date - timedelta(days=trade_data['days_ago'])
            trade = Trade(
                symbol=trade_data['symbol'],
                trade_type=trade_data['type'],
                quantity=trade_data['qty'],
                price=trade_data['price'],
                timestamp=trade_date,
                notes=trade_data['notes']
            )
            db.add(trade)
        
        db.commit()
        print(f"  Created {len(trade_samples)} historical trades")
        print("\n✓ Sample data seeded successfully!")
        print("\nNext steps:")
        print("  1. Start Flask: python backend/app.py")
        print("  2. Update prices: python backend/scripts/price_fetcher.py")
        print("  3. Start frontend: cd frontend && npm run dev")
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error seeding data: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()

