import io
import sys
from pathlib import Path

# Safe stdout encoding configuration
try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Robust path resolution for backend modules
BASE_DIR = Path(__file__).resolve().parent
backend_dir = BASE_DIR / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from fastapi.testclient import TestClient
from main import app, CATEGORY_MAP

client = TestClient(app)

def find_sample_file(filename: str) -> Path:
    candidates = [
        BASE_DIR / "sample_resumes" / filename,
        BASE_DIR.parent / "sample_resumes" / filename,
        Path("sample_resumes") / filename,
    ]
    for c in candidates:
        if c.is_file():
            return c
    raise FileNotFoundError(f"Could not find sample resume '{filename}' in {candidates}")

def run_e2e_tests():
    print("=" * 70)
    print("RUNNING END-TO-END VERIFICATION OF RESUME SCREENING PLATFORM")
    print("=" * 70)

    # 1. Health Check
    health_resp = client.get("/health")
    assert health_resp.status_code == 200, f"Health check failed: {health_resp.text}"
    health_data = health_resp.json()
    print(f"[PASS] Health Check: status={health_data['status']}, classes_count={health_data['classes_count']}")

    # Load real sample resumes
    ds_path = find_sample_file("data_scientist_sample.pdf")
    fe_path = find_sample_file("frontend_developer_sample.pdf")
    devops_path = find_sample_file("devops_engineer_sample.pdf")
    ds_pdf = ds_path.read_bytes()
    fe_pdf = fe_path.read_bytes()
    devops_pdf = devops_path.read_bytes()
    assert len(ds_pdf) > 0 and len(fe_pdf) > 0 and len(devops_pdf) > 0

    # 2. Test Backward-Compatible Single Prediction Endpoint (/predict)
    print("\n--- Testing Scenario 1: Single Prediction Backward Compatibility ---")
    pred_resp = client.post("/predict", files={"file": ("frontend_dev.pdf", fe_pdf, "application/pdf")})
    assert pred_resp.status_code == 200, f"Single predict failed: {pred_resp.text}"
    pred_data = pred_resp.json()
    assert "role" in pred_data, "Response missing 'role' field"
    print(f"[PASS] Predicted Role: {pred_data['role']}")
    print(f"[PASS] Confidence: {pred_data.get('confidence')}%")
    print(f"[PASS] Candidate Name: {pred_data.get('candidate_name')}")
    extracted = pred_data.get('extracted_skills') or []
    print(f"[PASS] Extracted Skills ({len(extracted)}): {extracted[:5]}")

    # Also verify prediction on newly added role (DevOps Engineer)
    devops_resp = client.post("/predict", files={"file": ("devops_engineer_sample.pdf", devops_pdf, "application/pdf")})
    assert devops_resp.status_code == 200
    assert devops_resp.json()["role"] == "DevOps Engineer"
    print(f"[PASS] Predicted New Role: {devops_resp.json()['role']} ({devops_resp.json()['confidence']}%)")

    # 3. Test Bulk Screening Endpoint (/screen/bulk)
    print("\n--- Testing Scenario 2: Module A Bulk Resume Screening ---")
    bulk_files = [
        ("files", ("data_scientist_sample.pdf", ds_pdf, "application/pdf")),
        ("files", ("frontend_developer_sample.pdf", fe_pdf, "application/pdf")),
        ("files", ("devops_engineer_sample.pdf", devops_pdf, "application/pdf")),
    ]
    bulk_resp = client.post("/screen/bulk", files=bulk_files)
    assert bulk_resp.status_code == 200, f"Bulk screening failed: {bulk_resp.text}"
    bulk_data = bulk_resp.json()
    batch_id = bulk_data["batch_id"]
    print(f"[PASS] Bulk batch processed successfully. Batch ID: {batch_id}")
    print(f"[PASS] Total Uploaded: {bulk_data['total_uploaded']}, Success: {bulk_data['successful_count']}, Failed: {bulk_data['failed_count']}")
    print(f"[PASS] Role Distribution: {bulk_data['role_counts']}")

    # 4. Test Filtering & Pagination on Bulk Batch
    print("\n--- Testing Scenario 3: Bulk Candidates Filtering & Search ---")
    filter_resp = client.get(f"/screen/bulk/{batch_id}/candidates?role=Frontend Developer")
    assert filter_resp.status_code == 200
    filter_data = filter_resp.json()
    assert filter_data["total"] == 1
    fe_cand = filter_data["candidates"][0]
    print(f"[PASS] Filtered by 'Frontend Developer': found {fe_cand['name']} ({fe_cand['confidence']}% conf)")

    # 5. Test Word Export for Bulk Screening Batch
    print("\n--- Testing Scenario 4: Export Bulk Screening Report to Word (.docx) ---")
    word_bulk_resp = client.get(f"/reports/screening/bulk/{batch_id}/word")
    assert word_bulk_resp.status_code == 200
    assert len(word_bulk_resp.content) > 1000
    print(f"[PASS] Word Bulk Report generated successfully: {len(word_bulk_resp.content)} bytes")

    # 6. Test Job Description Screening (/screen/job-description)
    print("\n--- Testing Scenario 5: Module B Job Description-Based Screening ---")
    jd_form = {
        "job_title": "Senior Frontend Developer (React / TS)",
        "job_description": (
            "We are searching for a high-performing Senior Frontend Developer to lead UI engineering. "
            "Must have exceptional expertise in React, TypeScript, HTML5, and CSS3. Experience with "
            "GraphQL, Tailwind CSS, Redux, and modern web performance optimization."
        ),
        "required_skills": "React, TypeScript, CSS3, JavaScript",
        "preferred_skills": "GraphQL, Tailwind CSS",
        "text_similarity_weight": 0.50,
        "required_skills_weight": 0.40,
        "preferred_skills_weight": 0.10,
    }
    jd_resp = client.post("/screen/job-description", data=jd_form, files=bulk_files)
    assert jd_resp.status_code == 200, f"Job screening failed: {jd_resp.text}"
    jd_data = jd_resp.json()
    screening_id = jd_data["screening_id"]
    print(f"[PASS] Job Screening completed. Screening ID: {screening_id}")
    print(f"[PASS] Total Ranked Candidates: {len(jd_data['candidates'])}")
    for cand in jd_data["candidates"]:
        print(f"   Rank #{cand['rank']}: {cand['name']} | Score: {cand['match_score']}% ({cand['match_tier']} Match)")
        print(f"      Matched Req: {cand['matched_required_skills']}")
        print(f"      Missing Req: {cand['missing_required_skills']}")
        print(f"      Score Breakdown: {cand['score_breakdown']}")

    # Verify rank 1 is Alex Morgan with higher score than Samantha Reed
    assert jd_data["candidates"][0]["name"] == "Alex Morgan"
    assert jd_data["candidates"][0]["match_score"] > jd_data["candidates"][1]["match_score"]

    # 7. Test Word Export for Job Screening
    print("\n--- Testing Scenario 6: Export Job Screening Report to Word (.docx) ---")
    word_jd_resp = client.get(f"/reports/screening/job/{screening_id}/word")
    assert word_jd_resp.status_code == 200
    assert len(word_jd_resp.content) > 1000
    print(f"[PASS] Word Job Screening Report generated successfully: {len(word_jd_resp.content)} bytes")

    # 8. Test Individual Candidate Word Export
    print("\n--- Testing Scenario 7: Export Individual Candidate Dossier (.docx) ---")
    top_cand_id = jd_data["candidates"][0]["candidate_id"]
    cand_doc_resp = client.get(f"/reports/candidate/{top_cand_id}/word")
    assert cand_doc_resp.status_code == 200
    assert len(cand_doc_resp.content) > 1000
    print(f"[PASS] Candidate Word Dossier generated: {len(cand_doc_resp.content)} bytes")

    # 9. Test Scanned / Corrupt / Invalid Files Handling
    print("\n--- Testing Scenario 8: Defensive Error Handling (Scanned / Corrupt PDFs) ---")
    corrupt_files = [
        ("files", ("empty.pdf", b"", "application/pdf")),
        ("files", ("corrupt.pdf", b"NOT_A_PDF", "application/pdf")),
    ]
    resil_resp = client.post("/screen/bulk", files=corrupt_files)
    assert resil_resp.status_code == 200
    resil_data = resil_resp.json()
    assert resil_data["failed_count"] == 2
    for c in resil_data["candidates"]:
        print(f"[PASS] Gracefully caught partial failure: '{c['filename']}' -> {c['status']}: {c['error_message']}")

    print("\n" + "=" * 70)
    print("ALL END-TO-END SCENARIOS VALIDATED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    run_e2e_tests()
