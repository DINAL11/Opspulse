"""
Trade Activity API endpoints.

Endpoints:
- GET /api/trades - Get all trades (with optional filtering)
"""
from flask import Blueprint, jsonify, request
from models import Trade, get_db
from sqlalchemy.orm import Session
from sqlalchemy import desc

trades_bp = Blueprint('trades', __name__)


@trades_bp.route('/api/trades', methods=['GET'])
def get_trades():
    """
    Get trade activity log.
    
    Query params:
    - symbol (optional): Filter by asset symbol
    - limit (optional): Limit number of results (default: 100)
    - offset (optional): Pagination offset
    
    Returns chronological list of trades (newest first).
    """
    db: Session = get_db()
    
    try:
        symbol_filter = request.args.get('symbol', None)
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        
        query = db.query(Trade)
        
        if symbol_filter:
            query = query.filter(Trade.symbol.ilike(f'%{symbol_filter}%'))
        
        # Order by timestamp descending (newest first)
        trades = query.order_by(desc(Trade.timestamp)).limit(limit).offset(offset).all()
        total_count = query.count()
        
        return jsonify({
            'trades': [trade.to_dict() for trade in trades],
            'total': total_count,
            'limit': limit,
            'offset': offset
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()
