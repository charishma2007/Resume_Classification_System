import re
from typing import Tuple

EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

# Phone pattern supporting international, US/Canada, and Indian numbers
PHONE_PATTERN = re.compile(
    r"(?:(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{3,4})"
)

# Non-name indicator words
STOP_HEADER_WORDS = {
    "resume", "curriculum", "vitae", "summary", "profile", "contact",
    "experience", "education", "skills", "projects", "phone", "email",
    "github", "linkedin", "portfolio", "address", "page", "developer",
    "engineer", "scientist", "lead", "senior", "junior", "objective"
}

def extract_email(text: str) -> str:
    """Extract first valid email address or return 'Not found'."""
    matches = EMAIL_PATTERN.findall(text)
    if matches:
        return matches[0].strip()
    return "Not found"

def extract_phone(text: str) -> str:
    """Extract phone number with validation on digit count (7-15 digits)."""
    # Look for lines near contact info first or scan all matches
    matches = PHONE_PATTERN.findall(text)
    for m in matches:
        digits = re.sub(r"\D", "", m)
        if 7 <= len(digits) <= 15:
            # Avoid matching dates like 2018-2022 or zipcodes like 94105
            if not (len(digits) == 8 and ("20" in m or "19" in m) and "-" in m):
                return m.strip()
    return "Not found"

def extract_name(text: str, filename: str = "") -> str:
    """
    Extract candidate name from top lines of the resume text.
    Returns 'Not found' if cannot be reliably extracted.
    """
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    
    # Check first 5 lines for name
    for line in lines[:5]:
        # Often lines look like: 'Dr. Samantha Reed - Lead Data Scientist' or 'Alex Morgan'
        # Split by separator if present
        candidate_segment = re.split(r"[-|•,–]", line)[0].strip()
        
        # Clean title prefixes
        cleaned = re.sub(r"^(Dr\.|Mr\.|Ms\.|Mrs\.|Prof\.)\s+", "", candidate_segment, flags=re.IGNORECASE).strip()
        
        # Check words
        words = cleaned.split()
        if 2 <= len(words) <= 4:
            # Check if all words are alphabetic and capitalized
            if all(w.replace(".", "").isalpha() for w in words):
                # Ensure no common resume headers
                if not any(w.lower() in STOP_HEADER_WORDS for w in words):
                    return candidate_segment
                
        # If single line was just 'Samantha Reed'
        if 2 <= len(candidate_segment.split()) <= 4:
            clean_words = candidate_segment.split()
            if all(w.isalpha() for w in clean_words) and not any(w.lower() in STOP_HEADER_WORDS for w in clean_words):
                return candidate_segment

    return "Not found"

def extract_candidate_info(text: str, filename: str = "") -> Tuple[str, str, str]:
    """Returns (name, email, phone)."""
    return (
        extract_name(text, filename),
        extract_email(text),
        extract_phone(text)
    )
