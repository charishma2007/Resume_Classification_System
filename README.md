<<<<<<< HEAD
# ResumeAI: Enterprise Resume Classification & Recruiter Screening Platform

An end-to-end recruiter platform combining Natural Language Processing (NLP), trained Machine Learning classification, transparent candidate ranking against Job Descriptions, and Microsoft Word (`.docx`) report generation.

---

## 🏛️ Platform Architecture

```text
               ┌─────────────────────────────────────────────────────────┐
               │           React 19 + Vite Recruiter Dashboard           │
               │  (Bulk Upload, JD Matcher, Single Predictor, Analytics) │
               └────────────────────────────┬────────────────────────────┘
                                            │  HTTP / multipart/form-data
                                            ▼
               ┌─────────────────────────────────────────────────────────┐
               │              FastAPI Asynchronous Gateway               │
               │                   (Port 8000 /main.py)                  │
               └────────────┬───────────────┬────────────────┬───────────┘
                            │               │                │
            ┌───────────────▼┐      ┌───────▼────────┐      ┌▼──────────────────┐
            │ routes/        │      │ routes/        │      │ routes/           │
            │ classification │      │ bulk_screening │      │ job_matching      │
            └───────┬────────┘      └───────┬────────┘      └───────┬───────────┘
                    │                       │                       │
                    └───────────────────────┼───────────────────────┘
                                            ▼
                       ┌────────────────────────────────────────┐
                       │           Core Engine Services         │
                       ├────────────────────────────────────────┤
                       │ • pdf_service (OCR-detection & parsing)│
                       │ • candidate_info_service (Name/Contact)│
                       │ • skill_extraction_service (Taxonomy)  │
                       │ • classification_service (8-Role ML)   │
                       │ • job_matching_service (TF-IDF Match)  │
                       │ • report_service (python-docx Docs)    │
                       └────────────────────────────────────────┘
```

---

## 📁 Directory Structure

```text
nlp final/
├── ML/
│   ├── training.ipynb                # Original model experimentation notebook
│   ├── Resume.csv                    # Training dataset (8 specialized technical roles)
│   ├── model.pkl                     # Pre-trained LogisticRegression classifier (8 classes)
│   └── tfidf.pkl                     # Pre-trained TfidfVectorizer (vocabulary: 1163 features)
│
├── backend/
│   ├── main.py                       # FastAPI application entry point & router mounting
│   ├── requirements.txt              # Backend dependencies (fastapi, python-docx, pypdf...)
│   ├── routes/
│   │   ├── classification.py         # Single resume classification endpoint (backward compatible)
│   │   ├── bulk_screening.py         # Module A: Asynchronous bulk upload & metrics
│   │   ├── job_matching.py           # Module B: Job description ranking & skill matching
│   │   └── reports.py                # Word (.docx) export endpoints for batches & candidates
│   ├── services/
│   │   ├── pdf_service.py            # Defensive PDF text extraction & scanned/OCR detection
│   │   ├── candidate_info_service.py # Name, email, and phone number extractor
│   │   ├── skill_extraction_service.py # Categorized skill taxonomy, aliases & snippets
│   │   ├── classification_service.py # Model inference, probability distribution & confidence
│   │   ├── job_matching_service.py   # TF-IDF cosine similarity & composite scoring formula
│   │   ├── report_service.py         # Microsoft Word report generator (python-docx)
│   │   └── storage_service.py        # In-memory screening session storage
│   ├── schemas/
│   │   └── screening.py              # Pydantic schemas for requests and responses
│   └── tests/
│       └── test_screening_platform.py # 12 comprehensive unit and integration tests
│
├── frontend/
│   ├── package.json                  # React 19, Vite, Lucide-react
│   ├── vite.config.js                # Vite build configuration
│   ├── index.html                    # HTML entry point with dark-theme styling
│   └── src/
│       ├── App.jsx                   # Tabbed application shell & status monitoring
│       ├── App.css                   # Glassmorphic dark styling, animations & responsive layout
│       ├── index.css                 # Base theme tokens & color palettes
│       ├── main.jsx                  # React application bootstrap
│       └── components/
│           ├── Navbar.jsx            # Universal branding & module tabs
│           ├── BulkScreening.jsx     # Module A: Multi-resume batch screening & dashboard
│           ├── JobDescriptionScreening.jsx # Module B: Job Description matcher & ranking
│           ├── SingleClassifier.jsx  # Preserved single-resume classification module
│           ├── CandidateDetailModal.jsx # Deep candidate dossier & probability breakdowns
│           └── DashboardOverview.jsx # Recruitment platform overview & ethical notice
│
├── sample_resumes/
│   ├── frontend_developer_sample.pdf # Sample React / TypeScript profile for testing
│   └── data_scientist_sample.pdf     # Sample Python / NLP / Data Science profile
│
└── test_e2e_workflow.py              # Full end-to-end verification script
```

---

## 🏷️ Supported Technical Job Profiles (8 Classes)

The trained Logistic Regression model classifies resumes across 8 domains:

| Class ID | Specialization Category | Core Technical Indicators |
| :---: | :--- | :--- |
| `0` | **Backend Developer** | REST APIs, Microservices, Databases, Java, Go, Node.js, C# |
| `1` | **Cloud Engineer** | AWS, Azure, GCP, Kubernetes, Docker, Terraform, CI/CD |
| `2` | **Data Scientist** | Statistical Modeling, Python, pandas, scikit-learn, Analytics |
| `3` | **Frontend Developer** | React, TypeScript, JavaScript, CSS3, HTML5, Webpack/Vite |
| `4` | **Full Stack Developer** | Client frameworks, Server architectures, End-to-end DB integrations |
| `5` | **Machine Learning Engineer** | PyTorch, TensorFlow, Deep Learning, MLOps, NLP, Computer Vision |
| `6` | **Mobile App Developer (iOS/Android)** | Flutter, React Native, Swift, Kotlin, iOS/Android SDKs |
| `7` | **Python Developer** | FastAPI, Django, Flask, Scripting, Automation, Data Processing |

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+
- Node.js 18+

### 2. Backend Setup & Run

Open a terminal in the root directory:

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

The API will be operational at:
- Swagger Documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Health Check: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

### 3. Frontend Setup & Run

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open your browser at:
- Recruiter Dashboard: [http://127.0.0.1:5173/](http://127.0.0.1:5173/)

---

## 🧪 Testing and Verification

### Backend Unit & Integration Tests (12 Tests)
Run the automated test suite covering PDF extraction, scanned PDF detection, candidate info parsing, skill taxonomy & aliases, classification, job matching, and docx generation:

```bash
cd backend
python -m unittest tests.test_screening_platform
```

### Full End-to-End Workflow Verification
Execute the automated end-to-end test script across all 8 scenarios:

```bash
python test_e2e_workflow.py
```

### Frontend Build & Lint Verification
```bash
cd frontend
npm run lint
npm run build
```

---

## ⚙️ Scoring Pipeline & Explainability

### Module B Job-Match Scoring Formula
The Job Match Score is computed using transparent engineering heuristics:

$$\text{Match Score} = \left( W_{\text{sim}} \times \text{Text Sim} \right) + \left( W_{\text{req}} \times \text{Req Coverage} \right) + \left( W_{\text{pref}} \times \text{Pref Coverage} \right)$$

- **Text Similarity (Default 50%)**: Dedicated n-gram TF-IDF cosine similarity between the Job Description text and the resume text.
- **Required Skills Coverage (Default 40%)**: Ratio of matched mandatory skills to total required skills using token-aware alias matching.
- **Preferred Skills Coverage (Default 10%)**: Ratio of matched preferred skills to total preferred skills.

### Match Tiers
- **High Match**: Score $\ge 75\%$
- **Moderate Match**: $50\% \le \text{Score} < 75\%$
- **Low Match**: $\text{Score} < 50\%$

### Token-Aware Skill Extraction & Aliases
To avoid substring false positives (e.g. matching `Java` inside `JavaScript` or `C` inside `CSS`):
- Uses boundary-aware regular expressions: `\bjava\b(?!\s*script)`, `(?<![a-zA-Z0-9])c\+\+`.
- Canonicalizes common technical aliases:
  - `JS` → `JavaScript`
  - `TS` → `TypeScript`
  - `ReactJS` / `React.js` → `React`
  - `Node.js` / `NodeJS` → `Node.js`
  - `sklearn` → `scikit-learn`
  - `Postgres` → `PostgreSQL`
  - `k8s` → `Kubernetes`
  - `FastAPI`, `Docker`, `PyTorch`, `AWS`, etc.
- Extracts contextual **Resume Evidence Excerpts** to show recruiters where a skill was identified in the text.

---

## 📄 Word (.docx) Export Reports

The system generates styled Microsoft Word documents via `python-docx`:

1. **Bulk Screening Batch Report**: Executive summary, total uploaded, success/failed counts, specialization distribution table, candidate roster, and individual candidate dossiers.
2. **Job Description Screening Report**: Job title & requirements, scoring weights, ranked candidate table, matched & missing skills, evidence excerpts, and human review notices.
3. **Individual Candidate Dossier**: Complete single candidate evaluation including contact info, role confidence, 8-class probability distribution, categorized skills, and resume quotes.

---

## 🛡️ Privacy, Security & Ethical AI Guidelines

- **Assistive Technology**: Automated scores and ML role confidence are designed to accelerate high-volume resume triage. They do not replace human recruitment judgment.
- **Fair Screening**: Demographic attributes (names, gender, age, location) are excluded from matching scores.
- **Defensive Ingestion**: Only PDF files are accepted (`%PDF` header validation). File uploads are limited to 15MB per document and 100 documents per batch. Scanned or empty PDFs are flagged as `OCR Required` rather than returning ungrounded predictions.
=======
# Resume_Classification_System
>>>>>>> 977d49888f4a746c62c92a9ddbc1eb446b921ef9
