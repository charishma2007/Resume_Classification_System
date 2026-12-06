import React from 'react';
import { Layers, Users, Target, LayoutDashboard } from 'lucide-react';

export default function Navbar({ activeTab, setActiveTab, backendOnline, classesCount = 14 }) {
  return (
    <header className="app-navbar" role="banner">
      <div className="navbar-inner">
        {/* Brand identity */}
        <div
          className="nav-brand"
          onClick={() => setActiveTab('dashboard')}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              setActiveTab('dashboard');
            }
          }}
          title="Resume Intelligence - Back to Dashboard"
        >
          <div className="brand-icon-box">
            <Layers size={20} className="brand-icon" />
          </div>
          <div className="brand-text">
            <span className="brand-title">Resume Intelligence</span>
            <span className="brand-tagline">Recruitment Platform</span>
          </div>
        </div>

        {/* Primary Navigation Tabs */}
        <nav className="nav-menu" role="tablist" aria-label="Main Navigation">
          <button
            role="tab"
            id="nav-tab-dashboard"
            aria-selected={activeTab === 'dashboard'}
            className={`nav-tab-link ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            <LayoutDashboard size={16} />
            <span>Dashboard</span>
          </button>

          <button
            role="tab"
            id="nav-tab-bulk"
            aria-selected={activeTab === 'bulk'}
            className={`nav-tab-link ${activeTab === 'bulk' ? 'active' : ''}`}
            onClick={() => setActiveTab('bulk')}
          >
            <Users size={16} />
            <span>Bulk Screening</span>
          </button>

          <button
            role="tab"
            id="nav-tab-job"
            aria-selected={activeTab === 'job'}
            className={`nav-tab-link ${activeTab === 'job' ? 'active' : ''}`}
            onClick={() => setActiveTab('job')}
          >
            <Target size={16} />
            <span>Job Matcher</span>
          </button>
        </nav>

        {/* System status pill */}
        <div className="nav-actions">
          <div
            className={`system-status-indicator ${
              backendOnline === true
                ? 'status-online'
                : backendOnline === false
                ? 'status-offline'
                : 'status-checking'
            }`}
            title={
              backendOnline === true
                ? 'FastAPI backend and ML models loaded'
                : backendOnline === false
                ? 'Cannot reach backend server'
                : 'Checking server status...'
            }
          >
            <span className="status-indicator-dot" />
            <span className="status-indicator-text">
              {backendOnline === true
                ? `API Online • ${classesCount || 14} Roles`
                : backendOnline === false
                ? 'Backend Offline'
                : 'Connecting...'}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}
