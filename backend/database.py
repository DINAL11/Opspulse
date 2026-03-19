"""
Database initialization and utility functions.

Why separate from models.py:
- Cleaner separation of concerns
- Database connection management
- Can be imported without initializing models
"""
from models import init_db, SessionLocal

def setup_database():
    """Initialize database on first run."""
    init_db()
    print("Database initialized successfully.")

