/**
 * Trade Activity Log Component
 * 
 * Displays chronological list of all trades.
 */
import { useEffect, useState } from 'react';
import { tradesAPI } from '../api';
import type { TradesResponse, Trade } from '../types';

export default function TradeLog() {
  const [data, setData] = useState<TradesResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('');
  const [error, setError] = useState<string | null>(null);

  const fetchTrades = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await tradesAPI.getTrades(filter || undefined);
      setData(result);
    } catch (err) {
      setError('Failed to load trades. Make sure the backend is running on port 5001.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTrades();
  }, [filter]);

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
    }).format(value);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  if (loading && !data) {
    return <div className="loading">Loading trades...</div>;
  }

  if (error) {
    return (
      <div className="error">
        {error}
        <div style={{ marginTop: '12px' }}>
          <button onClick={fetchTrades}>Retry</button>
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
        <h2 className="section-title">Trade Activity Log</h2>
        <div className="controls">
          <input
            type="text"
            placeholder="🔍 Filter by symbol..."
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          />
          <button onClick={fetchTrades}>🔄 Refresh</button>
          {data.total > 0 && (
            <span style={{ color: '#666', fontSize: '14px', padding: '8px 12px' }}>
              Total: {data.total} trades
            </span>
          )}
        </div>
      </div>

      {data.trades.length === 0 ? (
        <div className="empty-state">
          <p>No trades found</p>
        </div>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Timestamp</th>
              <th>Symbol</th>
              <th style={{ textAlign: 'center' }}>Type</th>
              <th style={{ textAlign: 'right' }}>Quantity</th>
              <th style={{ textAlign: 'right' }}>Price</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            {data.trades.map((trade: Trade) => (
              <tr key={trade.id}>
                <td style={{ fontSize: '13px', color: '#666' }}>
                  {formatDate(trade.timestamp)}
                </td>
                <td style={{ fontWeight: '600', fontSize: '16px' }}>
                  {trade.symbol}
                </td>
                <td style={{ textAlign: 'center' }}>
                  <span className={`badge ${trade.trade_type === 'BUY' ? 'buy' : 'sell'}`}>
                    {trade.trade_type}
                  </span>
                </td>
                <td style={{ textAlign: 'right' }}>{trade.quantity.toFixed(4)}</td>
                <td style={{ textAlign: 'right', fontWeight: '600' }}>
                  {formatCurrency(trade.price)}
                </td>
                <td style={{ color: '#666', fontSize: '14px' }}>
                  {trade.notes || '-'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
