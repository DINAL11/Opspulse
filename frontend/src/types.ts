/**
 * TypeScript types for API responses.
 * 
 * Why explicit types:
 * - Type safety for API calls
 * - Better IDE autocomplete
 * - Catches errors at compile time
 */

export interface Asset {
  id: number;
  symbol: string;
  quantity: number;
  average_price: number;
  current_price: number | null;
  total_value: number;
  unrealized_pnl: number;
  last_updated: string | null;
}

export interface PortfolioResponse {
  assets: Asset[];
  summary: {
    total_positions: number;
    total_portfolio_value: number;
    total_unrealized_pnl: number;
  };
}

export interface Trade {
  id: number;
  symbol: string;
  trade_type: 'BUY' | 'SELL';
  quantity: number;
  price: number;
  timestamp: string;
  notes: string | null;
}

export interface TradesResponse {
  trades: Trade[];
  total: number;
  limit: number;
  offset: number;
}

export interface DailyReport {
  date: string;
  daily_summary: {
    total_portfolio_value: number;
    total_unrealized_pnl: number;
    trades_count: number;
  };
  exposure_breakdown: Array<{
    symbol: string;
    value: number;
    exposure_percentage: number;
    quantity: number;
    current_price: number | null;
  }>;
}

