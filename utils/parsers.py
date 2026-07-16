"""Utility functions for parsing documents"""

from PyPDF2 import PdfReader
from docx import Document
from io import BytesIO


def parse_resume(content: bytes, filename: str) -> str:
    """Parse resume from PDF or DOCX"""

    if filename.lower().endswith('.pdf'):
        return parse_pdf(content)
    elif filename.lower().endswith('.docx'):
        return parse_docx(content)
    else:
        raise ValueError(f"Unsupported file format: {filename}")


def parse_pdf(content: bytes) -> str:
    """Extract text from PDF"""
    pdf_file = BytesIO(content)
    reader = PdfReader(pdf_file)

    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"

    return text.strip()


def parse_docx(content: bytes) -> str:
    """Extract text from DOCX"""
    docx_file = BytesIO(content)
    doc = Document(docx_file)

    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"

    return text.strip()
