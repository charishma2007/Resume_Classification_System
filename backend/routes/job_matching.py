import asyncio
import uuid
import datetime
from typing import List, Optional
from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Query, status

from schemas.screening import JobScreeningResponse, JobCandidateResult, ScoreBreakdown
from services.pdf_service import extract_pdf_content
from services.candidate_info_service import extract_candidate_info
from services.skill_extraction_service import extract_skills_from_text
from services.classification_service import classify_text
from services.job_matching_service import evaluate_job_match, DEFAULT_WEIGHTS, DEFAULT_THRESHOLDS
from services.storage_service import storage

router = APIRouter(prefix="/screen", tags=["Job Description Screening"])

MAX_BATCH_SIZE = 100
MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024
CONCURRENCY_LIMIT = 5

semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)

def parse_skill_list(raw_input: str) -> List[str]:
    """Parses comma, semicolon, or newline separated skill string."""
    if not raw_input:
        return []
    items = [s.strip() for s in raw_input.replace("\n", ",").replace(";", ",").split(",")]
    return [s for s in items if s]

async def process_job_match_candidate(
    file: UploadFile,
    job_description: str,
    req_skills: List[str],
    pref_skills: List[str],
    weights: dict,
    thresholds: dict
) -> JobCandidateResult:
    cand_id = str(uuid.uuid4())
    filename = file.filename or "unknown.pdf"

    default_breakdown = ScoreBreakdown(
        text_similarity_pct=0.0,
        required_skill_coverage_pct=0.0,
        preferred_skill_coverage_pct=0.0,
        text_similarity_weight=weights.get("text_similarity", 0.5),
        required_skills_weight=weights.get("required_skills", 0.4),
        preferred_skills_weight=weights.get("preferred_skills", 0.1)
    )

    async with semaphore:
        if not filename.lower().endswith(".pdf"):
            return JobCandidateResult(
                candidate_id=cand_id,
                filename=filename,
                status="failed",
                error_message="Invalid file format. Only PDF files are accepted.",
                score_breakdown=default_breakdown
            )

        try:
            content = await file.read()
        except Exception as e:
            return JobCandidateResult(
                candidate_id=cand_id,
                filename=filename,
                status="failed",
                error_message=f"Failed to read file: {str(e)}",
                score_breakdown=default_breakdown
            )

        file_size = len(content)
        if file_size > MAX_FILE_SIZE_BYTES:
            return JobCandidateResult(
                candidate_id=cand_id,
                filename=filename,
                file_size_bytes=file_size,
                status="failed",
                error_message=f"File exceeds 15MB limit.",
                score_breakdown=default_breakdown
            )

        extraction = extract_pdf_content(content)
        if extraction.error:
            is_ocr = extraction.is_scanned_or_empty and "OCR" in extraction.error
            return JobCandidateResult(
                candidate_id=cand_id,
                filename=filename,
                file_size_bytes=file_size,
                status="ocr_required" if is_ocr else "failed",
                error_message=extraction.error,
                score_breakdown=default_breakdown
            )

        name, email, phone = extract_candidate_info(extraction.text, filename)
        _, cand_skills, _ = extract_skills_from_text(extraction.text)

        # Classification (run trained model independently with calibrated confidence)
        pred_role = "Unknown"
        confidence = 0.0
        probabilities = {}
        try:
            pred_role, confidence, probabilities = classify_text(extraction.text, skills=cand_skills)
        except Exception:
            pass

        # Job Description Evaluation
        match_eval = evaluate_job_match(
            resume_text=extraction.text,
            job_description=job_description,
            required_skills=req_skills,
            preferred_skills=pref_skills,
            weights=weights,
            thresholds=thresholds
        )

        breakdown = ScoreBreakdown(**match_eval["score_breakdown"])

        return JobCandidateResult(
            candidate_id=cand_id,
            filename=filename,
            name=name,
            email=email,
            phone=phone,
            predicted_role=pred_role,
            confidence=confidence,
            probabilities=probabilities,
            match_score=match_eval["match_score"],
            match_tier=match_eval["match_tier"],
            score_breakdown=breakdown,
            matched_required_skills=match_eval["matched_required_skills"],
            missing_required_skills=match_eval["missing_required_skills"],
            matched_preferred_skills=match_eval["matched_preferred_skills"],
            missing_preferred_skills=match_eval["missing_preferred_skills"],
            additional_skills=match_eval["additional_skills"],
            unmatched_jd_terms=match_eval["unmatched_jd_terms"],
            evidence_snippets=match_eval["evidence_snippets"],
            status="success",
            file_size_bytes=file_size
        )

@router.post("/job-description", response_model=JobScreeningResponse)
async def screen_job_description(
    job_title: str = Form(...),
    job_description: str = Form(...),
    required_skills: str = Form(""),
    preferred_skills: str = Form(""),
    target_role: Optional[str] = Form(None),
    min_experience: Optional[float] = Form(None),
    text_similarity_weight: float = Form(0.50),
    required_skills_weight: float = Form(0.40),
    preferred_skills_weight: float = Form(0.10),
    high_threshold: float = Form(75.0),
    moderate_threshold: float = Form(50.0),
    files: List[UploadFile] = File(...)
):
    """
    Ranks multiple candidate resumes against a Job Description and required/preferred skills.
    Computes transparent composite match score and ranks candidates from highest to lowest.
    """
    if not job_title.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job title is required."
        )

    if not job_description.strip() or len(job_description.strip()) < 20:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job description must contain at least 20 characters."
        )

    if not files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please upload at least one PDF resume."
        )

    if len(files) > MAX_BATCH_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Maximum {MAX_BATCH_SIZE} resumes allowed per batch."
        )

    req_list = parse_skill_list(required_skills)
    pref_list = parse_skill_list(preferred_skills)

    weights = {
        "text_similarity": text_similarity_weight,
        "required_skills": required_skills_weight,
        "preferred_skills": preferred_skills_weight,
    }

    thresholds = {
        "high": high_threshold,
        "moderate": moderate_threshold,
    }

    tasks = [
        process_job_match_candidate(
            f, job_description, req_list, pref_list, weights, thresholds
        )
        for f in files
    ]
    candidates = await asyncio.gather(*tasks)

    # Sort candidates by match_score descending (successful first, then errors at bottom)
    successful = [c for c in candidates if c.status == "success"]
    failed = [c for c in candidates if c.status != "success"]

    successful.sort(key=lambda x: x.match_score, reverse=True)
    # Assign ranks
    for rank_idx, cand in enumerate(successful, 1):
        cand.rank = rank_idx

    for cand in failed:
        cand.rank = 0

    all_sorted = successful + failed

    screening_id = str(uuid.uuid4())
    resp_data = {
        "screening_id": screening_id,
        "created_at": datetime.datetime.now().isoformat(),
        "job_title": job_title.strip(),
        "job_description": job_description.strip(),
        "required_skills": req_list,
        "preferred_skills": pref_list,
        "target_role": target_role,
        "min_experience_years": min_experience,
        "weights": weights,
        "thresholds": thresholds,
        "total_candidates": len(all_sorted),
        "successful_count": len(successful),
        "failed_count": len(failed),
        "candidates": [c.model_dump() for c in all_sorted]
    }

    storage.save_job_screening(resp_data)

    return JobScreeningResponse(
        screening_id=screening_id,
        created_at=resp_data["created_at"],
        job_title=job_title.strip(),
        job_description=job_description.strip(),
        required_skills=req_list,
        preferred_skills=pref_list,
        target_role=target_role,
        min_experience_years=min_experience,
        weights=weights,
        thresholds=thresholds,
        total_candidates=len(all_sorted),
        successful_count=len(successful),
        failed_count=len(failed),
        candidates=all_sorted
    )

@router.get("/job/{screening_id}")
def get_job_screening(screening_id: str):
    """Retrieve existing job screening result."""
    screening = storage.get_job_screening(screening_id)
    if not screening:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job screening with ID '{screening_id}' was not found."
        )
    return screening
