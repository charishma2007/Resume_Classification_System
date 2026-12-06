import uuid
from fastapi import APIRouter, File, UploadFile, HTTPException, status
from schemas.screening import SinglePredictResponse
from services.pdf_service import extract_pdf_content
from services.candidate_info_service import extract_candidate_info
from services.skill_extraction_service import extract_skills_from_text
from services.classification_service import classify_text, CATEGORY_MAP

router = APIRouter(tags=["Classification"])

@router.get("/categories")
def get_categories():
    return {
        "categories": list(CATEGORY_MAP.values()),
        "count": len(CATEGORY_MAP)
    }

@router.post("/predict", response_model=SinglePredictResponse)
async def predict_single_resume(file: UploadFile = File(...)):
    """
    Classifies an individual resume PDF into one of 8 specialized categories.
    Preserves exact backward compatibility with original endpoint (returns 'role'),
    while augmenting with model confidence, probability distribution, and candidate info.
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file was uploaded."
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file format. Please upload a PDF file (.pdf)."
        )

    try:
        content = await file.read()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to read uploaded file: {str(e)}"
        )

    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded PDF file is empty."
        )

    extraction = extract_pdf_content(content)
    if extraction.error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=extraction.error
        )

    name, email, phone = extract_candidate_info(extraction.text, file.filename)
    _, all_skills, _ = extract_skills_from_text(extraction.text)

    try:
        predicted_role, confidence, probabilities = classify_text(extraction.text, skills=all_skills)
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(ve)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference error: {str(e)}"
        )

    return SinglePredictResponse(
        role=predicted_role,
        confidence=confidence,
        probabilities=probabilities,
        candidate_name=name,
        email=email,
        phone=phone,
        extracted_skills=all_skills[:12]
    )
