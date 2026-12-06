import React, { useState, useRef } from 'react';
import {
  Target,
  UploadCloud,
  FileText,
  Download,
  AlertCircle,
  Eye,
  Sliders,
  ChevronDown,
  ChevronUp,
  X,
  RefreshCw,
  Trash2,
  Info,
  CheckCircle2,
  FileCheck2,
  HelpCircle
} from 'lucide-react';
import CandidateDetailModal from './CandidateDetailModal';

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

export default function JobDescriptionScreening() {
  // Form State
  const [jobTitle, setJobTitle] = useState('Senior Frontend Developer');
  const [jobDescription, setJobDescription] = useState(
    'We are seeking an experienced Frontend Developer proficient in React, TypeScript, HTML5, and CSS3. Experience with GraphQL, modern state management (Redux), responsive UI design, and web performance optimization is essential.'
  );
  const [requiredSkills, setRequiredSkills] = useState('React, TypeScript, CSS3, JavaScript');
  const [preferredSkills, setPreferredSkills] = useState('GraphQL, Tailwind CSS, Redux');
  const [targetRole, setTargetRole] = useState('Frontend Developer');
  const [minExperience, setMinExperience] = useState('3+ years');

  // Weights & Scoring Formula Config
  const [showWeights, setShowWeights] = useState(false);
  const [textSimWeight, setTextSimWeight] = useState(0.50);
  const [reqSkillsWeight, setReqSkillsWeight] = useState(0.40);
  const [prefSkillsWeight, setPrefSkillsWeight] = useState(0.10);

  // Files
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [isDragging, setIsDragging] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [screeningResult, setScreeningResult] = useState(null);
  const [errorMessage, setErrorMessage] = useState(null);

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
    const valid = [];
    let invalidCount = 0;

    Array.from(filesList).forEach((f) => {
      if (f.name.toLowerCase().endsWith('.pdf')) {
        if (!selectedFiles.some((ex) => ex.name === f.name)) {
          valid.push(f);
        }
      } else {
        invalidCount++;
      }
    });

    if (invalidCount > 0) {
      setErrorMessage(`${invalidCount} non-PDF file(s) excluded. Only .pdf resumes are accepted.`);
    }

    if (valid.length > 0) {
      setSelectedFiles((prev) => [...prev, ...valid]);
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
    setSelectedFiles([]);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const handleRunScreening = async () => {
    if (!jobTitle.trim()) {
      setErrorMessage('Please enter a Job Title.');
      return;
    }
    if (!jobDescription.trim() || jobDescription.trim().length < 20) {
      setErrorMessage('Job description must be at least 20 characters.');
      return;
    }
    if (selectedFiles.length === 0) {
      setErrorMessage('Please upload at least one candidate resume PDF.');
      return;
    }

    setIsProcessing(true);
    setErrorMessage(null);

    const formData = new FormData();
    formData.append('job_title', jobTitle.trim());
    formData.append('job_description', jobDescription.trim());
    formData.append('required_skills', requiredSkills.trim());
    formData.append('preferred_skills', preferredSkills.trim());
    if (targetRole) formData.append('target_role', targetRole);
    formData.append('text_similarity_weight', textSimWeight.toString());
    formData.append('required_skills_weight', reqSkillsWeight.toString());
    formData.append('preferred_skills_weight', prefSkillsWeight.toString());

    selectedFiles.forEach((file) => {
      formData.append('files', file);
    });

    try {
      const response = await fetch(`${API_BASE_URL}/screen/job-description`, {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Screening failed. Please check backend logs.');
      }

      setScreeningResult(data);
    } catch (err) {
      console.error('Job screening error:', err);
      setErrorMessage(err.message || 'Failed to screen resumes against job description.');
    } finally {
      setIsProcessing(false);
    }
  };

  const handleExportJobReport = () => {
    if (!screeningResult?.screening_id) return;
    const url = `${API_BASE_URL}/reports/screening/job/${screeningResult.screening_id}/word`;
    window.open(url, '_blank');
  };

  const handleExportCandidateWord = (e, candId) => {
    e.stopPropagation();
    if (!candId) return;
    const url = `${API_BASE_URL}/reports/candidate/${candId}/word`;
    window.open(url, '_blank');
  };

  return (
    <div className="module-view animate-fade-in">
      {/* Header section */}
      <section className="page-header">
        <div>
          <div className="page-tag">Module B</div>
          <h1 className="page-title">Job Description Screening</h1>
          <p className="page-description">
            Match multiple resumes against a specific job description using explainable TF-IDF similarity and required/preferred skill coverage. Compare candidates, identify missing skills, and rank results by job-match score.
          </p>
        </div>
      </section>

      {/* Main Two-Column Workflow */}
      <div className="jd-grid-layout">
        {/* Left Column: Job Description and Criteria Form */}
        <div className="jd-spec-column">
          <div className="surface-card">
            <div className="card-header-bar">
              <div className="card-header-title">
                <Target size={17} className="text-accent" />
                <span>Job Requirements & Criteria</span>
              </div>
            </div>

            <div className="form-group">
              <label className="field-label" htmlFor="job-title-input">
                Job Title <span className="required-star">*</span>
              </label>
              <input
                id="job-title-input"
                type="text"
                className="text-input"
                placeholder="e.g. Senior Frontend Developer"
                value={jobTitle}
                onChange={(e) => setJobTitle(e.target.value)}
              />
            </div>

            <div className="form-group">
              <label className="field-label" htmlFor="job-desc-textarea">
                Job Description Text <span className="required-star">*</span>
              </label>
              <textarea
                id="job-desc-textarea"
                className="text-textarea"
                rows={5}
                placeholder="Paste the full job description text..."
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
              />
              <span className="field-hint">
                Vectorized using TF-IDF for n-gram vocabulary similarity against candidate resumes.
              </span>
            </div>

            <div className="form-group">
              <label className="field-label" htmlFor="req-skills-input">
                Required Technical Skills (Mandatory)
              </label>
              <input
                id="req-skills-input"
                type="text"
                className="text-input"
                placeholder="Comma separated: React, TypeScript, CSS3, JavaScript"
                value={requiredSkills}
                onChange={(e) => setRequiredSkills(e.target.value)}
              />
              <span className="field-hint">
                Strict coverage matching with token alias normalization (e.g., JS → JavaScript).
              </span>
            </div>

            <div className="form-group">
              <label className="field-label" htmlFor="pref-skills-input">
                Preferred Technical Skills (Nice to Have)
              </label>
              <input
                id="pref-skills-input"
                type="text"
                className="text-input"
                placeholder="Comma separated: GraphQL, Tailwind CSS, Redux"
                value={preferredSkills}
                onChange={(e) => setPreferredSkills(e.target.value)}
              />
            </div>

            <div className="form-row-two-col">
              <div className="form-group">
                <label className="field-label" htmlFor="target-role-select">
                  Target Specialization Category (Optional)
                </label>
                <select
                  id="target-role-select"
                  className="select-input"
                  value={targetRole}
                  onChange={(e) => setTargetRole(e.target.value)}
                >
                  <option value="">Any Specialization</option>
                  {CATEGORIES.map((cat) => (
                    <option key={cat} value={cat}>
                      {cat}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label className="field-label" htmlFor="min-experience-input">
                  Minimum Experience (Optional)
                </label>
                <input
                  id="min-experience-input"
                  type="text"
                  className="text-input"
                  placeholder="e.g. 3+ years"
                  value={minExperience}
                  onChange={(e) => setMinExperience(e.target.value)}
                />
              </div>
            </div>

            {/* Configurable Weights Accordion */}
            <div className="accordion-wrapper">
              <button
                type="button"
                className="accordion-toggle-btn"
                onClick={() => setShowWeights(!showWeights)}
                aria-expanded={showWeights}
              >
                <div className="accordion-toggle-left">
                  <Sliders size={14} className="text-accent" />
                  <span>
                    Scoring Formula ({Math.round(textSimWeight * 100)}% Text / {Math.round(reqSkillsWeight * 100)}% Req Skills / {Math.round(prefSkillsWeight * 100)}% Pref Skills)
                  </span>
                </div>
                {showWeights ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
              </button>

              {showWeights && (
                <div className="accordion-pane animate-fade-in">
                  <p className="scoring-formula-desc">
                    Weights govern the composite <strong>Job-Match Score</strong>. Classifier confidence remains completely independent.
                  </p>

                  <div className="weight-slider-group">
                    <div className="weight-header">
                      <span>Job Description Text Similarity</span>
                      <strong>{Math.round(textSimWeight * 100)}%</strong>
                    </div>
                    <input
                      type="range"
                      min="0.1"
                      max="0.8"
                      step="0.05"
                      value={textSimWeight}
                      onChange={(e) => setTextSimWeight(parseFloat(e.target.value))}
                    />
                  </div>

                  <div className="weight-slider-group">
                    <div className="weight-header">
                      <span>Required Skills Coverage</span>
                      <strong>{Math.round(reqSkillsWeight * 100)}%</strong>
                    </div>
                    <input
                      type="range"
                      min="0.1"
                      max="0.8"
                      step="0.05"
                      value={reqSkillsWeight}
                      onChange={(e) => setReqSkillsWeight(parseFloat(e.target.value))}
                    />
                  </div>

                  <div className="weight-slider-group">
                    <div className="weight-header">
                      <span>Preferred Skills Bonus</span>
                      <strong>{Math.round(prefSkillsWeight * 100)}%</strong>
                    </div>
                    <input
                      type="range"
                      min="0.0"
                      max="0.4"
                      step="0.05"
                      value={prefSkillsWeight}
                      onChange={(e) => setPrefSkillsWeight(parseFloat(e.target.value))}
                    />
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Right Column: Candidate Resumes Upload & Matching Action */}
        <div className="jd-upload-column">
          <div className="surface-card">
            <div className="card-header-bar">
              <div className="card-header-title">
                <FileCheck2 size={17} className="text-accent" />
                <span>Candidate Resumes to Compare</span>
              </div>
              <span className="count-pill">{selectedFiles.length} Selected</span>
            </div>

            <input
              type="file"
              id="jd-file-input"
              ref={fileInputRef}
              accept=".pdf,application/pdf"
              multiple
              style={{ display: 'none' }}
              onChange={(e) => e.target.files && handleFilesSelected(e.target.files)}
            />

            {/* Dropzone */}
            <div
              id="jd-dropzone"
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
                <UploadCloud size={26} />
              </div>
              <h4 className="dropzone-heading">Upload candidate resumes</h4>
              <p className="dropzone-subtext">Drop multiple PDF files to rank against this JD</p>
            </div>

            {/* Selected files preview */}
            {selectedFiles.length > 0 && (
              <div className="jd-queue-box animate-fade-in">
                <div className="queue-title-row">
                  <span className="queue-title-text">
                    Resume Queue ({selectedFiles.length})
                  </span>
                  <button
                    type="button"
                    className="btn-danger-link"
                    onClick={handleClearAll}
                    disabled={isProcessing}
                  >
                    <Trash2 size={13} /> Clear
                  </button>
                </div>

                <div className="queue-files-scroll">
                  {selectedFiles.map((file, idx) => (
                    <div key={`${file.name}-${idx}`} className="queue-file-row compact">
                      <div className="file-info-left">
                        <FileText size={15} className="file-icon-lead" />
                        <span className="file-name-text" title={file.name}>
                          {file.name}
                        </span>
                        <span className="file-size-badge">{formatFileSize(file.size)}</span>
                      </div>
                      <button
                        type="button"
                        className="btn-remove-file"
                        onClick={() => handleRemoveFile(idx)}
                        disabled={isProcessing}
                        aria-label={`Remove ${file.name}`}
                      >
                        <X size={14} />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Start Matching Action */}
            <div className="jd-action-wrap">
              <button
                id="run-jd-screening-btn"
                type="button"
                className="btn-primary full-width"
                onClick={handleRunScreening}
                disabled={isProcessing || selectedFiles.length === 0}
              >
                {isProcessing ? (
                  <>
                    <RefreshCw size={16} className="spin-animation" />
                    <span>Matching & Ranking Resumes...</span>
                  </>
                ) : (
                  <>
                    <Target size={16} />
                    <span>Match & Rank Resumes ({selectedFiles.length})</span>
                  </>
                )}
              </button>

              <div className="score-explanation-hint">
                <HelpCircle size={13} />
                <span>Ranks candidates using explainable TF-IDF similarity + skill coverage</span>
              </div>
            </div>

            {errorMessage && (
              <div className="alert-box alert-error animate-fade-in">
                <AlertCircle size={18} className="alert-icon" />
                <div className="alert-text">{errorMessage}</div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Ranked Candidate Results */}
      {screeningResult && (
        <section className="results-section animate-fade-in">
          {/* Header with Export */}
          <div className="results-banner-card">
            <div className="results-banner-info">
              <div className="results-badge">Screening Complete</div>
              <h2 className="results-title">
                Ranked Candidates for "{screeningResult.job_title}"
              </h2>
              <p className="results-formula-sub">
                Ranked by composite score ({Math.round(textSimWeight * 100)}% text + {Math.round(reqSkillsWeight * 100)}% req skills + {Math.round(prefSkillsWeight * 100)}% pref skills).
                Classifier confidence indicates independent 14-role ML classification.
              </p>
            </div>

            <button
              id="export-jd-word-btn"
              type="button"
              className="btn-export"
              onClick={handleExportJobReport}
              title="Export complete ranked candidate dossier to Word (.docx)"
            >
              <Download size={15} />
              <span>Export Word Report (.docx)</span>
            </button>
          </div>

          {/* Candidates Table */}
          <div className="table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th scope="col" style={{ width: '65px' }}>Rank</th>
                  <th scope="col">Candidate Name</th>
                  <th scope="col">Predicted Role</th>
                  <th scope="col" title="ML Model Classification Confidence (independent role prediction)">
                    <span className="header-with-info">
                      Classifier Conf.
                      <Info size={12} />
                    </span>
                  </th>
                  <th scope="col" title="Job-Match Score (TF-IDF text similarity + skills coverage formula)">
                    <span className="header-with-info">
                      Job-Match Score
                      <Info size={12} />
                    </span>
                  </th>
                  <th scope="col">Required Skills Coverage</th>
                  <th scope="col">Missing Skills</th>
                  <th scope="col" style={{ textAlign: 'right' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {screeningResult.candidates.map((cand) => (
                  <tr
                    key={cand.candidate_id}
                    className="table-row"
                    onClick={() => setActiveCandidate(cand)}
                  >
                    <td>
                      <span className={`rank-pill rank-${cand.rank}`}>
                        #{cand.rank > 0 ? cand.rank : '-'}
                      </span>
                    </td>

                    <td>
                      <div className="cell-name-box">
                        <strong className="cand-name">
                          {cand.name && cand.name !== 'Not found' ? cand.name : cand.filename}
                        </strong>
                        <span className="cand-email">{cand.email || cand.filename}</span>
                      </div>
                    </td>

                    <td>
                      <span className="role-badge">{cand.predicted_role}</span>
                    </td>

                    <td>
                      <div className="confidence-cell">
                        <div className="conf-progress-track">
                          <div
                            className="conf-progress-bar"
                            style={{ width: `${Math.min(100, cand.confidence || 0)}%` }}
                          />
                        </div>
                        <span className="conf-percent">{(cand.confidence || 0).toFixed(1)}%</span>
                      </div>
                    </td>

                    <td>
                      <div className="match-score-cell">
                        <span className="match-score-number">
                          {(cand.match_score || 0).toFixed(1)}%
                        </span>
                        <span
                          className={`match-tier-badge ${
                            cand.match_tier === 'High'
                              ? 'tier-high'
                              : cand.match_tier === 'Moderate'
                              ? 'tier-moderate'
                              : 'tier-low'
                          }`}
                        >
                          {cand.match_tier} Fit
                        </span>
                      </div>
                    </td>

                    <td>
                      <div className="coverage-cell">
                        <span className="coverage-ratio">
                          {cand.required_matched?.length || 0} / {cand.required_count || 0}
                        </span>
                        <div className="skills-inline-list">
                          {cand.required_matched?.map((skill) => (
                            <span key={skill} className="skill-pill skill-matched">
                              <CheckCircle2 size={10} /> {skill}
                            </span>
                          ))}
                          {(!cand.required_matched || cand.required_matched.length === 0) && (
                            <span className="text-muted-small">None matched</span>
                          )}
                        </div>
                      </div>
                    </td>

                    <td>
                      <div className="skills-inline-list">
                        {cand.required_missing?.map((skill) => (
                          <span key={skill} className="skill-pill skill-missing">
                            {skill}
                          </span>
                        ))}
                        {(!cand.required_missing || cand.required_missing.length === 0) && (
                          <span className="badge-all-covered">All required skills met</span>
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
                          title="View Candidate Evidence & Details"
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
              </tbody>
            </table>
          </div>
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
