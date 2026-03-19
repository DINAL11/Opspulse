"""
OpsPulse - Internal Portfolio Tracking Dashboard

Main Flask application entry point.
"""
from flask import Flask
from flask_cors import CORS
from routes.portfolio import portfolio_bp
from routes.trades import trades_bp
from routes.reports import reports_bp
from database import setup_database

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Register blueprints
app.register_blueprint(portfolio_bp)
app.register_blueprint(trades_bp)
app.register_blueprint(reports_bp)


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint for monitoring."""
    return {'status': 'healthy', 'service': 'OpsPulse'}


if __name__ == "__main__":
    # Initialize database on startup
    setup_database()
    
    # Run Flask development server
    app.run(debug=True, host='0.0.0.0', port=5001)
