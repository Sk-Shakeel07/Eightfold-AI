import pdfplumber
import re
from typing import Any
from .base import get_empty_canonical
from normalize import normalize_email, normalize_phone

def parse_resume(filepath: str) -> list[dict[str, Any]]:
    text = ""
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception:
        # Fallback if pdfplumber fails or it's a dummy text file
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                text = f.read()
        except Exception:
            pass

    if not text:
        return []

    record = get_empty_canonical()
    record["candidate_id"] = "resume_1"
    
    # Very basic naive extraction for demo purposes
    
    # Extract Email
    email_match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
    if email_match:
        record["emails"].append(email_match.group(0))
        record["provenance"].append({"field": "emails", "source": "Resume", "method": "pdf_parser"})
            
    # Extract Phone
    phone_match = re.search(r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", text)
    if phone_match:
        record["phones"].append(phone_match.group(0))
        record["provenance"].append({"field": "phones", "source": "Resume", "method": "pdf_parser"})
            
    # Name is usually first line
    lines = text.strip().split('\n')
    if lines:
        record["full_name"] = lines[0].strip()
        record["provenance"].append({"field": "full_name", "source": "Resume", "method": "pdf_parser"})
        
    return [record]
