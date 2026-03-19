"""
Portfolio API endpoints.

Endpoints:
- GET /api/portfolio - Get all portfolio positions with current values
- GET /api/portfolio?symbol=AAPL - Filter by symbol
"""
from flask import Blueprint, jsonify, request
from models import Asset, get_db
from sqlalchemy.orm import Session

portfolio_bp = Blueprint('portfolio', __name__)


@portfolio_bp.route('/api/portfolio', methods=['GET'])
def get_portfolio():
    """
    Get portfolio overview with current positions.
    
    Query params:
    - symbol (optional): Filter by asset symbol
    
    Returns list of assets with:
    - symbol, quantity, average_price, current_price
    - total_value, unrealized_pnl
    """
    db: Session = get_db()
    
    try:
        symbol_filter = request.args.get('symbol', None)
        
        query = db.query(Asset).filter(Asset.quantity > 0)  # Only show positions with holdings
        
        if symbol_filter:
            query = query.filter(Asset.symbol.ilike(f'%{symbol_filter}%'))
        
        assets = query.all()
        
        # Calculate totals
        total_portfolio_value = sum(
            asset.quantity * (asset.current_price or asset.average_price) 
            for asset in assets
        )
        total_unrealized_pnl = sum(
            (asset.current_price - asset.average_price) * asset.quantity 
            if asset.current_price else 0 
            for asset in assets
        )
        
        return jsonify({
            'assets': [asset.to_dict() for asset in assets],
            'summary': {
                'total_positions': len(assets),
                'total_portfolio_value': round(total_portfolio_value, 2),
                'total_unrealized_pnl': round(total_unrealized_pnl, 2)
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

