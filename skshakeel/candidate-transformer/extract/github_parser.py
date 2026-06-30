import json
from typing import Any
from .base import get_empty_canonical
from normalize import normalize_email

def parse_github(filepath: str) -> list[dict[str, Any]]:
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    # Github api returns a single profile dict
    record = get_empty_canonical()
    record["candidate_id"] = f"github_{data.get('login', 'unknown')}"
    
    if data.get("name"):
        record["full_name"] = data["name"].strip()
        record["provenance"].append({"field": "full_name", "source": "GitHub", "method": "api"})
        
    if data.get("email"):
        record["emails"].append(data["email"].strip())
        record["provenance"].append({"field": "emails", "source": "GitHub", "method": "api"})
            
    if data.get("location"):
        record["location"]["city"] = data["location"].strip()
        record["provenance"].append({"field": "location", "source": "GitHub", "method": "api"})
        
    if data.get("html_url"):
        record["links"]["github"] = data["html_url"].strip()
        record["provenance"].append({"field": "links", "source": "GitHub", "method": "api"})
        
    if data.get("bio"):
        record["headline"] = data["bio"].strip()
        record["provenance"].append({"field": "headline", "source": "GitHub", "method": "api"})
        
    if data.get("blog"):
        record["links"]["portfolio"] = data["blog"].strip()
        
    return [record]
