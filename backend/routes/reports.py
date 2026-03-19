"""
Reports API endpoints.

Endpoints:
- GET /api/reports/daily - Daily P&L summary
- GET /api/reports/export?format=json - Export report as JSON or CSV
"""
from flask import Blueprint, jsonify, request, Response
from models import Asset, Trade, PriceSnapshot, get_db
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta
import csv
import io
import json

reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/api/reports/daily', methods=['GET'])
def get_daily_report():
    """
    Generate daily P&L summary and asset exposure breakdown.
    
    Returns:
    - Daily P&L (unrealized gains/losses)
    - Asset exposure breakdown (percentage of portfolio)
    - Number of trades today
    """
    db: Session = get_db()
    
    try:
        # Get date filter (default: today)
        date_str = request.args.get('date', None)
        if date_str:
            target_date = datetime.fromisoformat(date_str).date()
        else:
            target_date = datetime.utcnow().date()
        
        start_of_day = datetime.combine(target_date, datetime.min.time())
        end_of_day = datetime.combine(target_date, datetime.max.time())
        
        # Get all portfolio positions
        assets = db.query(Asset).filter(Asset.quantity > 0).all()
        
        # Calculate portfolio metrics
        total_portfolio_value = sum(
            asset.quantity * (asset.current_price or asset.average_price) 
            for asset in assets
        )
        total_unrealized_pnl = sum(
            (asset.current_price - asset.average_price) * asset.quantity 
            if asset.current_price else 0 
            for asset in assets
        )
        
        # Asset exposure breakdown
        exposure_breakdown = []
        for asset in assets:
            asset_value = asset.quantity * (asset.current_price or asset.average_price)
            if total_portfolio_value > 0:
                exposure_pct = (asset_value / total_portfolio_value) * 100
            else:
                exposure_pct = 0
            
            exposure_breakdown.append({
                'symbol': asset.symbol,
                'value': round(asset_value, 2),
                'exposure_percentage': round(exposure_pct, 2),
                'quantity': asset.quantity,
                'current_price': asset.current_price
            })
        
        # Sort by exposure (largest first)
        exposure_breakdown.sort(key=lambda x: x['value'], reverse=True)
        
        # Count trades today
        trades_today = db.query(Trade).filter(
            and_(
                Trade.timestamp >= start_of_day,
                Trade.timestamp <= end_of_day
            )
        ).count()
        
        return jsonify({
            'date': target_date.isoformat(),
            'daily_summary': {
                'total_portfolio_value': round(total_portfolio_value, 2),
                'total_unrealized_pnl': round(total_unrealized_pnl, 2),
                'trades_count': trades_today
            },
            'exposure_breakdown': exposure_breakdown
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@reports_bp.route('/api/reports/export', methods=['GET'])
def export_report():
    """
    Export daily report as JSON or CSV.
    
    Query params:
    - format: 'json' or 'csv' (default: json)
    - date: Date to export (default: today)
    """
    db: Session = get_db()
    
    try:
        export_format = request.args.get('format', 'json').lower()
        date_str = request.args.get('date', None)
        
        if date_str:
            target_date = datetime.fromisoformat(date_str).date()
        else:
            target_date = datetime.utcnow().date()
        
        # Get daily report data
        start_of_day = datetime.combine(target_date, datetime.min.time())
        end_of_day = datetime.combine(target_date, datetime.max.time())
        
        assets = db.query(Asset).filter(Asset.quantity > 0).all()
        trades = db.query(Trade).filter(
            and_(
                Trade.timestamp >= start_of_day,
                Trade.timestamp <= end_of_day
            )
        ).all()
        
        total_portfolio_value = sum(
            asset.quantity * (asset.current_price or asset.average_price) 
            for asset in assets
        )
        
        # Build export data
        export_data = {
            'date': target_date.isoformat(),
            'portfolio_value': round(total_portfolio_value, 2),
            'positions': [asset.to_dict() for asset in assets],
            'trades': [trade.to_dict() for trade in trades]
        }
        
        if export_format == 'csv':
            # Generate CSV
            output = io.StringIO()
            writer = csv.writer(output)
            
            # Write header
            writer.writerow(['Date', 'Symbol', 'Quantity', 'Average Price', 'Current Price', 'Total Value', 'Unrealized P&L'])
            
            # Write positions
            for asset in assets:
                total_value = asset.quantity * (asset.current_price or asset.average_price)
                unrealized_pnl = (asset.current_price - asset.average_price) * asset.quantity if asset.current_price else 0
                writer.writerow([
                    target_date.isoformat(),
                    asset.symbol,
                    asset.quantity,
                    asset.average_price,
                    asset.current_price or '',
                    round(total_value, 2),
                    round(unrealized_pnl, 2)
                ])
            
            # Write trades section
            writer.writerow([])
            writer.writerow(['Trades'])
            writer.writerow(['Timestamp', 'Symbol', 'Type', 'Quantity', 'Price', 'Notes'])
            for trade in trades:
                writer.writerow([
                    trade.timestamp.isoformat(),
                    trade.symbol,
                    trade.trade_type,
                    trade.quantity,
                    trade.price,
                    trade.notes or ''
                ])
            
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': f'attachment; filename=portfolio_report_{target_date.isoformat()}.csv'}
            )
        else:
            # JSON export
            return Response(
                json.dumps(export_data, indent=2),
                mimetype='application/json',
                headers={'Content-Disposition': f'attachment; filename=portfolio_report_{target_date.isoformat()}.json'}
            )
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

