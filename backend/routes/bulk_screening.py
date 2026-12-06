import asyncio
import uuid
import datetime
from typing import List, Optional
from fastapi import APIRouter, File, UploadFile, HTTPException, Query, status

from schemas.screening import BulkScreeningResponse, CandidateResult
from services.pdf_service import extract_pdf_content
from services.candidate_info_service import extract_candidate_info
from services.skill_extraction_service import extract_skills_from_text
from services.classification_service import classify_text
from services.storage_service import storage

router = APIRouter(prefix="/screen", tags=["Bulk Screening"])

MAX_BATCH_SIZE = 100
MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB
CONCURRENCY_LIMIT = 5

semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)

async def process_single_resume(file: UploadFile) -> CandidateResult:
    """Safely process an individual uploaded resume within a concurrency semaphore."""
    cand_id = str(uuid.uuid4())
    filename = file.filename or "unknown.pdf"

    async with semaphore:
        # Check file extension
        if not filename.lower().endswith(".pdf"):
            return CandidateResult(
                candidate_id=cand_id,
                filename=filename,
                status="failed",
                error_message="Invalid file format. Only PDF files are accepted."
            )

        try:
            content = await file.read()
        except Exception as e:
            return CandidateResult(
                candidate_id=cand_id,
                filename=filename,
                status="failed",
                error_message=f"Failed to read file: {str(e)}"
            )

        file_size = len(content)
        if file_size > MAX_FILE_SIZE_BYTES:
            return CandidateResult(
                candidate_id=cand_id,
                filename=filename,
                file_size_bytes=file_size,
                status="failed",
                error_message=f"File exceeds maximum allowed size of {MAX_FILE_SIZE_BYTES // (1024*1024)}MB."
            )

        # Defensively extract text
        extraction = extract_pdf_content(content)
        if extraction.error:
            is_ocr = extraction.is_scanned_or_empty and "OCR" in extraction.error
            return CandidateResult(
                candidate_id=cand_id,
                filename=filename,
                file_size_bytes=file_size,
                status="ocr_required" if is_ocr else "failed",
                error_message=extraction.error
            )

        # Candidate info extraction
        name, email, phone = extract_candidate_info(extraction.text, filename)
        skills_by_cat, all_skills, evidence = extract_skills_from_text(extraction.text)

        # Classification
        try:
            pred_role, confidence, probabilities = classify_text(extraction.text, skills=all_skills)
            return CandidateResult(
                candidate_id=cand_id,
                filename=filename,
                name=name,
                email=email,
                phone=phone,
                predicted_role=pred_role,
                confidence=confidence,
                probabilities=probabilities,
                status="success",
                skills_by_category=skills_by_cat,
                all_skills=all_skills,
                evidence_snippets=evidence,
                text_length=len(extraction.text),
                file_size_bytes=file_size,
            )
        except Exception as e:
            return CandidateResult(
                candidate_id=cand_id,
                filename=filename,
                name=name,
                email=email,
                phone=phone,
                file_size_bytes=file_size,
                status="failed",
                error_message=f"Inference error: {str(e)}"
            )

@router.post("/bulk", response_model=BulkScreeningResponse)
async def screen_bulk_resumes(files: List[UploadFile] = File(...)):
    """
    Asynchronously processes a batch of up to 100 PDF resumes.
    Provides concurrency protection, partial-failure resilience,
    and returns categorized candidate profiles and metrics.
    """
    if not files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No files uploaded. Please upload at least one PDF resume."
        )

    if len(files) > MAX_BATCH_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Batch size limit exceeded. Maximum {MAX_BATCH_SIZE} resumes allowed per batch."
        )

    # Process files concurrently
    tasks = [process_single_resume(f) for f in files]
    candidates = await asyncio.gather(*tasks)

    batch_id = str(uuid.uuid4())
    total_uploaded = len(candidates)
    successful_count = sum(1 for c in candidates if c.status == "success")
    failed_count = total_uploaded - successful_count

    # Role counts
    role_counts = {}
    for c in candidates:
        if c.status == "success":
            role_counts[c.predicted_role] = role_counts.get(c.predicted_role, 0) + 1

    batch_data = {
        "batch_id": batch_id,
        "created_at": datetime.datetime.now().isoformat(),
        "total_uploaded": total_uploaded,
        "successful_count": successful_count,
        "failed_count": failed_count,
        "role_counts": role_counts,
        "candidates": [c.model_dump() for c in candidates]
    }

    storage.save_bulk_batch(batch_data)

    return BulkScreeningResponse(
        batch_id=batch_id,
        created_at=batch_data["created_at"],
        total_uploaded=total_uploaded,
        successful_count=successful_count,
        failed_count=failed_count,
        role_counts=role_counts,
        candidates=candidates
    )

@router.get("/bulk/{batch_id}")
def get_bulk_batch(batch_id: str):
    """Retrieve existing bulk screening batch details."""
    batch = storage.get_bulk_batch(batch_id)
    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Screening batch with ID '{batch_id}' was not found."
        )
    return batch

@router.get("/bulk/{batch_id}/candidates")
def get_batch_candidates(
    batch_id: str,
    role: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    min_confidence: Optional[float] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: Optional[str] = Query("confidence"),
    sort_order: Optional[str] = Query("desc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100)
):
    """Filter, sort, search, and paginate candidates within a batch."""
    batch = storage.get_bulk_batch(batch_id)
    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Screening batch with ID '{batch_id}' was not found."
        )

    candidates = list(batch.get("candidates", []))

    # Filtering
    if role:
        candidates = [c for c in candidates if c.get("predicted_role") == role]
    if status_filter:
        candidates = [c for c in candidates if c.get("status") == status_filter]
    if min_confidence is not None:
        candidates = [c for c in candidates if c.get("confidence", 0) >= min_confidence]
    if search:
        s_lower = search.lower()
        candidates = [
            c for c in candidates
            if s_lower in c.get("name", "").lower()
            or s_lower in c.get("filename", "").lower()
            or s_lower in c.get("email", "").lower()
            or any(s_lower in skill.lower() for skill in c.get("all_skills", []))
        ]

    # Sorting
    reverse = sort_order == "desc"
    if sort_by == "confidence":
        candidates.sort(key=lambda x: x.get("confidence", 0), reverse=reverse)
    elif sort_by == "name":
        candidates.sort(key=lambda x: x.get("name", "").lower(), reverse=reverse)
    elif sort_by == "role":
        candidates.sort(key=lambda x: x.get("predicted_role", "").lower(), reverse=reverse)
    elif sort_by == "skills_count":
        candidates.sort(key=lambda x: len(x.get("all_skills", [])), reverse=reverse)

    # Pagination
    total = len(candidates)
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    paginated = candidates[start_idx:end_idx]

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size if total > 0 else 1,
        "candidates": paginated
    }
