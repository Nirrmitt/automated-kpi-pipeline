from pathlib import Path
from datetime import datetime
import pdfplumber
from src.config import Config

def read_file(file_path: Path) -> str:
    ext = file_path.suffix.lower()
    if ext == ".pdf":
        with pdfplumber.open(file_path) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    elif ext == ".txt":
        return file_path.read_text(encoding="utf-8")
    else:
        raise ValueError(f"Unsupported format: {ext}")

def ingest_raw_documents() -> list[dict]:
    if not Config.RAW_DATA_DIR.exists():
        Config.RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
        
    docs = []
    for file in Config.RAW_DATA_DIR.iterdir():
        if file.is_file() and file.suffix.lower() in [".pdf", ".txt"]:
            docs.append({
                "filename": file.name,
                "content": read_file(file),
                "timestamp": datetime.now().isoformat()
            })
    return docs