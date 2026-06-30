import re

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

def normalize_email(email_str: str) -> str | None:
    if not email_str:
        return None
        
    cleaned = email_str.strip().lower()
    
    if EMAIL_REGEX.match(cleaned):
        return cleaned
        
    return None
