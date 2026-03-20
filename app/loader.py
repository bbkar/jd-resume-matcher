"""
loader.py – Load resume/JD text from plain text, PDF, or DOCX files.
"""
from pathlib import Path


def load_text(source: str) -> str:
    """
    Accept a raw string or a file path (.txt, .pdf, .docx).
    Returns plain text string.
    """
    path = Path(source)
    if not path.exists():
        # treat as raw text passed directly
        return source.strip()

    suffix = path.suffix.lower()

    if suffix == ".txt":
        return path.read_text(encoding="utf-8")

    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if suffix in (".docx", ".doc"):
        from docx import Document
        doc = Document(str(path))
        return "\n".join(p.text for p in doc.paragraphs)

    raise ValueError(f"Unsupported file type: {suffix}")
