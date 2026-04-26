"""Document parsing service.

Extracts text from various document formats so they can be fed into
DeepEval's Synthesizer for golden-set generation.
"""

from pathlib import Path


def parse_document(file_path: str) -> str:
    """
    Parse a document file and return its text content.

    Supported formats:
        - PDF  → PyMuPDF (fitz)
        - DOCX → unstructured
        - TXT  → standard file read
        - MD   → standard file read
        - CSV  → pandas DataFrame to string

    Args:
        file_path: Absolute or relative path to the document file.

    Returns:
        The extracted text content as a single string.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file type is unsupported.
        RuntimeError: If parsing fails for any reason.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    suffix = path.suffix.lower()

    try:
        if suffix == ".pdf":
            return _parse_pdf(path)
        elif suffix == ".docx":
            return _parse_docx(path)
        elif suffix in (".txt", ".md"):
            return _parse_text(path)
        elif suffix == ".csv":
            return _parse_csv(path)
        else:
            raise ValueError(
                f"Unsupported file type '{suffix}'. "
                f"Supported types: .pdf, .docx, .txt, .md, .csv"
            )
    except (FileNotFoundError, ValueError):
        raise
    except Exception as exc:
        raise RuntimeError(f"Failed to parse document '{file_path}': {str(exc)}") from exc


def _parse_pdf(path: Path) -> str:
    """Extract text from PDF using PyMuPDF (fitz)."""
    import fitz  # PyMuPDF

    doc = fitz.open(str(path))
    pages = []
    for page in doc:
        pages.append(page.get_text())
    doc.close()

    text = "\n\n".join(pages)
    if not text.strip():
        raise RuntimeError(f"PDF '{path.name}' appears to contain no extractable text. It may be a scanned/image-based PDF.")
    return text


def _parse_docx(path: Path) -> str:
    """Extract text from DOCX.

    Uses unstructured if available, otherwise falls back to python-docx.
    """
    try:
        from unstructured.partition.docx import partition_docx

        elements = partition_docx(filename=str(path))
        text = "\n\n".join(str(el) for el in elements)

        if not text.strip():
            raise RuntimeError(f"DOCX file '{path.name}' appears to be empty or could not be parsed.")
        return text
    except ImportError:
        # Fallback to python-docx if unstructured is not installed
        try:
            from docx import Document

            doc = Document(str(path))
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            text = "\n\n".join(paragraphs)

            if not text.strip():
                raise RuntimeError(f"DOCX file '{path.name}' appears to be empty or could not be parsed.")
            return text
        except ImportError:
            raise RuntimeError(
                "Neither 'unstructured' nor 'python-docx' is installed. "
                "Install one with: pip install unstructured  OR  pip install python-docx"
            )


def _parse_text(path: Path) -> str:
    """Read plain text or Markdown files."""
    # Try UTF-8 first, then fall back to latin-1
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="latin-1")

    if not text.strip():
        raise RuntimeError(f"Text file '{path.name}' is empty.")
    return text


def _parse_csv(path: Path) -> str:
    """Parse CSV file and convert to readable text.

    Uses pandas if available, otherwise falls back to the csv module.
    """
    try:
        import pandas as pd

        df = pd.read_csv(str(path))

        if df.empty:
            raise RuntimeError(f"CSV file '{path.name}' is empty.")

        # Convert DataFrame to a string representation
        text_parts = []
        for _, row in df.iterrows():
            row_text = ". ".join(f"{col}: {val}" for col, val in row.items() if pd.notna(val))
            text_parts.append(row_text)

        text = "\n\n".join(text_parts)

        if not text.strip():
            raise RuntimeError(f"CSV file '{path.name}' contains no usable text after conversion.")
        return text

    except (ImportError, ValueError, Exception):
        # Fallback: use the csv module from stdlib
        # Catch ValueError and other exceptions too, since pandas may fail
        # with binary incompatibility errors (e.g., numpy version mismatch)
        import csv as csv_module

        text_parts = []
        with open(str(path), "r", encoding="utf-8") as f:
            reader = csv_module.DictReader(f)
            for row in reader:
                row_text = ". ".join(f"{col}: {val}" for col, val in row.items() if val)
                if row_text:
                    text_parts.append(row_text)

        if not text_parts:
            raise RuntimeError(f"CSV file '{path.name}' is empty or could not be parsed.")
        return "\n\n".join(text_parts)