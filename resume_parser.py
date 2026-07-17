"""
resume_parser.py
-----------------
Handles extraction of raw text from uploaded resume files (PDF or DOCX).
"""

import io
from pypdf import PdfReader
import docx


def extract_text_from_pdf(file) -> str:
    """
    Extract text from every page of a PDF file.
    'file' can be a file path (str) or a file-like object (e.g. Streamlit upload).
    """
    text_chunks = []
    reader = PdfReader(file)
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_chunks.append(page_text)
    return "\n".join(text_chunks)


def extract_text_from_docx(file) -> str:
    """
    Extract text from every paragraph of a DOCX file.
    'file' can be a file path (str) or a file-like object.
    """
    document = docx.Document(file)
    text_chunks = [para.text for para in document.paragraphs if para.text.strip()]

    # Also capture text inside tables (common in resumes)
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text_chunks.append(cell.text)

    return "\n".join(text_chunks)


def extract_resume_text(file, filename: str) -> str:
    """
    Dispatch extraction based on file extension.

    Parameters
    ----------
    file : file-like object or path
    filename : str, used to detect extension (.pdf or .docx)

    Returns
    -------
    str : extracted raw text
    """
    filename_lower = filename.lower()

    if filename_lower.endswith(".pdf"):
        return extract_text_from_pdf(file)
    elif filename_lower.endswith(".docx"):
        return extract_text_from_docx(file)
    else:
        raise ValueError(
            f"Unsupported file type: '{filename}'. Only .pdf and .docx are supported."
        )


def validate_file(filename: str, file_size_bytes: int, max_size_mb: int = 5) -> tuple[bool, str]:
    """
    Validate file type and size before processing.

    Returns
    -------
    (is_valid, message)
    """
    allowed_extensions = (".pdf", ".docx")
    if not filename.lower().endswith(allowed_extensions):
        return False, "Invalid file type. Please upload a PDF or DOCX file."

    max_bytes = max_size_mb * 1024 * 1024
    if file_size_bytes > max_bytes:
        return False, f"File too large. Maximum allowed size is {max_size_mb} MB."

    return True, "Valid file."


if __name__ == "__main__":
    # Quick manual test (requires a sample file in sample_resumes/)
    import sys
    if len(sys.argv) > 1:
        path = sys.argv[1]
        text = extract_resume_text(path, path)
        print(text[:1000])
    else:
        print("Usage: python resume_parser.py <path_to_resume.pdf_or_docx>")
