import React, { useState, useRef } from 'react';
import {
  UploadCloud,
  FileText,
  AlertCircle,
  RefreshCw,
  Sparkles,
  Layers,
  X,
  ArrowRight,
  Info,
  Mail,
  Phone
} from 'lucide-react';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const CATEGORIES = [
  "Backend Developer",
  "Cloud Engineer",
  "Cybersecurity Analyst",
  "Data Engineer",
  "Data Scientist",
  "Database Administrator",
  "DevOps Engineer",
  "Frontend Developer",
  "Full Stack Developer",
  "Machine Learning Engineer",
  "Mobile App Developer (iOS/Android)",
  "Python Developer",
  "QA / Automation Test Engineer",
  "UI/UX Designer",
];

export default function SingleClassifier() {
  const [file, setFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const fileInputRef = useRef(null);

  const validateAndSetFile = (selectedFile) => {
    setError(null);
    setResult(null);

    if (!selectedFile) return;

    if (!selectedFile.name.toLowerCase().endsWith('.pdf')) {
      setError('Invalid file format. Please upload a PDF resume (.pdf).');
      return;
    }

    if (selectedFile.size > 15 * 1024 * 1024) {
      setError('File size exceeds the 15MB limit. Please upload a smaller PDF.');
      return;
    }

    setFile(selectedFile);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileInput = (e) => {
    if (e.target.files && e.target.files[0]) {
      validateAndSetFile(e.target.files[0]);
    }
  };

  const handleRemoveFile = (e) => {
    e.stopPropagation();
    setFile(null);
    setResult(null);
    setError(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handlePredict = async () => {
    if (!file) {
      setError('Please upload a PDF resume first.');
      return;
    }

    setIsLoading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch(`${API_BASE_URL}/predict`, {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Prediction failed. Please try again.');
      }

      setResult(data);
    } catch (err) {
      console.error('Classification error:', err);
      if (err.message.includes('Failed to fetch') || err.message.includes('NetworkError')) {
        setError('Cannot connect to FastAPI backend at ' + API_BASE_URL + '. Please ensure the backend is running.');
      } else {
        setError(err.message || 'An unexpected error occurred while analyzing the resume.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setResult(null);
    setError(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const formatFileSize = (bytes) => {
    if (!bytes) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  };

  return (
    <div className="module-container">
      {/* Header Info */}
      <div className="module-banner">
        <div>
          <h2 className="module-title">Single Resume Classifier</h2>
          <p className="module-desc">
            Directly classify an individual candidate resume using our trained Logistic Regression
            model and TF-IDF feature extraction.
          </p>
        </div>
      </div>

      {/* Categories Preview */}
      <div className="categories-preview">
        <div className="categories-preview-title">
          <Layers size={14} />
          Supported Job Profiles ({CATEGORIES.length})
        </div>
        <div className="category-tags-grid">
          {CATEGORIES.map((cat) => (
            <span key={cat} className="category-chip">
              {cat}
            </span>
          ))}
        </div>
      </div>

      {/* Main Interactive Card */}
      <main className="main-card">
        <input
          id="resume-file-input"
          type="file"
          accept=".pdf,application/pdf"
          ref={fileInputRef}
          onChange={handleFileInput}
          style={{ display: 'none' }}
        />

        {/* Dropzone */}
        {!file && (
          <div
            id="pdf-dropzone"
            className={`dropzone ${isDragging ? 'active' : ''}`}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current && fileInputRef.current.click()}
          >
            <div className="dropzone-icon-wrap">
              <UploadCloud size={32} />
            </div>
            <h3 className="dropzone-title">Upload Candidate Resume</h3>
            <p className="dropzone-desc">Drag & drop your PDF resume here, or click to browse</p>
            <p style={{ marginTop: '8px', fontSize: '0.75rem', color: '#64748b' }}>
              Standard text-based PDF up to 15MB
            </p>
          </div>
        )}

        {/* Selected File Card */}
        {file && (
          <div className="file-selected-card animate-fade-in" id="selected-file-display">
            <div className="file-info-left">
              <div className="file-pdf-icon">
                <FileText size={24} />
              </div>
              <div className="file-details">
                <div className="file-name" title={file.name}>
                  {file.name}
                </div>
                <div className="file-size">
                  {formatFileSize(file.size)} • PDF Document
                </div>
              </div>
            </div>
            <button
              id="remove-file-button"
              className="btn-remove-file"
              onClick={handleRemoveFile}
              title="Remove file"
              disabled={isLoading}
            >
              <X size={20} />
            </button>
          </div>
        )}

        {/* Action Button */}
        {file && !result && (
          <div className="action-wrapper animate-fade-in">
            <button
              id="predict-resume-button"
              className="btn-predict"
              onClick={handlePredict}
              disabled={isLoading}
            >
              {isLoading ? (
                <>Analyzing Resume with ML...</>
              ) : (
                <>
                  <Sparkles size={18} />
                  Predict Resume Category
                  <ArrowRight size={18} />
                </>
              )}
            </button>
          </div>
        )}

        {/* Loading State */}
        {isLoading && (
          <div className="loading-box animate-fade-in" id="prediction-loading">
            <div className="loading-spinner" />
            <div className="loading-text">Classifying resume...</div>
          </div>
        )}

        {/* Error Banner */}
        {error && (
          <div className="error-banner animate-fade-in" id="error-message-display">
            <AlertCircle size={22} style={{ flexShrink: 0, marginTop: '2px' }} />
            <div>
              <div className="error-title">Processing Error</div>
              <div className="error-desc">{error}</div>
            </div>
          </div>
        )}

        {/* Prediction Results */}
        {result && (
          <section className="result-card animate-fade-in" id="prediction-results">
            <div className="role-result-box">
              <div className="role-label">Predicted Role</div>
              <div className="role-value" id="predicted-role-value">
                {result.role || result.category}
              </div>

              {result.confidence !== undefined && (
                <div style={{ marginTop: '12px' }}>
                  <div className="confidence-label-row">
                    <span style={{ fontSize: '0.85rem', color: '#94a3b8' }}>Model Confidence:</span>
                    <strong style={{ color: '#a5b4fc', fontSize: '1rem' }}>
                      {result.confidence?.toFixed(1)}%
                    </strong>
                  </div>
                  <div className="progress-bar-bg" style={{ marginTop: '6px' }}>
                    <div
                      className="progress-bar-fill indigo"
                      style={{ width: `${Math.min(100, result.confidence || 0)}%` }}
                    />
                  </div>
                  <div className="disclaimer-footnote" style={{ marginTop: '6px' }}>
                    <Info size={11} />
                    <span>Represents classifier specialization preference, not verified hiring suitability.</span>
                  </div>
                </div>
              )}
            </div>

            {/* Candidate Metadata (If extracted) */}
            {(result.candidate_name || result.email) && (
              <div className="single-cand-meta-strip">
                {result.candidate_name && result.candidate_name !== 'Not found' && (
                  <span className="meta-item">
                    <strong>Candidate:</strong> {result.candidate_name}
                  </span>
                )}
                {result.email && result.email !== 'Not found' && (
                  <span className="meta-item">
                    <Mail size={13} /> {result.email}
                  </span>
                )}
                {result.phone && result.phone !== 'Not found' && (
                  <span className="meta-item">
                    <Phone size={13} /> {result.phone}
                  </span>
                )}
              </div>
            )}

            {/* Probability Breakdown across all 14 classes */}
            {result.probabilities && (
              <div className="detail-section" style={{ marginTop: '20px' }}>
                <h4 className="section-title">Class Probability Distribution</h4>
                <div className="prob-bars-grid">
                  {Object.entries(result.probabilities)
                    .sort((a, b) => b[1] - a[1])
                    .map(([role, prob]) => (
                      <div key={role} className="prob-bar-item">
                        <div className="prob-bar-label-row">
                          <span className="prob-role-name">{role}</span>
                          <span className="prob-pct">{prob.toFixed(1)}%</span>
                        </div>
                        <div className="prob-track">
                          <div
                            className={`prob-fill ${
                              role === result.role ? 'active-fill' : ''
                            }`}
                            style={{ width: `${Math.max(2, prob)}%` }}
                          />
                        </div>
                      </div>
                    ))}
                </div>
              </div>
            )}

            {/* Extracted Skills Chips */}
            {result.extracted_skills?.length > 0 && (
              <div className="detail-section" style={{ marginTop: '16px' }}>
                <h4 className="section-title">Extracted Technical Skills</h4>
                <div className="chips-wrap">
                  {result.extracted_skills.map((s) => (
                    <span key={s} className="skill-chip neutral">
                      {s}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Reset / Upload Another */}
            <div className="result-footer">
              <button
                id="upload-another-button"
                className="btn-upload-another"
                onClick={handleReset}
              >
                <RefreshCw size={16} />
                Upload Another Resume
              </button>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
