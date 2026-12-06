import React from 'react';
import {
  Users,
  Target,
  FileCheck,
  ShieldCheck,
  Sparkles,
  Layers,
  CheckCircle2
} from 'lucide-react';

const CATEGORIES_INFO = [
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

export default function DashboardOverview({ setActiveTab }) {
  return (
    <div className="module-container">
      {/* Hero Welcome */}
      <div className="overview-hero-card">
        <div className="hero-content">
          <div className="hero-badge">
            <Sparkles size={14} /> Next-Gen Recruitment Intelligence
          </div>
          <h2 className="hero-title">Intelligent Candidate Screening & Matching</h2>
          <p className="hero-desc">
            Empower recruiters with automated resume parsing, machine learning role classification,
            token-aware skill extraction, and explainable job matching with Microsoft Word exports.
          </p>

          <div className="hero-actions">
            <button className="btn-predict" onClick={() => setActiveTab('bulk')}>
              <Users size={16} /> Open Bulk Screening
            </button>
            <button className="btn-secondary" onClick={() => setActiveTab('job')}>
              <Target size={16} /> Open Job Description Matcher
            </button>
          </div>
        </div>
      </div>

      {/* Feature Cards Grid */}
      <div className="features-grid">
        <div className="feature-card" onClick={() => setActiveTab('bulk')}>
          <div className="feature-icon indigo">
            <Users size={22} />
          </div>
          <h3 className="feature-title">Module A: Bulk Screening</h3>
          <p className="feature-desc">
            Screen 10 to 100+ PDF resumes in one batch. Classify roles, detect skills, group
            candidates by specialization, and export complete batch dossiers to Word (.docx).
          </p>
          <div className="feature-link">Launch Module A →</div>
        </div>

        <div className="feature-card" onClick={() => setActiveTab('job')}>
          <div className="feature-icon cyan">
            <Target size={22} />
          </div>
          <h3 className="feature-title">Module B: Job Matcher</h3>
          <p className="feature-desc">
            Enter a job title and description. Compare resumes using explainable TF-IDF similarity
            and required/preferred skill coverage. Rank candidates from best fit to lowest.
          </p>
          <div className="feature-link">Launch Module B →</div>
        </div>

        <div className="feature-card" onClick={() => setActiveTab('single')}>
          <div className="feature-icon emerald">
            <FileCheck size={22} />
          </div>
          <h3 className="feature-title">Single Resume Classifier</h3>
          <p className="feature-desc">
            Instant profile classification for a single candidate. Displays model confidence,
            14-role probability distribution, and extracted skills.
          </p>
          <div className="feature-link">Launch Single Classifier →</div>
        </div>
      </div>

      {/* Supported Roles Section */}
      <div className="main-card" style={{ marginTop: '32px' }}>
        <h3 className="card-section-title">
          <Layers size={18} /> Supported Technical Specializations (14 Categories)
        </h3>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '18px' }}>
          Trained on real-world engineering resumes using TF-IDF feature extraction and multi-class
          Logistic Regression:
        </p>

        <div className="categories-details-grid">
          {CATEGORIES_INFO.map((item, idx) => (
            <div key={idx} className="role-info-card">
              <div className="role-info-header">
                <CheckCircle2 size={15} className="text-indigo" />
                <strong>{item.role}</strong>
              </div>
              <p className="role-info-desc">{item.focus}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Ethics & Recruiter Notice */}
      <div className="ethical-notice-card" style={{ marginTop: '24px' }}>
        <div className="notice-icon">
          <ShieldCheck size={22} />
        </div>
        <div>
          <h4 className="notice-title">Human-in-the-Loop Screening Principles</h4>
          <p className="notice-desc">
            Automated ranking and model confidence are assistive tools designed to reduce manual
            scanning time for high-volume recruitment. Demographic attributes, names, or non-technical
            factors are excluded from scoring. Human recruiters should always review full candidate
            portfolios and conduct interviews before hiring decisions.
          </p>
        </div>
      </div>
    </div>
  );
}
