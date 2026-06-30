import re
from datetime import datetime

def normalize_date(date_str: str) -> str | None:
    if not date_str:
        return None
        
    date_str = date_str.strip()
    
    # Try YYYY-MM-DD
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%Y-%m")
    except ValueError:
        pass
        
    # Try YYYY-MM
    try:
        dt = datetime.strptime(date_str, "%Y-%m")
        return dt.strftime("%Y-%m")
    except ValueError:
        pass
        
    # Try MM/YYYY
    try:
        dt = datetime.strptime(date_str, "%m/%Y")
        return dt.strftime("%Y-%m")
    except ValueError:
        pass
        
    # Try Mon YYYY or Month YYYY
    try:
        # e.g. Jan 2022
        dt = datetime.strptime(date_str, "%b %Y")
        return dt.strftime("%Y-%m")
    except ValueError:
        pass
        
    try:
        dt = datetime.strptime(date_str, "%B %Y")
        return dt.strftime("%Y-%m")
    except ValueError:
        pass
        
    # Fallback, just try to extract a year if possible
    match = re.search(r'\b(19|20)\d{2}\b', date_str)
    if match:
        return match.group(0)
        
    return None
