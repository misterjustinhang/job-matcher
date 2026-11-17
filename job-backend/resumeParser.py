from pathlib import Path
from pypdf import PdfReader
from docx import Document

def parse_resume(file_path: str | Path) -> str:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    suffix = path.suffix.lower()
    text = ""

    if suffix == ".pdf":
        try:
            reader = PdfReader(str(path))
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        except Exception as e:
            raise ValueError(f"Failed to parse PDF file: {str(e)}")

    elif suffix == ".docx":
        try:
            doc = Document(str(path))
            
            # Extract text from standard paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
            
            # Extract text from tables (Crucial for multi-column or structured resumes)
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        text += " ".join(row_text) + "\n"
                        
        except Exception as e:
            raise ValueError(f"Failed to parse DOCX file: {str(e)}")
            
    else:
        raise ValueError(f"Unsupported file format: {suffix}")

    if not text.strip():
        raise ValueError(
            "No readable text found."
        )

    return text.strip()