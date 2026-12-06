import io
from typing import Tuple, Optional
import pypdf

class PDFExtractionResult:
    def __init__(
        self,
        text: str = "",
        page_count: int = 0,
        is_scanned_or_empty: bool = False,
        error: Optional[str] = None
    ):
        self.text = text
        self.page_count = page_count
        self.is_scanned_or_empty = is_scanned_or_empty
        self.error = error

def extract_pdf_content(file_bytes: bytes) -> PDFExtractionResult:
    """
    Defensively extracts text from PDF bytes.
    Detects scanned or image-based PDFs without selectable text and flags them
    for OCR requirement instead of returning incorrect predictions.
    """
    if not file_bytes or len(file_bytes) == 0:
        return PDFExtractionResult(
            error="The uploaded file is empty (0 bytes).",
            is_scanned_or_empty=True
        )

    # Validate PDF signature
    if not file_bytes.startswith(b"%PDF"):
        # Some PDFs may have minor leading whitespace or BOM
        if b"%PDF" not in file_bytes[:1024]:
            return PDFExtractionResult(
                error="Invalid PDF header. File is not a valid PDF document.",
                is_scanned_or_empty=True
            )

    try:
        reader = pypdf.PdfReader(io.BytesIO(file_bytes))
        page_count = len(reader.pages)
        if page_count == 0:
            return PDFExtractionResult(
                page_count=0,
                error="PDF document contains zero pages.",
                is_scanned_or_empty=True
            )

        extracted_pages = []
        for i, page in enumerate(reader.pages):
            try:
                page_text = page.extract_text()
                if page_text:
                    extracted_pages.append(page_text)
            except Exception as pe:
                # Continue attempting to read remaining pages
                continue

        full_text = "\n".join(extracted_pages).strip()

        # Check for scanned or image-only PDF
        # If there are pages but almost no printable characters extracted
        clean_probe = "".join(full_text.split())
        if len(clean_probe) < 25:
            return PDFExtractionResult(
                text=full_text,
                page_count=page_count,
                is_scanned_or_empty=True,
                error=(
                    "OCR Required: Scanned or image-only PDF detected. "
                    "No selectable text could be extracted."
                )
            )

        return PDFExtractionResult(
            text=full_text,
            page_count=page_count,
            is_scanned_or_empty=False,
            error=None
        )

    except pypdf.errors.PdfReadError as e:
        return PDFExtractionResult(
            error=f"Corrupted or password-protected PDF document: {str(e)}",
            is_scanned_or_empty=True
        )
    except Exception as e:
        return PDFExtractionResult(
            error=f"Unexpected error while extracting PDF: {str(e)}",
            is_scanned_or_empty=True
        )
