from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

class CandidateResult(BaseModel):
    candidate_id: str
    filename: str
    name: str = "Not found"
    email: str = "Not found"
    phone: str = "Not found"
    predicted_role: str = "Unknown"
    confidence: float = 0.0  # Percentage 0-100
    probabilities: Dict[str, float] = Field(default_factory=dict)
    status: str = "success"  # "success", "failed", "ocr_required"
    error_message: Optional[str] = None
    skills_by_category: Dict[str, List[str]] = Field(default_factory=dict)
    all_skills: List[str] = Field(default_factory=list)
    evidence_snippets: Dict[str, str] = Field(default_factory=dict)
    text_length: int = 0
    file_size_bytes: int = 0

class BulkScreeningResponse(BaseModel):
    batch_id: str
    created_at: str
    total_uploaded: int
    successful_count: int
    failed_count: int
    role_counts: Dict[str, int] = Field(default_factory=dict)
    candidates: List[CandidateResult] = Field(default_factory=list)

class ScoreBreakdown(BaseModel):
    text_similarity_pct: float
    required_skill_coverage_pct: float
    preferred_skill_coverage_pct: float
    text_similarity_weight: float
    required_skills_weight: float
    preferred_skills_weight: float

class JobCandidateResult(BaseModel):
    candidate_id: str
    rank: int = 0
    filename: str
    name: str = "Not found"
    email: str = "Not found"
    phone: str = "Not found"
    predicted_role: str = "Unknown"
    confidence: float = 0.0
    probabilities: Dict[str, float] = Field(default_factory=dict)
    match_score: float = 0.0  # Composite score 0-100
    match_tier: str = "Moderate"  # "High", "Moderate", "Low"
    score_breakdown: ScoreBreakdown
    matched_required_skills: List[str] = Field(default_factory=list)
    missing_required_skills: List[str] = Field(default_factory=list)
    matched_preferred_skills: List[str] = Field(default_factory=list)
    missing_preferred_skills: List[str] = Field(default_factory=list)
    additional_skills: List[str] = Field(default_factory=list)
    unmatched_jd_terms: List[str] = Field(default_factory=list)
    evidence_snippets: Dict[str, str] = Field(default_factory=dict)
    status: str = "success"
    error_message: Optional[str] = None
    file_size_bytes: int = 0

class JobScreeningResponse(BaseModel):
    screening_id: str
    created_at: str
    job_title: str
    job_description: str
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    target_role: Optional[str] = None
    min_experience_years: Optional[float] = None
    weights: Dict[str, float] = Field(default_factory=dict)
    thresholds: Dict[str, float] = Field(default_factory=dict)
    total_candidates: int = 0
    successful_count: int = 0
    failed_count: int = 0
    candidates: List[JobCandidateResult] = Field(default_factory=list)

class SinglePredictResponse(BaseModel):
    role: str
    confidence: Optional[float] = None
    probabilities: Optional[Dict[str, float]] = None
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    extracted_skills: Optional[List[str]] = None
