import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import Dashboard from './components/Dashboard';
import BulkScreening from './components/BulkScreening';
import JobDescriptionScreening from './components/JobDescriptionScreening';
import './App.css';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard'); // 'dashboard', 'bulk', 'job'
  const [backendOnline, setBackendOnline] = useState(null);
  const [classesCount, setClassesCount] = useState(14);

  // Poll backend health
  useEffect(() => {
    const checkBackend = async () => {
      try {
        const res = await fetch(`${API_BASE_URL}/health`);
        if (res.ok) {
          const data = await res.json();
          setBackendOnline(true);
          if (data.classes_count) {
            setClassesCount(data.classes_count);
          }
        } else {
          setBackendOnline(false);
        }
      } catch {
        setBackendOnline(false);
      }
    };
    checkBackend();
    const interval = setInterval(checkBackend, 15000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="app-layout">
      {/* Universal Top Navigation */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        backendOnline={backendOnline}
        classesCount={classesCount}
      />

      {/* Main Module Content */}
      <main className="main-content" key={activeTab}>
        {activeTab === 'dashboard' && <Dashboard setActiveTab={setActiveTab} />}
        {activeTab === 'bulk' && <BulkScreening />}
        {activeTab === 'job' && <JobDescriptionScreening />}
      </main>

      {/* Product Footer */}
      <footer className="app-footer">
        <div className="footer-content">
          <div className="footer-left">
            <span className="footer-brand">Resume Intelligence</span>
            <span className="footer-divider">•</span>
            <span>Production Recruitment Screening Platform</span>
          </div>
          <div className="footer-right">
            <span>Powered by FastAPI & Scikit-Learn</span>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
