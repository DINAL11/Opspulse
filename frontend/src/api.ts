/**
 * API client for backend communication.
 * 
 * Why centralize API calls:
 * - Single source of truth for endpoints
 * - Easy to swap out fetch implementation
 * - Consistent error handling
 */
import axios from 'axios';
import type { PortfolioResponse, TradesResponse, DailyReport } from './types';

const API_BASE_URL = 'http://localhost:5001';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const portfolioAPI = {
  getPortfolio: async (symbol?: string): Promise<PortfolioResponse> => {
    const params = symbol ? { symbol } : {};
    const response = await api.get('/api/portfolio', { params });
    return response.data;
  },
};

export const tradesAPI = {
  getTrades: async (symbol?: string, limit: number = 100): Promise<TradesResponse> => {
    const params: any = { limit };
    if (symbol) params.symbol = symbol;
    const response = await api.get('/api/trades', { params });
    return response.data;
  },
};

export const reportsAPI = {
  getDailyReport: async (date?: string): Promise<DailyReport> => {
    const params = date ? { date } : {};
    const response = await api.get('/api/reports/daily', { params });
    return response.data;
  },
  exportReport: async (format: 'json' | 'csv', date?: string): Promise<Blob> => {
    const params: any = { format };
    if (date) params.date = date;
    const response = await api.get('/api/reports/export', { 
      params,
      responseType: 'blob'
    });
    return response.data;
  },
};

