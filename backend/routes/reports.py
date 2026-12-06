from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse
from services.storage_service import storage
from services.report_service import (
    create_bulk_screening_report,
    create_job_screening_report,
    create_candidate_report
)

router = APIRouter(prefix="/reports", tags=["Reports Export"])

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

@router.get("/screening/bulk/{batch_id}/word")
def export_bulk_screening_word(batch_id: str):
    """Generates and downloads a Word (.docx) report for a bulk screening batch."""
    batch = storage.get_bulk_batch(batch_id)
    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bulk screening batch '{batch_id}' not found."
        )

    stream = create_bulk_screening_report(batch)
    filename = f"bulk_screening_report_{batch_id[:8]}.docx"

    return StreamingResponse(
        stream,
        media_type=DOCX_MIME,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )

@router.get("/screening/job/{screening_id}/word")
def export_job_screening_word(screening_id: str):
    """Generates and downloads a Word (.docx) report for Job Description screening results."""
    screening = storage.get_job_screening(screening_id)
    if not screening:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job screening '{screening_id}' not found."
        )

    stream = create_job_screening_report(screening)
    job_slug = "".join(c if c.isalnum() else "_" for c in screening.get("job_title", "job")[:20])
    filename = f"job_screening_{job_slug}_{screening_id[:8]}.docx"

    return StreamingResponse(
        stream,
        media_type=DOCX_MIME,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )

@router.get("/candidate/{candidate_id}/word")
def export_candidate_word(candidate_id: str):
    """Generates and downloads a Word (.docx) report for an individual candidate."""
    candidate = storage.get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Candidate with ID '{candidate_id}' not found."
        )

    stream = create_candidate_report(candidate)
    cand_name = candidate.get("name", "candidate")
    name_slug = "".join(c if c.isalnum() else "_" for c in cand_name[:20])
    filename = f"candidate_report_{name_slug}_{candidate_id[:8]}.docx"

    return StreamingResponse(
        stream,
        media_type=DOCX_MIME,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )
