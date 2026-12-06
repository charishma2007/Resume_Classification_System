import io
import unittest
from pathlib import Path
import pypdf
from fastapi.testclient import TestClient

from main import app
from services.pdf_service import extract_pdf_content
from services.candidate_info_service import extract_candidate_info, extract_name, extract_email, extract_phone
from services.skill_extraction_service import extract_skills_from_text, match_target_skills
from services.classification_service import clean_text, classify_text, CATEGORY_MAP
from services.job_matching_service import evaluate_job_match, compute_text_similarity
from services.report_service import (
    create_bulk_screening_report,
    create_job_screening_report,
    create_candidate_report
)

def create_mock_pdf_bytes(text: str) -> bytes:
    """Helper to generate in-memory PDF with pypdf Writer."""
    writer = pypdf.PdfWriter()
    # Add blank page
    page = writer.add_blank_page(width=612, height=792)
    stream = io.BytesIO()
    writer.write(stream)
    return stream.getvalue()

class TestScreeningPlatform(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        base_dir = Path(__file__).resolve().parent.parent.parent
        ds_path = base_dir / "sample_resumes" / "data_scientist_sample.pdf"
        fe_path = base_dir / "sample_resumes" / "frontend_developer_sample.pdf"
        with open(ds_path, "rb") as f:
            self.ds_pdf_bytes = f.read()
        with open(fe_path, "rb") as f:
            self.fe_pdf_bytes = f.read()

    def test_pdf_extraction_real_resumes(self):
        ds_res = extract_pdf_content(self.ds_pdf_bytes)
        self.assertIsNone(ds_res.error)
        self.assertGreater(len(ds_res.text), 100)
        self.assertIn("Samantha Reed", ds_res.text)

        fe_res = extract_pdf_content(self.fe_pdf_bytes)
        self.assertIsNone(fe_res.error)
        self.assertIn("Alex Morgan", fe_res.text)

    def test_pdf_extraction_corrupted_and_empty(self):
        empty_res = extract_pdf_content(b"")
        self.assertTrue(empty_res.is_scanned_or_empty)
        self.assertIsNotNone(empty_res.error)

        corrupt_res = extract_pdf_content(b"NOT_A_REAL_PDF_DATA")
        self.assertTrue(corrupt_res.is_scanned_or_empty)
        self.assertIn("Invalid PDF header", corrupt_res.error)

    def test_pdf_scanned_detection(self):
        # A PDF with no selectable text
        blank_pdf = create_mock_pdf_bytes("")
        res = extract_pdf_content(blank_pdf)
        self.assertTrue(res.is_scanned_or_empty)
        self.assertIn("OCR Required", res.error)

    def test_candidate_info_extraction(self):
        ds_res = extract_pdf_content(self.ds_pdf_bytes)
        name, email, phone = extract_candidate_info(ds_res.text)
        self.assertEqual(name, "Dr. Samantha Reed")
        self.assertEqual(email, "samantha.reed@example.com")
        self.assertEqual(phone, "Not found")

        fe_res = extract_pdf_content(self.fe_pdf_bytes)
        fe_name, fe_email, fe_phone = extract_candidate_info(fe_res.text)
        self.assertEqual(fe_name, "Alex Morgan")
        self.assertEqual(fe_email, "alex.morgan@example.com")

        # Synthetic text with phone number
        synth_text = "Jane Doe\nEmail: jane@example.com | Phone: +1 415-555-2671\nSoftware Engineer"
        s_name, s_email, s_phone = extract_candidate_info(synth_text)
        self.assertEqual(s_name, "Jane Doe")
        self.assertEqual(s_email, "jane@example.com")
        self.assertIn("415-555-2671", s_phone)

    def test_skill_extraction_and_alias_mapping(self):
        text = "Experienced in ReactJS, TypeScript, NodeJS, sklearn, and PostgreSQL. Familiar with Java and C++."
        by_cat, all_skills, evidence = extract_skills_from_text(text)
        
        # Check canonical mappings
        self.assertIn("React", all_skills)
        self.assertIn("TypeScript", all_skills)
        self.assertIn("Node.js", all_skills)
        self.assertIn("scikit-learn", all_skills)
        self.assertIn("PostgreSQL", all_skills)
        self.assertIn("Java", all_skills)
        self.assertIn("C++", all_skills)

        # Ensure Java did not match JavaScript
        self.assertNotIn("JavaScript", all_skills)

        # Check evidence snippets
        self.assertIn("React", evidence)
        self.assertIn("ReactJS", evidence["React"])

    def test_classification_service(self):
        ds_res = extract_pdf_content(self.ds_pdf_bytes)
        role, conf, probs = classify_text(ds_res.text)
        self.assertEqual(role, "Data Scientist")
        self.assertGreater(conf, 50.0)
        self.assertEqual(len(probs), 14)
        self.assertIn("Data Scientist", probs)

        fe_res = extract_pdf_content(self.fe_pdf_bytes)
        fe_role, fe_conf, fe_probs = classify_text(fe_res.text)
        self.assertEqual(fe_role, "Frontend Developer")
        self.assertGreater(fe_conf, 50.0)

    def test_job_matching_logic(self):
        fe_res = extract_pdf_content(self.fe_pdf_bytes)
        jd = "Looking for Senior Frontend Developer skilled in React, TypeScript, and CSS3. Preferred: GraphQL."
        eval_res = evaluate_job_match(
            resume_text=fe_res.text,
            job_description=jd,
            required_skills=["React", "TypeScript", "CSS3"],
            preferred_skills=["GraphQL", "Docker"]
        )
        self.assertGreater(eval_res["match_score"], 40.0)
        self.assertEqual(eval_res["match_tier"], "Moderate")
        self.assertEqual(len(eval_res["matched_required_skills"]), 3)
        self.assertEqual(len(eval_res["missing_required_skills"]), 0)
        self.assertIn("GraphQL", eval_res["matched_preferred_skills"])
        self.assertIn("Docker", eval_res["missing_preferred_skills"])

    def test_report_docx_generation(self):
        mock_batch = {
            "batch_id": "test-batch-123",
            "total_uploaded": 2,
            "successful_count": 2,
            "failed_count": 0,
            "role_counts": {"Data Scientist": 1, "Frontend Developer": 1},
            "candidates": [
                {
                    "name": "Dr. Samantha Reed",
                    "filename": "ds.pdf",
                    "predicted_role": "Data Scientist",
                    "confidence": 66.7,
                    "status": "success",
                    "all_skills": ["Python", "Pandas"],
                    "skills_by_category": {"Machine Learning & NLP": ["Python", "Pandas"]},
                    "probabilities": {"Data Scientist": 66.7, "Python Developer": 20.0}
                }
            ]
        }
        bulk_doc = create_bulk_screening_report(mock_batch)
        self.assertGreater(len(bulk_doc.getvalue()), 1000)

        mock_jd = {
            "screening_id": "test-job-456",
            "job_title": "Frontend Engineer",
            "job_description": "We need a frontend engineer with React experience.",
            "required_skills": ["React"],
            "preferred_skills": ["TypeScript"],
            "candidates": [
                {
                    "rank": 1,
                    "name": "Alex Morgan",
                    "filename": "fe.pdf",
                    "predicted_role": "Frontend Developer",
                    "confidence": 63.6,
                    "match_score": 78.5,
                    "match_tier": "High",
                    "score_breakdown": {
                        "text_similarity_pct": 65.0,
                        "required_skill_coverage_pct": 100.0,
                        "preferred_skill_coverage_pct": 100.0
                    },
                    "matched_required_skills": ["React"],
                    "missing_required_skills": [],
                    "matched_preferred_skills": ["TypeScript"],
                    "evidence_snippets": {"React": "Specialized in React, JavaScript"}
                }
            ]
        }
        jd_doc = create_job_screening_report(mock_jd)
        self.assertGreater(len(jd_doc.getvalue()), 1000)

        cand_doc = create_candidate_report(mock_batch["candidates"][0])
        self.assertGreater(len(cand_doc.getvalue()), 1000)

    def test_api_health_endpoint(self):
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["model_loaded"])
        self.assertTrue(data["tfidf_loaded"])
        self.assertEqual(data["classes_count"], 14)

    def test_api_predict_backward_compatibility(self):
        files = {"file": ("frontend_sample.pdf", self.fe_pdf_bytes, "application/pdf")}
        resp = self.client.post("/predict", files=files)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("role", data)
        self.assertEqual(data["role"], "Frontend Developer")
        self.assertIn("confidence", data)
        self.assertIn("probabilities", data)

    def test_api_bulk_screening_flow(self):
        files = [
            ("files", ("ds_sample.pdf", self.ds_pdf_bytes, "application/pdf")),
            ("files", ("fe_sample.pdf", self.fe_pdf_bytes, "application/pdf")),
        ]
        resp = self.client.post("/screen/bulk", files=files)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        batch_id = data["batch_id"]
        self.assertEqual(data["total_uploaded"], 2)
        self.assertEqual(data["successful_count"], 2)
        self.assertIn("Data Scientist", data["role_counts"])
        self.assertIn("Frontend Developer", data["role_counts"])

        # Test pagination and filtering endpoint
        filter_resp = self.client.get(f"/screen/bulk/{batch_id}/candidates?role=Data Scientist")
        self.assertEqual(filter_resp.status_code, 200)
        fdata = filter_resp.json()
        self.assertEqual(fdata["total"], 1)
        self.assertEqual(fdata["candidates"][0]["predicted_role"], "Data Scientist")

        # Test Word export for bulk screening
        word_resp = self.client.get(f"/reports/screening/bulk/{batch_id}/word")
        self.assertEqual(word_resp.status_code, 200)
        self.assertIn("application/vnd.openxmlformats-officedocument", word_resp.headers["content-type"])
        self.assertGreater(len(word_resp.content), 1000)

    def test_api_job_screening_flow(self):
        files = [
            ("files", ("ds_sample.pdf", self.ds_pdf_bytes, "application/pdf")),
            ("files", ("fe_sample.pdf", self.fe_pdf_bytes, "application/pdf")),
        ]
        form_data = {
            "job_title": "React Frontend Specialist",
            "job_description": "We need an expert React and TypeScript engineer with CSS3 styling skills.",
            "required_skills": "React, TypeScript, CSS3",
            "preferred_skills": "GraphQL",
            "text_similarity_weight": 0.5,
            "required_skills_weight": 0.4,
            "preferred_skills_weight": 0.1
        }
        resp = self.client.post("/screen/job-description", data=form_data, files=files)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        screening_id = data["screening_id"]
        self.assertEqual(data["total_candidates"], 2)
        
        # Alex Morgan should be ranked #1
        candidates = data["candidates"]
        self.assertEqual(candidates[0]["rank"], 1)
        self.assertEqual(candidates[0]["name"], "Alex Morgan")
        self.assertGreater(candidates[0]["match_score"], candidates[1]["match_score"])

        # Word export for job screening
        word_resp = self.client.get(f"/reports/screening/job/{screening_id}/word")
        self.assertEqual(word_resp.status_code, 200)
        self.assertGreater(len(word_resp.content), 1000)

        # Candidate word export
        cand_id = candidates[0]["candidate_id"]
        cand_word_resp = self.client.get(f"/reports/candidate/{cand_id}/word")
        self.assertEqual(cand_word_resp.status_code, 200)
        self.assertGreater(len(cand_word_resp.content), 1000)

if __name__ == "__main__":
    unittest.main()
