/**
 * Main App Component
 * 
 * Modern, attractive dashboard with tab navigation.
 */
import { useState } from 'react';
import Portfolio from './components/Portfolio';
import TradeLog from './components/TradeLog';
import Reports from './components/Reports';
import './App.css';

type Tab = 'portfolio' | 'trades' | 'reports';

function App() {
  const [activeTab, setActiveTab] = useState<Tab>('portfolio');

  return (
    <div className="app-container">
      <header className="header">
        <h1>OpsPulse</h1>
        <p>Portfolio Tracking Dashboard</p>
      </header>

      {/* Navigation Tabs */}
      <nav className="nav-tabs">
        <button
          className={`nav-tab ${activeTab === 'portfolio' ? 'active' : ''}`}
          onClick={() => setActiveTab('portfolio')}
        >
          📊 Portfolio
        </button>
        <button
          className={`nav-tab ${activeTab === 'trades' ? 'active' : ''}`}
          onClick={() => setActiveTab('trades')}
        >
          📝 Trade Log
        </button>
        <button
          className={`nav-tab ${activeTab === 'reports' ? 'active' : ''}`}
          onClick={() => setActiveTab('reports')}
        >
          📈 Reports
        </button>
      </nav>

      {/* Content */}
      <main className="main-content">
        {activeTab === 'portfolio' && <Portfolio />}
        {activeTab === 'trades' && <TradeLog />}
        {activeTab === 'reports' && <Reports />}
      </main>
    </div>
  );
}

export default App;
