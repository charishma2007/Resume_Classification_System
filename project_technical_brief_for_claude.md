# Technical Project Brief — Resume Intelligence Platform
## (Give this entire document to Claude to generate the Word report)

---

## INSTRUCTIONS TO CLAUDE

You are being asked to create a **professional academic/technical project report in Microsoft Word (.docx) format** for a college NLP (Natural Language Processing) final project. Use the complete technical details below to write a structured, formal report. Do NOT invent or guess any details — everything is provided. The student will also separately provide you with:
1. A **problem statement** (to be added in the Problem Statement section)
2. **Website screenshots** (to be embedded in the System Interface section)

Use formal academic language. The report should be submission-ready for a university NLP course.

---

## PROJECT TITLE
**Resume Intelligence: An NLP-Powered Resume Classification and Recruiter Screening Platform**

---

## PROJECT OVERVIEW

This is a **full-stack, end-to-end NLP project** that automates the process of resume screening and candidate classification for recruiters. It combines machine learning, natural language processing, and a modern web interface.

The platform supports three core workflows:
1. **Single Resume Classification** — Upload one PDF resume → get the predicted job role with confidence score
2. **Bulk Resume Screening (Module A)** — Upload up to 100 PDF resumes at once → batch classification with analytics
3. **Job Description-Based Matching (Module B)** — Match resumes against a job description using a composite scoring formula

The system outputs Microsoft Word `.docx` reports for download.

---

## TECHNOLOGY STACK

| Layer | Technology |
|-------|-----------|
| **ML / NLP Core** | Python, scikit-learn, NLTK, NumPy, Pandas |
| **Backend API** | FastAPI (Python), Uvicorn (ASGI server) |
| **PDF Processing** | pypdf |
| **Report Generation** | python-docx |
| **Frontend** | React 19, Vite, JavaScript (JSX) |
| **Data Format** | CSV (training data), Pickle (model serialization) |

---

## DATASET

### Base Dataset
- **File:** `Resume.csv`
- **Source:** Kaggle Resume Dataset (publicly available)
- **Original size:** 962 resumes across 8 job categories

### Dataset Expansion (Custom-built)
A custom Python script (`expand_dataset.py`) was written to **synthetically generate 288 additional resumes** across **6 new job categories** that were missing from the original dataset. This was done to improve the model's coverage of modern tech roles.

**6 new categories added (48 resumes each):**
| New Category | Key Skills Covered |
|---|---|
| DevOps Engineer | Kubernetes, Docker, Terraform, CI/CD, Jenkins, Prometheus, GitOps |
| Data Engineer | Apache Spark, Airflow, Kafka, Snowflake, dbt, ETL, Databricks |
| Cybersecurity Analyst | SIEM, Splunk, Metasploit, Penetration Testing, MITRE ATT&CK, SOC |
| QA / Automation Test Engineer | Selenium, Cypress, Playwright, JMeter, BDD, Cucumber |
| UI/UX Designer | Figma, Adobe XD, Wireframing, Usability Testing, Design Systems |
| Database Administrator | PostgreSQL, Oracle, MySQL, Patroni, RMAN, High Availability |

### Synthetic Resume Generation Method
Each synthetic resume was generated using **template-based random composition**:
- A pool of intro sentences, tool descriptions, and achievement sentences was defined for each category
- A Python `random.choice()` loop combined them into realistic, varied resume paragraphs
- `random.seed(42)` was used for **reproducibility**
- Each generated resume is approximately 200–300 words and sounds like a real professional resume

### Final Dataset
- **Total resumes:** 1,250 (962 original + 288 synthetic)
- **Total categories (classes):** 14
- The 14 categories are listed in the Model section below

---

## TEXT PREPROCESSING (NLP Pipeline)

Before feeding text into the ML model, each resume is cleaned using the following **NLP preprocessing steps** (implemented in `train_model.py` and replicated identically in `classification_service.py` for inference):

### Step 1 — URL Removal
```
Pattern: https?://\S+|www\.\S+
```
All URLs (http, https, www links) are stripped from the resume text to remove noise.

### Step 2 — Email Removal
```
Pattern: \b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b
```
Email addresses are removed to ensure they don't mislead the model.

### Step 3 — Punctuation and Special Character Removal
```
Pattern: [^\w\s]
```
All non-alphanumeric characters (commas, dots, brackets, etc.) are removed.

### Step 4 — Stopword Removal
Using **NLTK's English stopword corpus**, common words like "the", "and", "is", "a" are removed. This reduces vocabulary noise and focuses the model on domain-specific technical terms.

### Result
After cleaning, each resume becomes a bag of meaningful technical keywords, e.g.:
- Before: "Experienced in building REST APIs with Node.js and PostgreSQL."
- After: "Experienced building REST APIs Node js PostgreSQL"

---

## FEATURE EXTRACTION — TF-IDF

**Method:** Term Frequency – Inverse Document Frequency (TF-IDF)

**Implementation:** `sklearn.feature_extraction.text.TfidfVectorizer`

**Parameters:**
- `max_features = 2500` — Only the top 2,500 most informative terms are kept
- `ngram_range = (1, 2)` — Both unigrams (single words) and bigrams (two-word phrases) are extracted

**Why TF-IDF?**
TF-IDF is ideal for text classification because:
- Words that appear frequently in a specific resume but rarely across all resumes (like "kubernetes", "pyspark", "figma") get **high scores**
- Generic words that appear everywhere get **low scores** (already further reduced by stopword removal)
- Bigrams capture important technical compound terms like "machine learning", "deep learning", "data pipeline", "continuous integration"

**Output:** A sparse matrix of shape `(1250, 2500)` — 1,250 resume vectors, each with 2,500 TF-IDF features

---

## MACHINE LEARNING MODEL

### Algorithm: Logistic Regression
**Implementation:** `sklearn.linear_model.LogisticRegression`

**Hyperparameters:**
- `max_iter = 1000` — Maximum optimization iterations for convergence
- `C = 2.0` — Regularization parameter (inverse of regularization strength). C=2.0 means moderate regularization, allowing the model to fit the training data more closely than the default C=1.0
- `random_state = 42` — For reproducibility

### Why Logistic Regression?
For this NLP classification task, Logistic Regression was chosen because:
1. **High performance on TF-IDF sparse matrices** — It's a linear model that works well with high-dimensional sparse text features
2. **Multi-class probability output** — Naturally provides class probabilities via softmax (used for confidence scores)
3. **Fast inference** — Sub-millisecond prediction per resume
4. **Interpretable** — Coefficients show which words are most important for each class

### Training Strategy
- **Train/Test Split:** 80% training, 20% testing (`test_size=0.2`)
- **Stratified Split:** `stratify=y` ensures each class is proportionally represented in train and test sets
- **Production Model:** After evaluation on the test split, a final model is trained on the **entire dataset** (100%) and serialized to `model.pkl` for production use

### Model Serialization
Both the model and vectorizer are saved using Python's `pickle` library:
- `model.pkl` — Trained LogisticRegression classifier (~280 KB)
- `tfidf.pkl` — Fitted TfidfVectorizer with vocabulary (~108 KB)

---

## THE 14 JOB CATEGORIES (Model Output Classes)

The model classifies resumes into one of these 14 technical roles:

| Class ID | Role |
|----------|------|
| 0 | Backend Developer |
| 1 | Cloud Engineer |
| 2 | Cybersecurity Analyst |
| 3 | Data Engineer |
| 4 | Data Scientist |
| 5 | Database Administrator |
| 6 | DevOps Engineer |
| 7 | Frontend Developer |
| 8 | Full Stack Developer |
| 9 | Machine Learning Engineer |
| 10 | Mobile App Developer (iOS/Android) |
| 11 | Python Developer |
| 12 | QA / Automation Test Engineer |
| 13 | UI/UX Designer |

---

## INFERENCE PIPELINE (How a Resume Gets Classified)

When a user uploads a PDF resume, the following happens in order:

### Step 1 — PDF Text Extraction (`pdf_service.py`)
- The PDF is read using `pypdf.PdfReader`
- PDF header signature (`%PDF`) is validated — invalid files are rejected
- If the PDF is scanned/image-based (less than 25 printable characters extracted), it is flagged as **"OCR Required"** rather than making a wrong prediction
- File size limit: **15 MB** per file

### Step 2 — Candidate Info Extraction (`candidate_info_service.py`)
- **Name** is extracted from the filename or first lines of the resume text using heuristics
- **Email** is extracted using the regex pattern `\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b`
- **Phone number** is extracted using patterns matching common Indian and international phone formats

### Step 3 — Skill Extraction (`skill_extraction_service.py`)
A custom **multi-category skill taxonomy** of 9 categories and 100+ skills is used, with **token-aware boundary-matching regexes** to avoid false positives:

**Skill Categories:**
1. Programming Languages (Python, Java, JavaScript, TypeScript, Go, Swift, Kotlin, etc.)
2. Frameworks & Libraries (React, Django, FastAPI, Spring Boot, Flutter, etc.)
3. Databases & Storage (PostgreSQL, MongoDB, Redis, DynamoDB, etc.)
4. Cloud & DevOps (AWS, Azure, GCP, Docker, Kubernetes, Terraform, etc.)
5. Machine Learning & NLP (scikit-learn, TensorFlow, PyTorch, BERT, etc.)
6. Tools & Platforms (Kafka, Airflow, Snowflake, Tableau, Power BI, etc.)
7. Cybersecurity & Infrastructure (SIEM, Splunk, Penetration Testing, etc.)
8. QA & Test Automation (Selenium, Cypress, Playwright, JMeter, etc.)
9. UI/UX & Product Design (Figma, Adobe XD, Wireframing, etc.)

**Alias canonicalization** (avoids duplicate detections):
- `ReactJS` / `React.js` → `React`
- `sklearn` → `scikit-learn`
- `k8s` → `Kubernetes`
- `Postgres` → `PostgreSQL`
- `JS` → `JavaScript`, `TS` → `TypeScript`

**Boundary-aware regex examples** (avoids substring matching):
- `\bjava\b(?!\s*script)` — matches "Java" but NOT "JavaScript"
- `(?<![a-zA-Z0-9])c\+\+` — matches "C++" precisely
- `\bnlp\b` — matches "NLP" only as a whole token

For every matched skill, a **contextual evidence snippet** (~100 characters) is extracted from the resume text to show recruiters exactly where the skill appeared.

### Step 4 — ML Classification with Confidence Calibration (`classification_service.py`)

**Base Classification:**
1. The cleaned resume text is transformed by the TF-IDF vectorizer
2. The Logistic Regression model computes raw decision function scores (logits) for all 14 classes
3. The predicted class is the one with the highest logit

**Skill-Based Confidence Boosting:**
A domain keyword taxonomy (`ROLE_SKILL_KEYWORDS`) maps each of the 14 roles to key technical skills. When extracted skills match the predicted role's domain keywords, small boosts are added to the logits:
```
boost = min(0.60, total_keyword_hits × 0.12)
```
This makes the confidence score more grounded in actual resume evidence.

**Temperature Scaling for Confidence Calibration:**
Raw softmax probabilities from a 14-class model tend to be diluted (overconfident or underconfident). Temperature scaling was applied:
```
Temperature T = 0.28
scaled_logits = logits / T
probabilities = softmax(scaled_logits)
```
T=0.28 was empirically chosen to produce realistic confidence percentages in the range of **75%–95% for clearly matching resumes**.

**Output:**
- `predicted_role` — The classified job title
- `confidence` — A calibrated confidence % (0–100)
- `probabilities` — A dictionary of all 14 roles and their probabilities

---

## MODULE B — JOB DESCRIPTION MATCHING (`job_matching_service.py`)

This module compares a candidate's resume against a recruiter-provided **Job Description (JD)** to compute a **composite match score**.

### Scoring Formula

```
Match Score = (W_sim × Text Similarity%) + (W_req × Required Skill Coverage%) + (W_pref × Preferred Skill Coverage%)
```

**Default Weights:**
- Text Similarity: **50%**
- Required Skills Coverage: **40%**
- Preferred Skills Coverage: **10%**

### How Each Component is Calculated

**1. Text Similarity (50%)**
- Uses a **dedicated TF-IDF Cosine Similarity** between the cleaned JD text and the cleaned resume text
- A fresh `TfidfVectorizer(ngram_range=(1,2), max_features=2000)` is fit on the two documents
- `cosine_similarity(jd_vector, resume_vector)` gives a score from 0.0 to 1.0
- Multiplied by 100 to get a percentage

**2. Required Skills Coverage (40%)**
- The recruiter inputs a list of required skills (e.g., "Python, FastAPI, PostgreSQL")
- Each required skill is matched against the candidate's extracted skills using the alias-aware taxonomy
- `Required Coverage % = matched_count / total_required_count × 100`

**3. Preferred Skills Coverage (10%)**
- Same process as required skills, but for nice-to-have skills
- Lower weight since these are optional

### Match Tiers
| Score | Tier |
|-------|------|
| ≥ 75% | **High Match** |
| 50%–74% | **Moderate Match** |
| < 50% | **Low Match** |

### Additional Outputs
- `matched_required_skills` — Which required skills the candidate has
- `missing_required_skills` — Which required skills are absent
- `additional_skills` — Skills the candidate has that weren't in the JD
- `unmatched_jd_terms` — Skills mentioned in the JD body that the candidate lacks
- `evidence_snippets` — Resume quotes showing where each skill was found

---

## SYSTEM ARCHITECTURE

```
┌─────────────────────────────────────────────────────────┐
│           React 19 + Vite Recruiter Dashboard           │
│  (Bulk Upload, JD Matcher, Single Predictor, Analytics) │
└────────────────────────────┬────────────────────────────┘
                             │  HTTP / multipart/form-data
                             ▼
┌─────────────────────────────────────────────────────────┐
│              FastAPI Asynchronous Gateway               │
│                   (Port 8000 / main.py)                 │
└────────────┬───────────────┬────────────────┬───────────┘
             │               │                │
  ┌──────────▼──────┐ ┌──────▼──────────┐ ┌──▼────────────────┐
  │ /predict        │ │ /screen/bulk    │ │ /match            │
  │ Single Resume   │ │ Batch of 100    │ │ JD-based ranking  │
  └──────────┬──────┘ └──────┬──────────┘ └──┬────────────────┘
             └───────────────┼───────────────┘
                             ▼
              ┌────────────────────────────────────────┐
              │           Core Engine Services         │
              │ • pdf_service      (OCR detection)     │
              │ • candidate_info   (Name/Email/Phone)  │
              │ • skill_extraction (Taxonomy + Regex)  │
              │ • classification   (TF-IDF + LogReg)  │
              │ • job_matching     (Cosine Similarity) │
              │ • report_service   (python-docx)       │
              └────────────────────────────────────────┘
```

---

## API ENDPOINTS (FastAPI Backend)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check, lists all supported roles |
| GET | `/health` | Model load status and class count |
| GET | `/categories` | Lists all 14 job categories |
| POST | `/predict` | Classify a single PDF resume |
| POST | `/screen/bulk` | Batch screen up to 100 PDF resumes |
| GET | `/screen/bulk/{batch_id}` | Retrieve a saved batch result |
| GET | `/screen/bulk/{batch_id}/candidates` | Filter, sort, paginate candidates |
| POST | `/match` | Match resumes against a job description |
| GET | `/reports/bulk/{batch_id}` | Download bulk screening Word report |
| GET | `/reports/candidate/{batch_id}/{id}` | Download individual candidate Word report |
| GET | `/reports/job-match/{batch_id}` | Download job match ranking Word report |

---

## FRONTEND (React + Vite)

**Framework:** React 19 with Vite build tool
**Styling:** Vanilla CSS with glassmorphic dark theme, animations, and responsive layout

**Three Main Modules (tabs):**

### 1. Dashboard
- Platform overview and welcome screen
- Backend connectivity indicator (polls `/health` every 15 seconds)
- Shows supported roles and platform capabilities

### 2. Bulk Screening (Module A)
- Multi-file drag-and-drop upload area
- Live progress tracking during batch processing
- Results table with columns: Name, File, Predicted Role, Confidence %, Skills count
- Filters: by role, by confidence threshold, by search
- Sort: by confidence, name, role, skill count
- Pagination support
- "Download Word Report" button for the batch

### 3. Job Description Screening (Module B)
- Text area for entering the Job Description
- Input fields for required and preferred skills (comma-separated)
- Multi-file resume upload
- Results ranked table showing match scores, match tiers, matched/missing skills
- Evidence snippets showing where skills were found in each resume
- "Download Word Report" button for the ranked results

---

## WORD REPORT GENERATION (python-docx)

Three types of Word documents are generated:

### 1. Bulk Screening Report
- Executive summary: total uploaded, success count, failed count
- Specialization distribution table (role → count)
- Complete candidate roster table (name, role, confidence, skills)
- Individual candidate dossiers with full skill breakdowns

### 2. Job Description Matching Report
- Job title and requirements section
- Scoring weights table
- Ranked candidate table (name, match score, tier, required coverage %)
- Matched & missing skills per candidate
- Evidence excerpts from resume text

### 3. Individual Candidate Dossier
- Contact information (name, email, phone)
- Predicted role and confidence percentage
- 14-class probability distribution table
- Categorized skills (by category group)
- Resume evidence quotes

**Styling:** Reports use Arial font, slate/indigo color scheme, professional tables with colored headers, and callout boxes for important notices.

---

## KEY NLP/ML CONCEPTS USED (for academic report)

| Concept | Usage in Project |
|---------|-----------------|
| **Tokenization** | Splitting resume text into words for processing |
| **Stopword Removal** | Removing common words (NLTK corpus) |
| **Regular Expressions** | Skill extraction with boundary-aware patterns |
| **TF-IDF** | Main feature extraction method (unigrams + bigrams) |
| **Cosine Similarity** | Measuring text similarity between JD and resume |
| **Logistic Regression** | Multi-class classification model |
| **Softmax** | Converting logits to class probabilities |
| **Temperature Scaling** | Confidence calibration for realistic outputs |
| **Label Encoding** | Converting category names to integer class IDs |
| **Train/Test Split** | Stratified 80/20 split for model evaluation |
| **Synthetic Data Generation** | Template-based augmentation for underrepresented classes |
| **Alias Canonicalization** | Normalizing skill variants to canonical names |
| **Named Entity Recognition (rule-based)** | Extracting name, email, phone from resume text |

---

## EVALUATION METRICS

The model is evaluated using:
- **Accuracy Score** — `sklearn.metrics.accuracy_score`
- **Classification Report** — Precision, Recall, F1-Score per class
- **Stratified evaluation** — Test set preserves class distribution

---

## ETHICAL CONSIDERATIONS

- **Assistive only:** Automated scores are designed to assist, not replace, human recruitment judgment
- **Fairness:** Demographic attributes (names, gender, age, location) are explicitly excluded from all scoring computations
- **Defensive processing:** Only PDF files are accepted. Scanned/image PDFs are flagged as "OCR Required" rather than making ungrounded predictions
- **Batch limits:** 15 MB max per file, 100 files max per batch

---

## PROJECT FILE STRUCTURE

```
nlp final/
├── ML/
│   ├── Resume.csv              ← Training dataset (1,250 resumes, 14 categories)
│   ├── expand_dataset.py       ← Script to generate 288 synthetic resumes
│   ├── train_model.py          ← Full training pipeline (preprocessing → TF-IDF → LogReg → pickle)
│   ├── training.ipynb          ← Jupyter notebook for experimentation
│   ├── model.pkl               ← Serialized trained LogisticRegression model
│   └── tfidf.pkl               ← Serialized TF-IDF vectorizer
│
├── backend/
│   ├── main.py                 ← FastAPI application entry point
│   ├── requirements.txt        ← Python dependencies
│   ├── routes/
│   │   ├── classification.py   ← Single resume prediction endpoint
│   │   ├── bulk_screening.py   ← Batch screening (up to 100 resumes)
│   │   ├── job_matching.py     ← Job description matching endpoint
│   │   └── reports.py          ← Word report download endpoints
│   ├── services/
│   │   ├── pdf_service.py              ← PDF parsing + scanned PDF detection
│   │   ├── candidate_info_service.py   ← Name/email/phone extraction
│   │   ├── skill_extraction_service.py ← Skill taxonomy + regex matching
│   │   ├── classification_service.py   ← ML model inference + calibration
│   │   ├── job_matching_service.py     ← Cosine similarity + composite scoring
│   │   ├── report_service.py           ← python-docx report generation
│   │   └── storage_service.py          ← In-memory session storage
│   └── schemas/
│       └── screening.py        ← Pydantic request/response schemas
│
└── frontend/
    └── src/
        ├── App.jsx             ← Main tabbed app shell
        └── components/
            ├── Navbar.jsx                      ← Navigation + status bar
            ├── BulkScreening.jsx               ← Module A UI
            ├── JobDescriptionScreening.jsx     ← Module B UI
            ├── CandidateDetailModal.jsx        ← Deep candidate view
            └── Dashboard.jsx                   ← Overview dashboard
```

---

## WHAT TO WRITE IN THE WORD DOCUMENT

The Word document should have these sections:

1. **Title Page** — Project title, student name(s), course name, institution, date
2. **Abstract** — 200-word summary of the project
3. **Problem Statement** ← *[Student will provide this separately]*
4. **Introduction** — Background on resume screening challenges, why NLP is needed
5. **Literature Review / Related Work** — Brief mention of TF-IDF, Logistic Regression for text classification
6. **Dataset Description** — Base dataset + synthetic expansion (detailed above)
7. **System Architecture** — Overview of all components (use the architecture diagram)
8. **Methodology**
   - Text Preprocessing Pipeline
   - Feature Extraction (TF-IDF with details)
   - Model Training (Logistic Regression with hyperparameters)
   - Inference Pipeline
   - Confidence Calibration (Temperature Scaling)
9. **Module A: Bulk Resume Screening** — How bulk processing works
10. **Module B: Job Description Matching** — Scoring formula and components
11. **Skill Extraction System** — Taxonomy, regex, aliases, evidence snippets
12. **System Interface** ← *[Student will provide screenshots separately]*
13. **Results and Evaluation** — Model accuracy, classification report discussion
14. **Word Report Generation** — How python-docx outputs are structured
15. **Ethical Considerations**
16. **Conclusion**
17. **References**

---

*End of Technical Brief. The student will add: (1) problem statement text, (2) website screenshots, and (3) their actual model accuracy numbers from the training run.*
