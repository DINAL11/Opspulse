"""
Database models for OpsPulse portfolio tracking dashboard.

Design decisions:
- Using SQLAlchemy ORM for type safety and maintainability
- Simple schema with 3 core tables: assets, trades, price_snapshots
- Denormalized some fields (like current_price in assets) for performance
- Timestamps for audit trail
- Notes field for optional trade context
"""
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()


class Asset(Base):
    """
    Represents a portfolio position (current holdings).
    
    Why this design:
    - Stores current quantity and average price (not derived from trades)
    - Denormalizes current_price for fast reads (updated by background script)
    - Symbol is unique - one row per asset in portfolio
    """
    __tablename__ = 'assets'
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), unique=True, nullable=False, index=True)  # e.g., "BTC-USD", "AAPL"
    quantity = Column(Float, nullable=False, default=0.0)  # Current holdings
    average_price = Column(Float, nullable=False)  # Average cost basis
    current_price = Column(Float, nullable=True)  # Latest price from snapshots
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dict for JSON serialization."""
        total_value = self.quantity * (self.current_price or self.average_price)
        unrealized_pnl = (self.current_price - self.average_price) * self.quantity if self.current_price else 0
        
        return {
            'id': self.id,
            'symbol': self.symbol,
            'quantity': self.quantity,
            'average_price': self.average_price,
            'current_price': self.current_price,
            'total_value': round(total_value, 2),
            'unrealized_pnl': round(unrealized_pnl, 2),
            'last_updated': self.last_updated.isoformat() if self.last_updated else None
        }


class Trade(Base):
    """
    Historical trade activity log.
    
    Why this design:
    - Immutable record of all trades (append-only)
    - Stores both buy and sell trades
    - Notes field for context (e.g., "Stop loss", "Take profit")
    - Timestamp for chronological ordering
    """
    __tablename__ = 'trades'
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), nullable=False, index=True)
    trade_type = Column(String(10), nullable=False)  # "BUY" or "SELL"
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    notes = Column(Text, nullable=True)  # Optional context
    
    def to_dict(self):
        """Convert to dict for JSON serialization."""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'trade_type': self.trade_type,
            'quantity': self.quantity,
            'price': self.price,
            'timestamp': self.timestamp.isoformat(),
            'notes': self.notes
        }


class PriceSnapshot(Base):
    """
    Historical price data for monitoring and reporting.
    
    Why this design:
    - Stores periodic snapshots (created by background script)
    - Enables exposure change detection over time
    - Can be used for historical charts/reports
    - Separate table keeps price history decoupled from current positions
    """
    __tablename__ = 'price_snapshots'
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), nullable=False, index=True)
    price = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    exposure_change_flagged = Column(Boolean, default=False)  # Flag for large changes
    
    def to_dict(self):
        """Convert to dict for JSON serialization."""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'price': self.price,
            'timestamp': self.timestamp.isoformat(),
            'exposure_change_flagged': self.exposure_change_flagged
        }


# Database setup
DATABASE_URL = "sqlite:///./portfolio.db"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database tables. Call this once at startup."""
    Base.metadata.create_all(bind=engine)
    return engine


def get_db():
    """Get database session. Returns session that should be closed by caller."""
    return SessionLocal()

