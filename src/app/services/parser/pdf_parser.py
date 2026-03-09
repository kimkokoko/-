from pathlib import Path


def parse_pdf_to_text(path: str) -> str:
    # MVP fallback parser: returns binary length metadata only.
    # Replace with pypdf/unstructured pipeline in production.
    p = Path(path)
    raw = p.read_bytes()
    return f"[PDF_BINARY_LENGTH]{len(raw)}"
