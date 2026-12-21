import re
from pathlib import Path
import pdfplumber
import docx

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(\+?\d[\d\s\-()]{8,}\d)")

def extract_text(path):
    path = Path(path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        with pdfplumber.open(path) as pdf:
            return "\n".join((page.extract_text() or "") for page in pdf.pages)
    if ext == ".docx":
        d = docx.Document(path)
        return "\n".join(p.text for p in d.paragraphs)
    raise ValueError(f"Unsupported file type: {ext}")

def extract_info(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    email = EMAIL_RE.search(text)
    phone = PHONE_RE.search(text)
    return {
        "name": lines[0] if lines else "",
        "email": email.group(0).lower() if email else "",
        "phone": re.sub(r"\D", "", phone.group(0)) if phone else "",
    }