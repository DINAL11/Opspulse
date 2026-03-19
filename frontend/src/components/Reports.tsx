/**
 * Reports Component
 * 
 * Displays daily P&L summary and asset exposure breakdown.
 */
import { useEffect, useState } from 'react';
import { reportsAPI } from '../api';
import type { DailyReport } from '../types';

export default function Reports() {
  const [data, setData] = useState<DailyReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [exporting, setExporting] = useState(false);

  const fetchReport = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await reportsAPI.getDailyReport();
      setData(result);
    } catch (err) {
      setError('Failed to load report. Make sure the backend is running on port 5001.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReport();
  }, []);

  const handleExport = async (format: 'json' | 'csv') => {
    try {
      setExporting(true);
      const blob = await reportsAPI.exportReport(format);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `portfolio_report_${data?.date || 'report'}.${format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      alert('Failed to export report');
      console.error(err);
    } finally {
      setExporting(false);
    }
  };

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
    }).format(value);
  };

  if (loading && !data) {
    return <div className="loading">Loading report...</div>;
  }

  if (error) {
    return (
      <div className="error">
        {error}
        <div style={{ marginTop: '12px' }}>
          <button onClick={fetchReport}>Retry</button>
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
        <h2 className="section-title">Daily Report - {new Date(data.date).toLocaleDateString()}</h2>
        <div className="controls">
          <button onClick={fetchReport}>🔄 Refresh</button>
          <button 
            className="success"
            onClick={() => handleExport('json')} 
            disabled={exporting}
          >
            📥 Export JSON
          </button>
          <button 
            className="success"
            onClick={() => handleExport('csv')} 
            disabled={exporting}
          >
            📥 Export CSV
          </button>
        </div>
      </div>

      {/* Daily Summary */}
      <div className="card">
        <h3 style={{ marginTop: 0, marginBottom: '16px', fontSize: '1.25rem' }}>Daily Summary</h3>
        <div className="summary-box" style={{ margin: 0 }}>
          <div className="summary-item">
            <span className="summary-label">Portfolio Value</span>
            <span className="summary-value">{formatCurrency(data.daily_summary.total_portfolio_value)}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Unrealized P&L</span>
            <span className={`summary-value ${data.daily_summary.total_unrealized_pnl >= 0 ? 'positive' : 'negative'}`}>
              {formatCurrency(data.daily_summary.total_unrealized_pnl)}
            </span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Trades Today</span>
            <span className="summary-value">{data.daily_summary.trades_count}</span>
          </div>
        </div>
      </div>

      {/* Exposure Breakdown */}
      <div>
        <h3 className="section-title" style={{ marginBottom: '16px' }}>Asset Exposure Breakdown</h3>
        {data.exposure_breakdown.length === 0 ? (
          <div className="empty-state">
            <p>No exposure data available</p>
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Symbol</th>
                <th style={{ textAlign: 'right' }}>Value</th>
                <th style={{ textAlign: 'right' }}>Exposure %</th>
                <th style={{ textAlign: 'right' }}>Quantity</th>
              </tr>
            </thead>
            <tbody>
              {data.exposure_breakdown.map((item, idx) => (
                <tr key={idx}>
                  <td style={{ fontWeight: '600', fontSize: '16px' }}>{item.symbol}</td>
                  <td style={{ textAlign: 'right', fontWeight: '600' }}>
                    {formatCurrency(item.value)}
                  </td>
                  <td style={{ textAlign: 'right', fontWeight: '600' }}>
                    {item.exposure_percentage.toFixed(2)}%
                  </td>
                  <td style={{ textAlign: 'right' }}>
                    {item.quantity.toFixed(4)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
