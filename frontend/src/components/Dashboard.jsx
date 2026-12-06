import React from 'react';
import {
  Users,
  Target,
  ArrowRight,
  Sparkles,
  Layers,
  FileCheck2,
  FileSpreadsheet,
  CheckCircle2,
  Cpu,
  BookOpen
} from 'lucide-react';

const SUPPORTED_SPECIALIZATIONS = [
  { role: "Backend Developer", focus: "API design, microservices, databases, system performance, server architectures" },
  { role: "Cloud Engineer", focus: "AWS, Azure, GCP infrastructure, Kubernetes, CI/CD, Terraform, DevOps pipelines" },
  { role: "Cybersecurity Analyst", focus: "SOC monitoring, SIEM (Splunk/Sentinel), threat intelligence, penetration testing, vulnerability management" },
  { role: "Data Engineer", focus: "Scalable ETL/ELT pipelines, Apache Spark, Airflow, Kafka streaming, Snowflake, data warehousing" },
  { role: "Data Scientist", focus: "Predictive modeling, statistical analysis, Python, pandas, scikit-learn, hypothesis testing" },
  { role: "Database Administrator", focus: "PostgreSQL, Oracle, MySQL, performance tuning, clustering, high availability, backup & recovery" },
  { role: "DevOps Engineer", focus: "Kubernetes orchestration, Docker, CI/CD pipelines, GitOps, Terraform IaC, Prometheus & Grafana" },
  { role: "Frontend Developer", focus: "React, TypeScript, CSS3, modern UI/UX workflows, responsive design, state management" },
  { role: "Full Stack Developer", focus: "End-to-end architectures, frontend client frameworks, backend APIs, and DB integration" },
  { role: "Machine Learning Engineer", focus: "MLOps, deep learning, PyTorch, TensorFlow, NLP pipelines, model deployment" },
  { role: "Mobile App Developer (iOS/Android)", focus: "React Native, Flutter, Swift, Kotlin, native mobile capabilities and SDKs" },
  { role: "Python Developer", focus: "FastAPI, Flask, Django, automation scripting, data processing, backend engineering" },
  { role: "QA / Automation Test Engineer", focus: "Selenium, Cypress, Playwright, API testing with Postman/RestAssured, JMeter load testing" },
  { role: "UI/UX Designer", focus: "User research, high-fidelity Figma prototyping, wireframing, design systems, WCAG accessibility" },
];

export default function Dashboard({ setActiveTab }) {
  return (
    <div className="dashboard-container animate-fade-in">
      {/* Header section */}
      <section className="dashboard-hero">
        <div className="dashboard-hero-content">
          <div className="hero-eyebrow">
            <Sparkles size={14} className="eyebrow-icon" />
            <span>Recruitment Intelligence Platform</span>
          </div>
          <h1 className="dashboard-title">Resume Intelligence</h1>
          <p className="dashboard-subtitle">
            Screen resumes, discover technical talent, and compare candidates against job requirements.
          </p>
        </div>
      </section>

      {/* Two Primary Module Panels */}
      <section className="modules-grid" aria-label="Screening Modules">
        {/* Module A — Bulk Resume Screening */}
        <article className="module-panel module-panel-bulk">
          <div className="panel-header">
            <div className="panel-icon-wrap icon-bulk">
              <Users size={22} />
            </div>
            <div className="panel-badge">Module A</div>
          </div>

          <div className="panel-body">
            <h2 className="panel-title">Bulk Resume Screening</h2>
            <p className="panel-description">
              Screen 10–100+ PDF resumes in one batch. Extract candidate profiles, classify job roles using machine learning, identify technical skills, group candidates by specialization, and export comprehensive screening reports to Word.
            </p>

            <div className="capability-tags" aria-label="Module capabilities">
              <span className="capability-tag">Batch Processing</span>
              <span className="capability-tag">ML Classification</span>
              <span className="capability-tag">Word Reports</span>
            </div>
          </div>

          <div className="panel-footer">
            <button
              id="open-bulk-screening-btn"
              className="btn-module-primary"
              onClick={() => setActiveTab('bulk')}
            >
              <span>Open Bulk Screening</span>
              <ArrowRight size={16} />
            </button>
            <span className="panel-footnote">Supports batches from 1 to 100+ PDFs</span>
          </div>
        </article>

        {/* Module B — Job Description Screening */}
        <article className="module-panel module-panel-job">
          <div className="panel-header">
            <div className="panel-icon-wrap icon-job">
              <Target size={22} />
            </div>
            <div className="panel-badge">Module B</div>
          </div>

          <div className="panel-body">
            <h2 className="panel-title">Job Description Screening</h2>
            <p className="panel-description">
              Match multiple resumes against a specific job description using explainable TF-IDF similarity and required/preferred skill coverage. Compare candidates, identify missing skills, and rank results by job-match score.
            </p>

            <div className="capability-tags" aria-label="Module capabilities">
              <span className="capability-tag">Skill Matching</span>
              <span className="capability-tag">Candidate Ranking</span>
              <span className="capability-tag">Word Reports</span>
            </div>
          </div>

          <div className="panel-footer">
            <button
              id="open-job-matcher-btn"
              className="btn-module-secondary"
              onClick={() => setActiveTab('job')}
            >
              <span>Open Job Matcher</span>
              <ArrowRight size={16} />
            </button>
            <span className="panel-footnote">Configurable weights & skill gaps</span>
          </div>
        </article>
      </section>

      {/* Platform Technical Specifications (Real verified system info, no fake stats) */}
      <section className="system-specs-section">
        <div className="specs-card">
          <div className="specs-header">
            <div className="specs-title-row">
              <Cpu size={18} className="text-accent" />
              <h3 className="specs-title">Platform Architecture & Capabilities</h3>
            </div>
            <span className="specs-badge">FastAPI + Scikit-Learn</span>
          </div>

          <div className="specs-grid">
            <div className="spec-item">
              <div className="spec-icon-box">
                <Layers size={16} />
              </div>
              <div>
                <h4 className="spec-heading">14-Role ML Classifier</h4>
                <p className="spec-text">
                  Logistic Regression trained on real technical resumes with TF-IDF n-gram vectorization.
                </p>
              </div>
            </div>

            <div className="spec-item">
              <div className="spec-icon-box">
                <FileCheck2 size={16} />
              </div>
              <div>
                <h4 className="spec-heading">Token-Aware Skill Engine</h4>
                <p className="spec-text">
                  Multi-word alias normalization across programming languages, cloud stacks, and frameworks.
                </p>
              </div>
            </div>

            <div className="spec-item">
              <div className="spec-icon-box">
                <FileSpreadsheet size={16} />
              </div>
              <div>
                <h4 className="spec-heading">Microsoft Word Reports</h4>
                <p className="spec-text">
                  Formatted .docx dossiers with candidate executive summaries, skill breakdowns, and rankings.
                </p>
              </div>
            </div>

            <div className="spec-item">
              <div className="spec-icon-box">
                <BookOpen size={16} />
              </div>
              <div>
                <h4 className="spec-heading">Explainable Scoring</h4>
                <p className="spec-text">
                  Transparent breakdown separating ML classification confidence from job description text similarity.
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* 14 Supported Roles Grid */}
        <div className="roles-overview-card">
          <h3 className="roles-overview-title">
            <span>Supported Engineering Specializations</span>
            <span className="roles-count-pill">{SUPPORTED_SPECIALIZATIONS.length} Classes</span>
          </h3>
          <p className="roles-overview-subtitle">
            Resumes are automatically parsed and mapped to one of {SUPPORTED_SPECIALIZATIONS.length} core technical domains:
          </p>

          <div className="roles-chips-grid">
            {SUPPORTED_SPECIALIZATIONS.map((spec) => (
              <div key={spec.role} className="role-spec-card">
                <div className="role-spec-header">
                  <CheckCircle2 size={14} className="text-accent" />
                  <span className="role-spec-name">{spec.role}</span>
                </div>
                <p className="role-spec-desc">{spec.focus}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
