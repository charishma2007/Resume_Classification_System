import React, { useEffect } from 'react';
import {
  X,
  FileText,
  Mail,
  Phone,
  CheckCircle2,
  AlertTriangle,
  Download,
  Info,
  Sparkles,
  Award,
  Layers,
  Quote,
  Check
} from 'lucide-react';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export default function CandidateDetailModal({ candidate, onClose }) {
  // Handle ESC key to close modal
  useEffect(() => {
    if (!candidate) return;
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [candidate, onClose]);

  if (!candidate) return null;

  const handleExportWord = () => {
    if (!candidate.candidate_id) return;
    const exportUrl = `${API_BASE_URL}/reports/candidate/${candidate.candidate_id}/word`;
    window.open(exportUrl, '_blank');
  };

  const probabilities = candidate.probabilities || {};
  const evidence = candidate.evidence_snippets || {};
  const skillsByCat = candidate.skills_by_category || {};

  return (
    <div className="modal-backdrop" onClick={onClose} role="presentation">
      <div
        className="modal-container animate-fade-in"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-candidate-name"
      >
        {/* Modal Header */}
        <div className="modal-header">
          <div className="modal-title-wrap">
            <div className="modal-avatar">
              <FileText size={22} />
            </div>
            <div>
              <h2 id="modal-candidate-name" className="modal-cand-name">
                {candidate.name && candidate.name !== 'Not found'
                  ? candidate.name
                  : candidate.filename}
              </h2>
              <div className="modal-cand-meta">
                <span className="meta-item">
                  <Mail size={13} /> {candidate.email || 'Not found'}
                </span>
                <span className="meta-item">
                  <Phone size={13} /> {candidate.phone || 'Not found'}
                </span>
                <span className="meta-item">
                  <FileText size={13} /> {candidate.filename}
                </span>
              </div>
            </div>
          </div>

          <div className="modal-header-actions">
            <button
              type="button"
              className="btn-export-sm"
              onClick={handleExportWord}
              title="Download Microsoft Word Dossier"
            >
              <Download size={14} />
              <span>Export Word (.docx)</span>
            </button>
            <button
              type="button"
              className="btn-modal-close"
              onClick={onClose}
              title="Close modal (Esc)"
              aria-label="Close"
            >
              <X size={18} />
            </button>
          </div>
        </div>

        {/* Modal Body */}
        <div className="modal-body">
          {/* Status & Match Overview Banner */}
          <div className="modal-metrics-grid">
            {/* ML Classification Card */}
            <div className="modal-metric-card">
              <div className="metric-label">
                <Sparkles size={13} /> ML Predicted Specialization
              </div>
              <div className="metric-primary-value">{candidate.predicted_role}</div>
              <div className="metric-progress-wrap">
                <div className="metric-progress-info">
                  <span>Model Confidence</span>
                  <span className="metric-pct">{(candidate.confidence || 0).toFixed(1)}%</span>
                </div>
                <div className="progress-track">
                  <div
                    className="progress-fill fill-accent"
                    style={{ width: `${Math.min(100, Math.max(0, candidate.confidence || 0))}%` }}
                  />
                </div>
              </div>
              <div className="metric-footnote">
                <Info size={11} />
                <span>Multinomial probability across {Object.keys(probabilities).length || 14} technical classes.</span>
              </div>
            </div>

            {/* If Job Match Data is Present */}
            {candidate.match_score !== undefined && (
              <div className="modal-metric-card">
                <div className="metric-label">
                  <Award size={13} /> Job-Match Score
                </div>
                <div className="metric-score-row">
                  <span className="metric-primary-value">{(candidate.match_score || 0).toFixed(1)}%</span>
                  <span
                    className={`tier-pill ${
                      candidate.match_tier === 'High'
                        ? 'tier-high'
                        : candidate.match_tier === 'Moderate'
                        ? 'tier-moderate'
                        : 'tier-low'
                    }`}
                  >
                    {candidate.match_tier} Fit
                  </span>
                </div>

                {candidate.score_breakdown && (
                  <div className="breakdown-grid">
                    <div className="breakdown-row">
                      <span>Text Similarity:</span>
                      <strong>{(candidate.score_breakdown.text_similarity_pct || 0).toFixed(1)}%</strong>
                    </div>
                    <div className="breakdown-row">
                      <span>Required Skills:</span>
                      <strong>{(candidate.score_breakdown.required_skill_coverage_pct || 0).toFixed(1)}%</strong>
                    </div>
                    <div className="breakdown-row">
                      <span>Preferred Skills:</span>
                      <strong>{(candidate.score_breakdown.preferred_skill_coverage_pct || 0).toFixed(1)}%</strong>
                    </div>
                  </div>
                )}
                <div className="metric-footnote">
                  <Info size={11} />
                  <span>Explainable composite similarity against job requirements.</span>
                </div>
              </div>
            )}
          </div>

          {/* Job Requirements Fit Section (If in Job Match mode) */}
          {(candidate.matched_required_skills?.length > 0 ||
            candidate.missing_required_skills?.length > 0 ||
            candidate.required_matched?.length > 0 ||
            candidate.required_missing?.length > 0) && (
            <div className="modal-section">
              <h3 className="section-title">Job Requirements Skill Alignment</h3>
              <div className="skills-fit-grid">
                <div className="fit-panel fit-matched">
                  <div className="fit-panel-title">
                    <CheckCircle2 size={14} className="text-success" />
                    <span>Matched Required Skills</span>
                  </div>
                  <div className="chips-flow">
                    {(candidate.matched_required_skills || candidate.required_matched || []).map((s) => (
                      <span key={s} className="skill-chip chip-matched">
                        <Check size={11} /> {s}
                      </span>
                    ))}
                    {!(candidate.matched_required_skills || candidate.required_matched)?.length && (
                      <span className="text-muted-inline">No required skills found</span>
                    )}
                  </div>
                </div>

                <div className="fit-panel fit-missing">
                  <div className="fit-panel-title">
                    <AlertTriangle size={14} className="text-warning" />
                    <span>Missing Required Skills</span>
                  </div>
                  <div className="chips-flow">
                    {(candidate.missing_required_skills || candidate.required_missing || []).map((s) => (
                      <span key={s} className="skill-chip chip-missing">
                        {s}
                      </span>
                    ))}
                    {!(candidate.missing_required_skills || candidate.required_missing)?.length && (
                      <span className="text-success-inline">✓ All required skills detected</span>
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* All Roles Probabilities */}
          {Object.keys(probabilities).length > 0 && (
            <div className="modal-section">
              <h3 className="section-title">
                <Layers size={14} /> {Object.keys(probabilities).length || 14}-Role Classification Probability Distribution
              </h3>
              <div className="prob-bars-grid">
                {Object.entries(probabilities)
                  .sort((a, b) => b[1] - a[1])
                  .map(([role, prob]) => (
                    <div key={role} className="prob-item">
                      <div className="prob-labels">
                        <span className="prob-role-name">{role}</span>
                        <span className="prob-val">{prob.toFixed(1)}%</span>
                      </div>
                      <div className="prob-track">
                        <div
                          className={`prob-fill ${
                            role === candidate.predicted_role ? 'prob-fill-primary' : ''
                          }`}
                          style={{ width: `${Math.max(2, prob)}%` }}
                        />
                      </div>
                    </div>
                  ))}
              </div>
            </div>
          )}

          {/* Extracted Skills Categorized */}
          {Object.keys(skillsByCat).length > 0 && (
            <div className="modal-section">
              <h3 className="section-title">Extracted Candidate Skills by Category</h3>
              <div className="skills-categorized-grid">
                {Object.entries(skillsByCat).map(([cat, skills]) => (
                  <div key={cat} className="skill-cat-card">
                    <div className="skill-cat-header">{cat}</div>
                    <div className="chips-flow">
                      {skills.map((s) => (
                        <span key={s} className="skill-chip chip-neutral">
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Evidence Snippets */}
          {Object.keys(evidence).length > 0 && (
            <div className="modal-section">
              <h3 className="section-title">
                <Quote size={14} /> Contextual Resume Evidence
              </h3>
              <div className="evidence-grid">
                {Object.entries(evidence).slice(0, 6).map(([skill, snippet]) => (
                  <div key={skill} className="evidence-card">
                    <span className="evidence-skill-tag">{skill}</span>
                    <p className="evidence-snippet">"{snippet}"</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Modal Footer */}
        <div className="modal-footer">
          <div className="modal-disclaimer">
            Automated screening is designed as an assistive tool for recruiters. Please review the full resume before final hiring decisions.
          </div>
          <button type="button" className="btn-secondary" onClick={onClose}>
            Close Dossier
          </button>
        </div>
      </div>
    </div>
  );
}
