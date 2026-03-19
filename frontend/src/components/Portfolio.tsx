/**
 * Portfolio Overview Component
 * 
 * Displays current positions with filtering capability.
 */
import { useEffect, useState } from 'react';
import { portfolioAPI } from '../api';
import type { PortfolioResponse, Asset } from '../types';

export default function Portfolio() {
  const [data, setData] = useState<PortfolioResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('');
  const [error, setError] = useState<string | null>(null);

  const fetchPortfolio = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await portfolioAPI.getPortfolio(filter || undefined);
      setData(result);
    } catch (err) {
      setError('Failed to load portfolio. Make sure the backend is running on port 5001.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPortfolio();
  }, [filter]);

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
    }).format(value);
  };

  const formatNumber = (value: number, decimals: number = 2) => {
    return value.toFixed(decimals);
  };

  if (loading && !data) {
    return <div className="loading">Loading portfolio...</div>;
  }

  if (error) {
    return (
      <div className="error">
        {error}
        <div style={{ marginTop: '12px' }}>
          <button onClick={fetchPortfolio}>Retry</button>
        </div>
      </div>
    );
  }

  if (!data) {
    return null;
  }

  return (
    <div>
      <div className="card-header">
        <h2 className="section-title">Portfolio Overview</h2>
        <div className="controls">
          <input
            type="text"
            placeholder="🔍 Filter by symbol..."
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          />
          <button onClick={fetchPortfolio}>🔄 Refresh</button>
        </div>
      </div>

      {/* Summary */}
      <div className="summary-box">
        <div className="summary-item">
          <span className="summary-label">Total Positions</span>
          <span className="summary-value">{data.summary.total_positions}</span>
        </div>
        <div className="summary-item">
          <span className="summary-label">Portfolio Value</span>
          <span className="summary-value">{formatCurrency(data.summary.total_portfolio_value)}</span>
        </div>
        <div className="summary-item">
          <span className="summary-label">Unrealized P&L</span>
          <span className={`summary-value ${data.summary.total_unrealized_pnl >= 0 ? 'positive' : 'negative'}`}>
            {formatCurrency(data.summary.total_unrealized_pnl)}
          </span>
        </div>
      </div>

      {/* Assets Table */}
      {data.assets.length === 0 ? (
        <div className="empty-state">
          <p>No positions found</p>
        </div>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Symbol</th>
              <th style={{ textAlign: 'right' }}>Quantity</th>
              <th style={{ textAlign: 'right' }}>Avg Price</th>
              <th style={{ textAlign: 'right' }}>Current Price</th>
              <th style={{ textAlign: 'right' }}>Total Value</th>
              <th style={{ textAlign: 'right' }}>Unrealized P&L</th>
            </tr>
          </thead>
          <tbody>
            {data.assets.map((asset: Asset) => (
              <tr key={asset.id}>
                <td style={{ fontWeight: '600', fontSize: '16px' }}>{asset.symbol}</td>
                <td style={{ textAlign: 'right' }}>{formatNumber(asset.quantity, 4)}</td>
                <td style={{ textAlign: 'right' }}>{formatCurrency(asset.average_price)}</td>
                <td style={{ textAlign: 'right' }}>
                  {asset.current_price ? formatCurrency(asset.current_price) : 'N/A'}
                </td>
                <td style={{ textAlign: 'right', fontWeight: '600' }}>
                  {formatCurrency(asset.total_value)}
                </td>
                <td 
                  style={{ 
                    textAlign: 'right',
                    fontWeight: '700',
                    color: asset.unrealized_pnl >= 0 ? '#28a745' : '#dc3545'
                  }}
                >
                  {formatCurrency(asset.unrealized_pnl)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
