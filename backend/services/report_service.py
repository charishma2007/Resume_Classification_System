import io
import datetime
from typing import Dict, List, Any, Optional
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

PRIMARY_HEX = "1E293B"    # Slate 800
SECONDARY_HEX = "4F46E5"  # Indigo 600
LIGHT_BG_HEX = "F1F5F9"   # Slate 100
BORDER_HEX = "CBD5E1"     # Slate 300

DEFAULT_WEIGHTS = {
    "text_similarity": 0.50,
    "required_skills": 0.40,
    "preferred_skills": 0.10,
}

def set_cell_background(cell, hex_color: str):
    """Sets background color of a table cell safely without duplicate tags."""
    tcPr = cell._tc.get_or_add_tcPr()
    for child in list(tcPr):
        if child.tag.endswith('shd'):
            tcPr.remove(child)
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shading_elm)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Sets padding for a table cell in twips."""
    tcPr = cell._tc.get_or_add_tcPr()
    for child in list(tcPr):
        if child.tag.endswith('tcMar'):
            tcPr.remove(child)
    tcMar = OxmlElement('w:tcMar')
    for margin_name, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{margin_name}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def style_heading(paragraph, text: str, level: int = 1):
    paragraph.text = text
    paragraph.paragraph_format.space_before = Pt(12)
    paragraph.paragraph_format.space_after = Pt(4)
    run = paragraph.runs[0]
    run.font.name = "Arial"
    run.font.bold = True
    if level == 1:
        run.font.size = Pt(18)
        run.font.color.rgb = RGBColor(30, 41, 59)
    elif level == 2:
        run.font.size = Pt(14)
        run.font.color.rgb = RGBColor(79, 70, 229)
    else:
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(51, 65, 85)

def add_callout_box(doc, text: str, title: str = "Important Note"):
    """Adds a callout box for disclaimers or summary alerts using ASCII-safe text."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, LIGHT_BG_HEX)
    set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r_title = p.add_run(f"[NOTE] {title}: ")
    r_title.bold = True
    r_title.font.name = "Arial"
    r_title.font.size = Pt(10)
    r_title.font.color.rgb = RGBColor(79, 70, 229)
    
    r_text = p.add_run(text)
    r_text.font.name = "Arial"
    r_text.font.size = Pt(9.5)
    r_text.font.color.rgb = RGBColor(71, 85, 105)
    doc.add_paragraph()  # spacer

def create_bulk_screening_report(batch_data: Dict[str, Any]) -> io.BytesIO:
    """
    Generates a complete Word document (.docx) for bulk resume screening batch.
    """
    doc = docx.Document()
    
    # Page setup
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

    # Document Header / Title
    p_title = doc.add_paragraph()
    style_heading(p_title, "Resume Screening Batch Report", level=1)
    
    batch_id_str = str(batch_data.get("batch_id") or "N/A")
    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_after = Pt(14)
    run_meta = p_meta.add_run(
        f"Generated: {datetime.datetime.now().strftime('%B %d, %Y at %I:%M %p')} | "
        f"Batch ID: {batch_id_str}"
    )
    run_meta.font.size = Pt(9.5)
    run_meta.font.color.rgb = RGBColor(100, 116, 139)

    # Disclaimer Callout
    add_callout_box(
        doc,
        "Classification scores indicate the pre-trained NLP model's categorical alignment "
        "based on vocabulary features. Model confidence represents role specialization and does not replace human evaluation of candidate suitability.",
        title="Screening Disclaimer"
    )

    # Section 1: Executive Batch Summary
    p_sec1 = doc.add_paragraph()
    style_heading(p_sec1, "1. Batch Processing Summary", level=2)
    
    summary_tbl = doc.add_table(rows=2, cols=3)
    summary_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["Total Uploaded", "Successfully Processed", "Failed / OCR Required"]
    values = [
        str(batch_data.get("total_uploaded") or 0),
        str(batch_data.get("successful_count") or 0),
        str(batch_data.get("failed_count") or 0),
    ]
    for c_idx, h_text in enumerate(headers):
        cell = summary_tbl.cell(0, c_idx)
        set_cell_background(cell, PRIMARY_HEX)
        set_cell_margins(cell, 80, 80, 120, 120)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)
        
        cell_val = summary_tbl.cell(1, c_idx)
        set_cell_background(cell_val, LIGHT_BG_HEX)
        set_cell_margins(cell_val, 100, 100, 120, 120)
        p_v = cell_val.paragraphs[0]
        p_v.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_v = p_v.add_run(values[c_idx])
        r_v.bold = True
        r_v.font.size = Pt(14)
        r_v.font.color.rgb = RGBColor(30, 41, 59)

    doc.add_paragraph()  # spacer

    # Section 2: Distribution by Predicted Role
    p_sec2 = doc.add_paragraph()
    style_heading(p_sec2, "2. Candidates by Job Specialization", level=2)
    
    role_counts = batch_data.get("role_counts") or {}
    if role_counts:
        role_tbl = doc.add_table(rows=1, cols=2)
        role_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        # Header
        h_cell0, h_cell1 = role_tbl.cell(0, 0), role_tbl.cell(0, 1)
        set_cell_background(h_cell0, PRIMARY_HEX)
        set_cell_background(h_cell1, PRIMARY_HEX)
        set_cell_margins(h_cell0, 70, 70, 100, 100)
        set_cell_margins(h_cell1, 70, 70, 100, 100)
        
        h_cell0.paragraphs[0].add_run("Job Category").font.color.rgb = RGBColor(255, 255, 255)
        h_cell0.paragraphs[0].runs[0].bold = True
        h_cell1.paragraphs[0].add_run("Candidate Count").font.color.rgb = RGBColor(255, 255, 255)
        h_cell1.paragraphs[0].runs[0].bold = True
        h_cell1.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        
        for role, count in sorted(role_counts.items(), key=lambda x: x[1], reverse=True):
            row = role_tbl.add_row()
            c0, c1 = row.cells[0], row.cells[1]
            set_cell_margins(c0, 60, 60, 100, 100)
            set_cell_margins(c1, 60, 60, 100, 100)
            c0.paragraphs[0].add_run(str(role)).font.size = Pt(9.5)
            p_cnt = c1.paragraphs[0]
            p_cnt.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            p_cnt.add_run(str(count)).font.size = Pt(9.5)

    doc.add_paragraph()

    # Section 3: Candidates Summary Table
    p_sec3 = doc.add_paragraph()
    style_heading(p_sec3, "3. Screened Candidates Roster", level=2)
    
    candidates = batch_data.get("candidates") or []
    if candidates:
        cand_tbl = doc.add_table(rows=1, cols=6)
        cand_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        col_names = ["Candidate Name", "Original File", "Predicted Role", "Confidence", "Status", "Top Skills"]
        for idx, col in enumerate(col_names):
            c = cand_tbl.cell(0, idx)
            set_cell_background(c, PRIMARY_HEX)
            set_cell_margins(c, 70, 70, 80, 80)
            p = c.paragraphs[0]
            r = p.add_run(col)
            r.bold = True
            r.font.size = Pt(9)
            r.font.color.rgb = RGBColor(255, 255, 255)
            
        for cand in candidates:
            row = cand_tbl.add_row()
            cells = row.cells
            for c in cells:
                set_cell_margins(c, 60, 60, 80, 80)
            
            cells[0].paragraphs[0].add_run(str(cand.get("name") or "Not found")).font.size = Pt(8.5)
            cells[1].paragraphs[0].add_run(str(cand.get("filename") or "")).font.size = Pt(8.5)
            cells[2].paragraphs[0].add_run(str(cand.get("predicted_role") or "Unknown")).font.size = Pt(8.5)
            
            p_conf = cells[3].paragraphs[0]
            conf_val = float(cand.get("confidence") or 0.0)
            p_conf.add_run(f"{conf_val:.1f}%").font.size = Pt(8.5)
            
            p_stat = cells[4].paragraphs[0]
            status_txt = str(cand.get("status") or "success")
            p_stat.add_run(status_txt.upper()).font.size = Pt(8.5)
            
            skills_list = cand.get("all_skills") or []
            skills_txt = ", ".join(skills_list[:4]) if skills_list else "None extracted"
            cells[5].paragraphs[0].add_run(skills_txt).font.size = Pt(8.5)

    # Section 4: Detailed Individual Candidate Dossiers
    if candidates:
        doc.add_page_break()
        p_sec4 = doc.add_paragraph()
        style_heading(p_sec4, "4. Individual Candidate Details", level=2)
        
        for idx, cand in enumerate(candidates, 1):
            p_cand_title = doc.add_paragraph()
            cand_name = str(cand.get("name") or "Not found")
            cand_fn = str(cand.get("filename") or "")
            style_heading(p_cand_title, f"Candidate {idx}: {cand_name} ({cand_fn})", level=3)
            
            role_name = str(cand.get("predicted_role") or "Unknown")
            conf_num = float(cand.get("confidence") or 0.0)
            status_name = str(cand.get("status") or "success")
            info_lines = [
                f"Email: {cand.get('email') or 'Not found'}",
                f"Phone: {cand.get('phone') or 'Not found'}",
                f"Predicted Job Role: {role_name} (Confidence: {conf_num:.1f}%)",
                f"Processing Status: {status_name}"
            ]
            if cand.get("error_message"):
                info_lines.append(f"Error Details: {cand.get('error_message')}")
                
            for line in info_lines:
                p_line = doc.add_paragraph()
                p_line.paragraph_format.space_after = Pt(2)
                r_bullet = p_line.add_run("- " + line)
                r_bullet.font.size = Pt(9.5)

            # Categorized Skills
            skills_by_cat = cand.get("skills_by_category") or {}
            if skills_by_cat:
                p_cat_h = doc.add_paragraph()
                p_cat_h.paragraph_format.space_before = Pt(4)
                p_cat_h.paragraph_format.space_after = Pt(2)
                r_cat_h = p_cat_h.add_run("Extracted Skills by Category:")
                r_cat_h.bold = True
                r_cat_h.font.size = Pt(9.5)
                
                for cat_name, s_list in skills_by_cat.items():
                    p_c = doc.add_paragraph()
                    p_c.paragraph_format.left_indent = Inches(0.2)
                    p_c.paragraph_format.space_after = Pt(2)
                    r_c = p_c.add_run(f"- {cat_name}: {', '.join(s_list or [])}")
                    r_c.font.size = Pt(9)

            # Probabilities Distribution across classes
            probs = cand.get("probabilities") or {}
            if probs:
                p_prob_h = doc.add_paragraph()
                p_prob_h.paragraph_format.space_before = Pt(4)
                p_prob_h.paragraph_format.space_after = Pt(2)
                r_prob_h = p_prob_h.add_run("Role Probability Breakdown:")
                r_prob_h.bold = True
                r_prob_h.font.size = Pt(9.5)
                
                prob_str = " | ".join(f"{r}: {float(p or 0.0):.1f}%" for r, p in probs.items())
                p_pr = doc.add_paragraph()
                p_pr.paragraph_format.left_indent = Inches(0.2)
                p_pr.paragraph_format.space_after = Pt(8)
                r_pr = p_pr.add_run(prob_str)
                r_pr.font.size = Pt(8.5)
                r_pr.font.color.rgb = RGBColor(100, 116, 139)

            doc.add_paragraph()  # spacer between candidates

    output_stream = io.BytesIO()
    doc.save(output_stream)
    output_stream.seek(0)
    return output_stream


def create_job_screening_report(screening_data: Dict[str, Any]) -> io.BytesIO:
    """
    Generates a Word document (.docx) for Job Description-based screening results.
    """
    doc = docx.Document()
    
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

    # Document Header
    job_title_str = str(screening_data.get("job_title") or "Position")
    screening_id_str = str(screening_data.get("screening_id") or "N/A")
    p_title = doc.add_paragraph()
    style_heading(p_title, f"Job Description Screening Report: {job_title_str}", level=1)
    
    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_after = Pt(12)
    run_meta = p_meta.add_run(
        f"Generated: {datetime.datetime.now().strftime('%B %d, %Y at %I:%M %p')} | "
        f"Screening ID: {screening_id_str}"
    )
    run_meta.font.size = Pt(9.5)
    run_meta.font.color.rgb = RGBColor(100, 116, 139)

    # Disclaimer Callout
    add_callout_box(
        doc,
        "Job Match Scores are calculated using transparent text similarity and skill coverage heuristics. "
        "These metrics are intended to assist recruiter prioritization and must NOT be used as the sole basis for hiring decisions.",
        title="Human Review Policy"
    )

    # Section 1: Job Description & Criteria
    p_sec1 = doc.add_paragraph()
    style_heading(p_sec1, "1. Position Requirements & Matching Criteria", level=2)
    
    p_jd = doc.add_paragraph()
    p_jd.paragraph_format.space_after = Pt(4)
    r_jd_label = p_jd.add_run("Job Description Summary:\n")
    r_jd_label.bold = True
    r_jd_label.font.size = Pt(9.5)
    jd_raw_text = str(screening_data.get("job_description") or "")
    r_jd_txt = p_jd.add_run((jd_raw_text[:600] + "...") if len(jd_raw_text) > 600 else jd_raw_text)
    r_jd_txt.font.size = Pt(9)
    r_jd_txt.font.color.rgb = RGBColor(71, 85, 105)

    req_skills_list = screening_data.get("required_skills") or []
    pref_skills_list = screening_data.get("preferred_skills") or []
    req_skills = ", ".join(req_skills_list) if req_skills_list else "None specified"
    pref_skills = ", ".join(pref_skills_list) if pref_skills_list else "None specified"
    
    p_crit = doc.add_paragraph()
    p_crit.paragraph_format.space_after = Pt(8)
    p_crit.add_run(f"- Required Skills (Mandatory): {req_skills}\n").font.size = Pt(9.5)
    p_crit.add_run(f"- Preferred Skills (Nice to have): {pref_skills}\n").font.size = Pt(9.5)
    
    raw_weights = screening_data.get("weights")
    weights = raw_weights if isinstance(raw_weights, dict) else DEFAULT_WEIGHTS
    w_sim = float(weights.get("text_similarity") if weights.get("text_similarity") is not None else 0.5)
    w_req = float(weights.get("required_skills") if weights.get("required_skills") is not None else 0.4)
    w_pref = float(weights.get("preferred_skills") if weights.get("preferred_skills") is not None else 0.1)

    p_crit.add_run(
        f"- Scoring Formula: {int(w_sim * 100)}% TF-IDF Text Similarity + "
        f"{int(w_req * 100)}% Required Skill Coverage + "
        f"{int(w_pref * 100)}% Preferred Skill Coverage"
    ).font.size = Pt(9)

    doc.add_paragraph()

    # Section 2: Ranked Candidates Summary Table
    p_sec2 = doc.add_paragraph()
    style_heading(p_sec2, "2. Ranked Candidates Summary", level=2)
    
    candidates = screening_data.get("candidates") or []
    if candidates:
        cand_tbl = doc.add_table(rows=1, cols=7)
        cand_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        headers = ["Rank", "Candidate Name", "Match Score", "Tier", "Classifier Role", "Matched Req", "Missing Req"]
        for idx, h in enumerate(headers):
            c = cand_tbl.cell(0, idx)
            set_cell_background(c, SECONDARY_HEX)
            set_cell_margins(c, 70, 70, 70, 70)
            p = c.paragraphs[0]
            r = p.add_run(h)
            r.bold = True
            r.font.size = Pt(8.5)
            r.font.color.rgb = RGBColor(255, 255, 255)
            
        for cand in candidates:
            row = cand_tbl.add_row()
            cells = row.cells
            for c in cells:
                set_cell_margins(c, 60, 60, 70, 70)
                
            rank_val = cand.get("rank") or 0
            cells[0].paragraphs[0].add_run(f"#{rank_val}").font.size = Pt(8.5)
            cells[1].paragraphs[0].add_run(str(cand.get("name") or "Not found")).font.size = Pt(8.5)
            
            p_score = cells[2].paragraphs[0]
            score_val = float(cand.get("match_score") or 0.0)
            p_score.add_run(f"{score_val:.1f}%").bold = True
            p_score.runs[0].font.size = Pt(8.5)
            
            cells[3].paragraphs[0].add_run(str(cand.get("match_tier") or "Moderate")).font.size = Pt(8.5)
            role_cand = str(cand.get("predicted_role") or "Unknown")
            conf_cand = float(cand.get("confidence") or 0.0)
            cells[4].paragraphs[0].add_run(f"{role_cand} ({conf_cand:.0f}%)").font.size = Pt(8.5)
            
            m_req = cand.get("matched_required_skills") or []
            miss_req = cand.get("missing_required_skills") or []
            matched_txt = ", ".join(m_req) if m_req else "None"
            missing_txt = ", ".join(miss_req) if miss_req else "None"
            cells[5].paragraphs[0].add_run(matched_txt).font.size = Pt(8)
            cells[6].paragraphs[0].add_run(missing_txt).font.size = Pt(8)

    # Section 3: Deep Match Breakdown & Evidence
    if candidates:
        doc.add_page_break()
        p_sec3 = doc.add_paragraph()
        style_heading(p_sec3, "3. Candidate Match Analysis & Evidence Excerpts", level=2)
        
        for cand in candidates:
            p_ch = doc.add_paragraph()
            c_rank = cand.get("rank") or 0
            c_name = str(cand.get("name") or "Not found")
            c_score = float(cand.get("match_score") or 0.0)
            c_tier = str(cand.get("match_tier") or "Moderate")
            style_heading(p_ch, f"Rank #{c_rank}: {c_name} - {c_score:.1f}% ({c_tier} Match)", level=3)
            
            bd = cand.get("score_breakdown") or {}
            sim_pct = float(bd.get("text_similarity_pct") or 0.0)
            req_cov = float(bd.get("required_skill_coverage_pct") or 0.0)
            pref_cov = float(bd.get("preferred_skill_coverage_pct") or 0.0)
            
            p_bd = doc.add_paragraph()
            p_bd.paragraph_format.space_after = Pt(4)
            p_bd.add_run(
                f"Score Breakdown: Text Similarity: {sim_pct:.1f}% | "
                f"Required Skills Coverage: {req_cov:.1f}% | "
                f"Preferred Skills Coverage: {pref_cov:.1f}%\n"
                f"Contact: {cand.get('email') or 'Not found'} | Phone: {cand.get('phone') or 'Not found'} | Resume: {cand.get('filename') or 'Unknown'}"
            ).font.size = Pt(9)
            
            # Skill Details
            m_req = cand.get("matched_required_skills") or []
            miss_req = cand.get("missing_required_skills") or []
            m_pref = cand.get("matched_preferred_skills") or []
            add_s = cand.get("additional_skills") or []
            
            p_sd = doc.add_paragraph()
            p_sd.paragraph_format.space_after = Pt(4)
            p_sd.add_run(f"- Matched Required Skills: {', '.join(m_req) if m_req else 'None'}\n").font.size = Pt(9)
            p_sd.add_run(f"- Missing Required Skills: {', '.join(miss_req) if miss_req else 'None'}\n").font.size = Pt(9)
            p_sd.add_run(f"- Matched Preferred Skills: {', '.join(m_pref) if m_pref else 'None'}\n").font.size = Pt(9)
            p_sd.add_run(f"- Additional Candidate Skills: {', '.join(add_s[:8]) if add_s else 'None'}\n").font.size = Pt(9)

            # Evidence Snippets
            evidence = cand.get("evidence_snippets") or {}
            if evidence:
                p_ev_h = doc.add_paragraph()
                p_ev_h.paragraph_format.space_before = Pt(2)
                p_ev_h.paragraph_format.space_after = Pt(2)
                r_ev_h = p_ev_h.add_run("Resume Evidence Excerpts:")
                r_ev_h.bold = True
                r_ev_h.font.size = Pt(9)
                
                # Show up to 4 evidence items
                for skill_name, snippet in list(evidence.items())[:4]:
                    p_snip = doc.add_paragraph()
                    p_snip.paragraph_format.left_indent = Inches(0.2)
                    p_snip.paragraph_format.space_after = Pt(2)
                    r_snip = p_snip.add_run(f'"{skill_name}": "{snippet}"')
                    r_snip.font.size = Pt(8.5)
                    r_snip.font.italic = True
                    r_snip.font.color.rgb = RGBColor(71, 85, 105)

            doc.add_paragraph()  # spacer

    output_stream = io.BytesIO()
    doc.save(output_stream)
    output_stream.seek(0)
    return output_stream


def create_candidate_report(candidate: Dict[str, Any], job_context: Dict[str, Any] = None) -> io.BytesIO:
    """
    Generates a single candidate evaluation report (.docx).
    """
    doc = docx.Document()
    
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

    p_title = doc.add_paragraph()
    cand_name = str(candidate.get("name") or "Candidate")
    style_heading(p_title, f"Candidate Evaluation Dossier: {cand_name}", level=1)
    
    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_after = Pt(12)
    p_meta.add_run(
        f"Generated: {datetime.datetime.now().strftime('%B %d, %Y at %I:%M %p')} | "
        f"Resume File: {candidate.get('filename') or 'Unknown'}"
    ).font.size = Pt(9.5)

    add_callout_box(
        doc,
        "This dossier provides automated parsing, ML role classification, and keyword matching. "
        "It supports human recruiters and does not constitute a final hiring determination.",
        title="Screening Notice"
    )

    # Candidate Profile Overview
    p_sec1 = doc.add_paragraph()
    style_heading(p_sec1, "1. Candidate Profile & Contact Information", level=2)
    
    prof_lines = [
        f"Candidate Name: {cand_name}",
        f"Email Address: {candidate.get('email') or 'Not found'}",
        f"Phone Number: {candidate.get('phone') or 'Not found'}",
        f"Resume Filename: {candidate.get('filename') or 'Unknown'}",
        f"Document Extraction Status: {candidate.get('status') or 'success'}"
    ]
    for line in prof_lines:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        p.add_run("- " + line).font.size = Pt(9.5)

    doc.add_paragraph()

    # ML Classification Overview
    p_sec2 = doc.add_paragraph()
    style_heading(p_sec2, "2. Machine Learning Role Classification", level=2)
    
    role_cand = str(candidate.get("predicted_role") or "Unknown")
    conf_cand = float(candidate.get("confidence") or 0.0)
    p_role = doc.add_paragraph()
    p_role.add_run(f"Predicted Role: {role_cand}\n").bold = True
    p_role.runs[0].font.size = Pt(11)
    p_role.add_run(f"Model Confidence: {conf_cand:.1f}%\n").font.size = Pt(10)
    p_role.add_run(
        "Confidence reflects the Logistic Regression classifier's certainty among the 14 technical specializations."
    ).font.size = Pt(9)
    p_role.runs[2].font.color.rgb = RGBColor(100, 116, 139)

    probs = candidate.get("probabilities") or {}
    if probs:
        p_pr_h = doc.add_paragraph()
        p_pr_h.paragraph_format.space_before = Pt(4)
        p_pr_h.add_run("Class Probability Distribution:").bold = True
        
        pr_tbl = doc.add_table(rows=1, cols=2)
        pr_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        pr_tbl.cell(0, 0).paragraphs[0].add_run("Category").bold = True
        pr_tbl.cell(0, 1).paragraphs[0].add_run("Probability").bold = True
        for role_name, pct in probs.items():
            r = pr_tbl.add_row()
            r.cells[0].paragraphs[0].add_run(str(role_name)).font.size = Pt(9)
            r.cells[1].paragraphs[0].add_run(f"{float(pct or 0.0):.1f}%").font.size = Pt(9)

    doc.add_paragraph()

    # Skills & Evidence
    p_sec3 = doc.add_paragraph()
    style_heading(p_sec3, "3. Extracted Technical Skills & Evidence", level=2)
    
    skills_by_cat = candidate.get("skills_by_category") or {}
    if skills_by_cat:
        for cat, slist in skills_by_cat.items():
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            p.add_run(f"- {cat}: {', '.join(slist or [])}").font.size = Pt(9.5)
    else:
        all_s = candidate.get("all_skills") or []
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        p.add_run(f"- Technical Skills: {', '.join(all_s) if all_s else 'None extracted'}").font.size = Pt(9.5)

    evidence = candidate.get("evidence_snippets") or {}
    if evidence:
        p_ev_h = doc.add_paragraph()
        p_ev_h.paragraph_format.space_before = Pt(6)
        p_ev_h.add_run("Resume Evidence Excerpts:").bold = True
        for skill, snip in evidence.items():
            p_s = doc.add_paragraph()
            p_s.paragraph_format.left_indent = Inches(0.2)
            p_s.paragraph_format.space_after = Pt(2)
            p_s.add_run(f"- {skill}: \"{snip}\"").font.size = Pt(8.5)

    # Job Match (if present)
    if candidate.get("match_score") is not None:
        doc.add_paragraph()
        p_sec4 = doc.add_paragraph()
        style_heading(p_sec4, "4. Job Description Match Breakdown", level=2)
        p_m = doc.add_paragraph()
        m_score = float(candidate.get("match_score") or 0.0)
        m_tier = str(candidate.get("match_tier") or "Moderate")
        p_m.add_run(f"Job Match Score: {m_score:.1f}% ({m_tier} Match)\n").bold = True
        
        m_req = candidate.get("matched_required_skills") or []
        miss_req = candidate.get("missing_required_skills") or []
        m_pref = candidate.get("matched_preferred_skills") or []
        p_m.add_run(f"- Matched Required Skills: {', '.join(m_req) if m_req else 'None'}\n").font.size = Pt(9)
        p_m.add_run(f"- Missing Required Skills: {', '.join(miss_req) if miss_req else 'None'}\n").font.size = Pt(9)
        p_m.add_run(f"- Matched Preferred Skills: {', '.join(m_pref) if m_pref else 'None'}\n").font.size = Pt(9)

    output_stream = io.BytesIO()
    doc.save(output_stream)
    output_stream.seek(0)
    return output_stream

if __name__ == "__main__":
    print("Testing report_service...")
    test_batch = {
        "batch_id": "test-batch",
        "total_uploaded": 1,
        "successful_count": 1,
        "failed_count": 0,
        "role_counts": {"Frontend Developer": 1},
        "candidates": [
            {
                "name": "Alex Morgan",
                "filename": "fe.pdf",
                "predicted_role": "Frontend Developer",
                "confidence": 63.6,
                "status": "success",
                "all_skills": ["React", "TypeScript"],
                "skills_by_category": {"Frameworks & Libraries": ["React"]},
                "probabilities": {"Frontend Developer": 63.6}
            }
        ]
    }
    stream = create_bulk_screening_report(test_batch)
    assert len(stream.getvalue()) > 500
    print("[PASS] report_service self-test passed successfully!")
