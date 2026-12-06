import re
from typing import List, Dict, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from services.skill_extraction_service import extract_skills_from_text, match_target_skills
from services.classification_service import clean_text

DEFAULT_WEIGHTS = {
    "text_similarity": 0.50,
    "required_skills": 0.40,
    "preferred_skills": 0.10,
}

DEFAULT_THRESHOLDS = {
    "high": 75.0,
    "moderate": 50.0,
}

def compute_text_similarity(doc1: str, doc2: str) -> float:
    """
    Computes TF-IDF Cosine Similarity between two documents.
    Uses dedicated n-gram TF-IDF vectorizer suited for JD & Resume document comparison.
    Returns float in range [0.0, 1.0].
    """
    clean1 = clean_text(doc1)
    clean2 = clean_text(doc2)
    
    if not clean1.strip() or not clean2.strip():
        return 0.0
        
    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=2000,
            token_pattern=r"(?u)\b[a-zA-Z0-9+#.]{2,}\b"
        )
        matrix = vectorizer.fit_transform([clean1, clean2])
        sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        # Bound between 0.0 and 1.0
        return max(0.0, min(1.0, sim))
    except Exception:
        return 0.0

def evaluate_job_match(
    resume_text: str,
    job_description: str,
    required_skills: List[str],
    preferred_skills: List[str],
    weights: Optional[Dict[str, float]] = None,
    thresholds: Optional[Dict[str, float]] = None
) -> Dict:
    """
    Evaluates candidate resume against job description using an explainable,
    configurable scoring model.
    """
    w = dict(DEFAULT_WEIGHTS)
    if weights:
        w.update(weights)
    # Normalize weights if sum != 1.0
    total_w = sum(w.values()) or 1.0
    w_sim = w["text_similarity"] / total_w
    w_req = w["required_skills"] / total_w
    w_pref = w["preferred_skills"] / total_w

    t = dict(DEFAULT_THRESHOLDS)
    if thresholds:
        t.update(thresholds)

    # 1. Text Similarity
    sim_ratio = compute_text_similarity(job_description, resume_text)
    sim_pct = round(sim_ratio * 100, 1)

    # 2. Extract Candidate Skills
    _, candidate_skills, evidence = extract_skills_from_text(resume_text)

    # 3. Extract skills mentioned in Job Description
    _, jd_extracted_skills, _ = extract_skills_from_text(job_description)

    # Parse and clean target skill inputs
    req_list = [s.strip() for s in required_skills if s.strip()]
    pref_list = [s.strip() for s in preferred_skills if s.strip()]

    # 4. Calculate Required Skills Coverage
    if req_list:
        matched_req, missing_req = match_target_skills(candidate_skills, req_list)
        req_cov_ratio = len(matched_req) / len(req_list)
    else:
        matched_req, missing_req = [], []
        req_cov_ratio = 1.0
    req_cov_pct = round(req_cov_ratio * 100, 1)

    # 5. Calculate Preferred Skills Coverage
    if pref_list:
        matched_pref, missing_pref = match_target_skills(candidate_skills, pref_list)
        pref_cov_ratio = len(matched_pref) / len(pref_list)
    else:
        matched_pref, missing_pref = [], []
        pref_cov_ratio = 1.0
    pref_cov_pct = round(pref_cov_ratio * 100, 1)

    # 6. Additional candidate skills (skills candidate has that weren't in required or preferred)
    all_target_lower = {s.lower() for s in (req_list + pref_list)}
    additional_skills = [s for s in candidate_skills if s.lower() not in all_target_lower]

    # 7. Unmatched JD terms (skills mentioned in JD body that candidate does not possess)
    cand_lower = {s.lower() for s in candidate_skills}
    unmatched_jd_terms = [s for s in jd_extracted_skills if s.lower() not in cand_lower and s.lower() not in {m.lower() for m in matched_req + matched_pref}]

    # 8. Composite Match Score
    match_score = round(
        (w_sim * sim_pct) + (w_req * req_cov_pct) + (w_pref * pref_cov_pct),
        1
    )
    # Ensure within bounds [0.0, 100.0]
    match_score = max(0.0, min(100.0, match_score))

    # 9. Match Tier
    if match_score >= t["high"]:
        match_tier = "High"
    elif match_score >= t["moderate"]:
        match_tier = "Moderate"
    else:
        match_tier = "Low"

    return {
        "match_score": match_score,
        "match_tier": match_tier,
        "score_breakdown": {
            "text_similarity_pct": sim_pct,
            "required_skill_coverage_pct": req_cov_pct,
            "preferred_skill_coverage_pct": pref_cov_pct,
            "text_similarity_weight": round(w_sim, 2),
            "required_skills_weight": round(w_req, 2),
            "preferred_skills_weight": round(w_pref, 2),
        },
        "matched_required_skills": matched_req,
        "missing_required_skills": missing_req,
        "matched_preferred_skills": matched_pref,
        "missing_preferred_skills": missing_pref,
        "additional_skills": additional_skills,
        "unmatched_jd_terms": unmatched_jd_terms,
        "evidence_snippets": evidence,
    }
