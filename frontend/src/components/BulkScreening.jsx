import React, { useState, useRef } from 'react';
import {
  UploadCloud,
  FileText,
  X,
  Search,
  Download,
  CheckCircle,
  AlertCircle,
  AlertTriangle,
  ChevronLeft,
  ChevronRight,
  ArrowUpDown,
  RefreshCw,
  Eye,
  Trash2,
  Users,
  Check,
  FileCheck2,
  Filter
} from 'lucide-react';
import CandidateDetailModal from './CandidateDetailModal';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export default function BulkScreening() {
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [isDragging, setIsDragging] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [batchResult, setBatchResult] = useState(null);
  const [errorMessage, setErrorMessage] = useState(null);

  // Filters & Search
  const [searchTerm, setSearchTerm] = useState('');
  const [roleFilter, setRoleFilter] = useState('ALL');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [minConfidence, setMinConfidence] = useState(0);
  const [sortBy, setSortBy] = useState('confidence');
  const [sortOrder, setSortOrder] = useState('desc');

  // Pagination
  const [currentPage, setCurrentPage] = useState(1);
  const pageSize = 10;

  // Modal
  const [activeCandidate, setActiveCandidate] = useState(null);

  const fileInputRef = useRef(null);

  const formatFileSize = (bytes) => {
    if (!bytes) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  };

  const handleFilesSelected = (filesList) => {
    setErrorMessage(null);
    const validPdfs = [];
    let invalidCount = 0;

    Array.from(filesList).forEach((f) => {
      if (f.name.toLowerCase().endsWith('.pdf')) {
        // Avoid duplicate filenames in local queue
        if (!selectedFiles.some((existing) => existing.name === f.name)) {
          validPdfs.push(f);
        }
      } else {
        invalidCount++;
      }
    });

    if (invalidCount > 0) {
      setErrorMessage(`${invalidCount} non-PDF file(s) were excluded. Only standard .pdf files are accepted.`);
    }

    if (validPdfs.length > 0) {
      setSelectedFiles((prev) => [...prev, ...validPdfs]);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files) {
      handleFilesSelected(e.dataTransfer.files);
    }
  };

  const handleRemoveFile = (index) => {
    setSelectedFiles((prev) => prev.filter((_, idx) => idx !== index));
  };

  const handleClearAll = () => {
    if (selectedFiles.length > 5) {
      if (!window.confirm(`Remove all ${selectedFiles.length} selected resumes?`)) return;
    }
    setSelectedFiles([]);
    setErrorMessage(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const handleStartBulkScreening = async () => {
    if (selectedFiles.length === 0) {
      setErrorMessage('Please select at least one PDF resume to begin screening.');
      return;
    }

    setIsProcessing(true);
    setErrorMessage(null);

    const formData = new FormData();
    selectedFiles.forEach((file) => {
      formData.append('files', file);
    });

    try {
      const response = await fetch(`${API_BASE_URL}/screen/bulk`, {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Bulk screening failed. Please check server logs.');
      }

      setBatchResult(data);
      setCurrentPage(1);
    } catch (err) {
      console.error('Bulk screening error:', err);
      setErrorMessage(
        err.message || 'Failed to connect to FastAPI backend for bulk processing.'
      );
    } finally {
      setIsProcessing(false);
    }
  };

  const handleExportBatchWord = () => {
    if (!batchResult?.batch_id) return;
    const url = `${API_BASE_URL}/reports/screening/bulk/${batchResult.batch_id}/word`;
    window.open(url, '_blank');
  };

  const handleExportCandidateWord = (e, candId) => {
    e.stopPropagation();
    if (!candId) return;
    const url = `${API_BASE_URL}/reports/candidate/${candId}/word`;
    window.open(url, '_blank');
  };

  // Filter & sort candidates
  const candidates = batchResult?.candidates || [];
  const filteredCandidates = candidates.filter((c) => {
    if (roleFilter !== 'ALL' && c.predicted_role !== roleFilter) return false;
    if (statusFilter !== 'ALL' && c.status !== statusFilter) return false;
    if (c.confidence < minConfidence) return false;
    if (searchTerm) {
      const s = searchTerm.toLowerCase();
      const inName = c.name?.toLowerCase().includes(s);
      const inFile = c.filename?.toLowerCase().includes(s);
      const inEmail = c.email?.toLowerCase().includes(s);
      const inSkills = c.all_skills?.some((sk) => sk.toLowerCase().includes(s));
      if (!inName && !inFile && !inEmail && !inSkills) return false;
    }
    return true;
  });

  // Sort
  filteredCandidates.sort((a, b) => {
    let comparison = 0;
    if (sortBy === 'confidence') {
      comparison = (b.confidence || 0) - (a.confidence || 0);
    } else if (sortBy === 'name') {
      comparison = (a.name || '').localeCompare(b.name || '');
    } else if (sortBy === 'role') {
      comparison = (a.predicted_role || '').localeCompare(b.predicted_role || '');
    } else if (sortBy === 'skills') {
      comparison = (b.all_skills?.length || 0) - (a.all_skills?.length || 0);
    }
    return sortOrder === 'desc' ? comparison : -comparison;
  });

  // Paginate
  const totalPages = Math.max(1, Math.ceil(filteredCandidates.length / pageSize));
  const paginatedCandidates = filteredCandidates.slice(
    (currentPage - 1) * pageSize,
    currentPage * pageSize
  );

  return (
    <div className="module-view animate-fade-in">
      {/* Header section */}
      <section className="page-header">
        <div>
          <div className="page-tag">Module A</div>
          <h1 className="page-title">Bulk Resume Screening</h1>
          <p className="page-description">
            Screen 10–100+ PDF resumes in one batch. Extract candidate profiles, classify job roles using machine learning, identify technical skills, group candidates by specialization, and export comprehensive screening reports to Word.
          </p>
        </div>
      </section>

      {/* Upload and File Queue Card */}
      <section className="surface-card upload-section">
        <input
          type="file"
          id="bulk-file-input"
          ref={fileInputRef}
          accept=".pdf,application/pdf"
          multiple
          style={{ display: 'none' }}
          onChange={(e) => e.target.files && handleFilesSelected(e.target.files)}
        />

        {/* Dropzone */}
        <div
          id="bulk-dropzone"
          className={`dropzone-area ${isDragging ? 'dropzone-active' : ''}`}
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={(e) => {
            e.preventDefault();
            setIsDragging(false);
          }}
          onDrop={handleDrop}
          onClick={() => !isProcessing && fileInputRef.current?.click()}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              fileInputRef.current?.click();
            }
          }}
        >
          <div className="dropzone-icon">
            <UploadCloud size={30} />
          </div>
          <h3 className="dropzone-heading">Select or drag PDF resumes here</h3>
          <p className="dropzone-subtext">
            Upload from 1 to 100+ resumes in one batch • Standard PDF up to 15MB each
          </p>
          <div className="dropzone-meta">
            <span className="meta-pill">PDF files only</span>
            <span className="meta-pill">Single or bulk queue</span>
            <span className="meta-pill">Automated OCR check</span>
          </div>
        </div>

        {/* Selected Files Queue */}
        {selectedFiles.length > 0 && (
          <div className="file-queue-box animate-fade-in">
            <div className="queue-title-row">
              <div className="queue-count-tag">
                <FileCheck2 size={16} />
                <span>Selected Resumes ({selectedFiles.length})</span>
              </div>
              <button
                type="button"
                className="btn-danger-link"
                onClick={handleClearAll}
                disabled={isProcessing}
              >
                <Trash2 size={14} /> Clear Selection
              </button>
            </div>

            <div className="queue-files-list">
              {selectedFiles.map((file, idx) => (
                <div key={`${file.name}-${idx}`} className="queue-file-row">
                  <div className="file-info-left">
                    <FileText size={16} className="file-icon-lead" />
                    <span className="file-name-text" title={file.name}>
                      {file.name}
                    </span>
                    <span className="file-size-badge">{formatFileSize(file.size)}</span>
                    <span className="file-valid-badge">
                      <Check size={11} /> Valid PDF
                    </span>
                  </div>
                  <button
                    type="button"
                    className="btn-remove-file"
                    onClick={() => handleRemoveFile(idx)}
                    disabled={isProcessing}
                    title="Remove file"
                    aria-label={`Remove ${file.name}`}
                  >
                    <X size={15} />
                  </button>
                </div>
              ))}
            </div>

            {/* Action Bar */}
            <div className="queue-actions-bar">
              <button
                id="start-bulk-screening-btn"
                className="btn-primary"
                onClick={handleStartBulkScreening}
                disabled={isProcessing}
              >
                {isProcessing ? (
                  <>
                    <RefreshCw size={16} className="spin-animation" />
                    <span>Processing {selectedFiles.length} Resumes with ML...</span>
                  </>
                ) : (
                  <>
                    <Users size={16} />
                    <span>Start Screening ({selectedFiles.length} {selectedFiles.length === 1 ? 'Resume' : 'Resumes'})</span>
                  </>
                )}
              </button>
              {isProcessing && (
                <span className="processing-status-note">
                  Extracting text, computing TF-IDF vectors, and classifying 14 roles...
                </span>
              )}
            </div>
          </div>
        )}

        {/* Error message */}
        {errorMessage && (
          <div className="alert-box alert-error animate-fade-in">
            <AlertCircle size={18} className="alert-icon" />
            <div className="alert-text">
              <strong>Screening Notice:</strong> {errorMessage}
            </div>
          </div>
        )}
      </section>

      {/* Recruiter Dashboard Results */}
      {batchResult && (
        <section className="results-section animate-fade-in">
          {/* Real Statistics / Summary Cards */}
          <div className="stats-row">
            <div className="stat-card">
              <div className="stat-label">Total Resumes</div>
              <div className="stat-value">{batchResult.total_uploaded}</div>
              <div className="stat-sub">Batch ID: {batchResult.batch_id.slice(0, 8)}</div>
            </div>

            <div className="stat-card stat-success">
              <div className="stat-label">Processed Successfully</div>
              <div className="stat-value">{batchResult.successful_count}</div>
              <div className="stat-sub">Profile extracted & classified</div>
            </div>

            <div className="stat-card stat-warning">
              <div className="stat-label">OCR Required / Failed</div>
              <div className="stat-value">{batchResult.failed_count}</div>
              <div className="stat-sub">
                {batchResult.failed_count === 0 ? 'All parsed cleanly' : 'Image scan or invalid structure'}
              </div>
            </div>

            <div className="stat-card stat-info">
              <div className="stat-label">Specializations Detected</div>
              <div className="stat-value">
                {Object.keys(batchResult.role_counts || {}).length}
              </div>
              <div className="stat-sub">Across 14 trained categories</div>
            </div>
          </div>

          {/* Specialization Filter Chips */}
          <div className="surface-card specialization-filter-card">
            <div className="filter-title-row">
              <Filter size={15} />
              <span className="filter-title">Talent Pool by Predicted Specialization:</span>
            </div>
            <div className="chips-row">
              <button
                type="button"
                className={`filter-chip ${roleFilter === 'ALL' ? 'chip-active' : ''}`}
                onClick={() => setRoleFilter('ALL')}
              >
                All Specializations ({batchResult.successful_count})
              </button>
              {Object.entries(batchResult.role_counts || {}).map(([role, count]) => (
                <button
                  key={role}
                  type="button"
                  className={`filter-chip ${roleFilter === role ? 'chip-active' : ''}`}
                  onClick={() => setRoleFilter(roleFilter === role ? 'ALL' : role)}
                >
                  <span>{role}</span>
                  <span className="chip-count">{count}</span>
                </button>
              ))}
            </div>
          </div>

          {/* Filter Toolbar */}
          <div className="table-controls-card">
            <div className="controls-left">
              <div className="search-input-wrap">
                <Search size={15} className="search-icon" />
                <input
                  type="text"
                  className="search-field"
                  placeholder="Search by candidate name, skill, email..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
                {searchTerm && (
                  <button
                    type="button"
                    className="btn-clear-search"
                    onClick={() => setSearchTerm('')}
                    aria-label="Clear search"
                  >
                    <X size={13} />
                  </button>
                )}
              </div>

              <select
                className="control-select"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                aria-label="Filter by status"
              >
                <option value="ALL">Status: All</option>
                <option value="success">Successful</option>
                <option value="ocr_required">OCR Required</option>
                <option value="failed">Failed</option>
              </select>

              <select
                className="control-select"
                value={minConfidence}
                onChange={(e) => setMinConfidence(Number(e.target.value))}
                aria-label="Filter by confidence"
              >
                <option value={0}>Confidence: All</option>
                <option value={40}>Confidence: ≥ 40%</option>
                <option value={50}>Confidence: ≥ 50%</option>
                <option value={60}>Confidence: ≥ 60%</option>
                <option value={70}>Confidence: ≥ 70%</option>
              </select>

              <select
                className="control-select"
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                aria-label="Sort by attribute"
              >
                <option value="confidence">Sort: Model Confidence</option>
                <option value="name">Sort: Candidate Name</option>
                <option value="role">Sort: Predicted Role</option>
                <option value="skills">Sort: Skills Count</option>
              </select>

              <button
                type="button"
                className="btn-toggle-sort"
                onClick={() => setSortOrder((prev) => (prev === 'desc' ? 'asc' : 'desc'))}
                title="Toggle sort direction"
              >
                <ArrowUpDown size={14} />
                <span>{sortOrder === 'desc' ? 'High → Low' : 'Low → High'}</span>
              </button>
            </div>

            <div className="controls-right">
              <button
                id="export-bulk-word-btn"
                type="button"
                className="btn-export"
                onClick={handleExportBatchWord}
                title="Export comprehensive screening report to Microsoft Word"
              >
                <Download size={15} />
                <span>Export Word Report (.docx)</span>
              </button>
            </div>
          </div>

          {/* Candidates Data Table */}
          <div className="table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th scope="col">Candidate Name</th>
                  <th scope="col">Resume Filename</th>
                  <th scope="col">Predicted Role</th>
                  <th scope="col">Model Confidence</th>
                  <th scope="col">Status</th>
                  <th scope="col">Technical Skills</th>
                  <th scope="col" style={{ textAlign: 'right' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {paginatedCandidates.map((cand) => (
                  <tr
                    key={cand.candidate_id}
                    className="table-row"
                    onClick={() => setActiveCandidate(cand)}
                  >
                    <td>
                      <div className="cell-name-box">
                        <strong className="cand-name">
                          {cand.name && cand.name !== 'Not found' ? cand.name : 'Not found'}
                        </strong>
                        <span className="cand-email">{cand.email || 'No email provided'}</span>
                      </div>
                    </td>

                    <td className="cell-filename" title={cand.filename}>
                      {cand.filename}
                    </td>

                    <td>
                      <span className="role-badge">{cand.predicted_role}</span>
                    </td>

                    <td>
                      <div className="confidence-cell">
                        <div className="conf-progress-track">
                          <div
                            className="conf-progress-bar"
                            style={{ width: `${Math.min(100, Math.max(0, cand.confidence || 0))}%` }}
                          />
                        </div>
                        <span className="conf-percent">{(cand.confidence || 0).toFixed(1)}%</span>
                      </div>
                    </td>

                    <td>
                      {cand.status === 'success' ? (
                        <span className="status-badge badge-success">
                          <CheckCircle size={12} /> Success
                        </span>
                      ) : cand.status === 'ocr_required' ? (
                        <span className="status-badge badge-warning" title={cand.error_message}>
                          <AlertTriangle size={12} /> OCR Required
                        </span>
                      ) : (
                        <span className="status-badge badge-error" title={cand.error_message}>
                          <AlertCircle size={12} /> Failed
                        </span>
                      )}
                    </td>

                    <td>
                      <div className="skills-inline-list">
                        {cand.all_skills?.slice(0, 3).map((s) => (
                          <span key={s} className="skill-pill">
                            {s}
                          </span>
                        ))}
                        {(cand.all_skills?.length || 0) > 3 && (
                          <span className="skill-pill skill-pill-more">
                            +{cand.all_skills.length - 3}
                          </span>
                        )}
                        {(!cand.all_skills || cand.all_skills.length === 0) && (
                          <span className="text-muted-small">None extracted</span>
                        )}
                      </div>
                    </td>

                    <td style={{ textAlign: 'right' }}>
                      <div className="table-actions-group">
                        <button
                          type="button"
                          className="btn-table-action"
                          onClick={(e) => {
                            e.stopPropagation();
                            setActiveCandidate(cand);
                          }}
                          title="View Candidate Dossier"
                        >
                          <Eye size={14} /> Details
                        </button>
                        <button
                          type="button"
                          className="btn-table-action btn-table-download"
                          onClick={(e) => handleExportCandidateWord(e, cand.candidate_id)}
                          title="Export Candidate Word Dossier"
                          aria-label="Download Candidate Word Dossier"
                        >
                          <Download size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}

                {paginatedCandidates.length === 0 && (
                  <tr>
                    <td colSpan={7} className="empty-table-cell">
                      No candidates match your current filter criteria.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Pagination Controls */}
          {totalPages > 1 && (
            <div className="pagination-bar">
              <span className="pagination-info">
                Showing {Math.min(filteredCandidates.length, (currentPage - 1) * pageSize + 1)} to{' '}
                {Math.min(filteredCandidates.length, currentPage * pageSize)} of {filteredCandidates.length} candidates
              </span>

              <div className="pagination-buttons">
                <button
                  type="button"
                  className="btn-page"
                  disabled={currentPage === 1}
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                  aria-label="Previous page"
                >
                  <ChevronLeft size={16} />
                  <span>Previous</span>
                </button>

                <span className="page-indicator">
                  Page {currentPage} of {totalPages}
                </span>

                <button
                  type="button"
                  className="btn-page"
                  disabled={currentPage === totalPages}
                  onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                  aria-label="Next page"
                >
                  <span>Next</span>
                  <ChevronRight size={16} />
                </button>
              </div>
            </div>
          )}
        </section>
      )}

      {/* Candidate Detail Modal */}
      {activeCandidate && (
        <CandidateDetailModal
          candidate={activeCandidate}
          onClose={() => setActiveCandidate(null)}
        />
      )}
    </div>
  );
}
