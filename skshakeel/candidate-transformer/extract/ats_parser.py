import json
from typing import Any
from .base import get_empty_canonical
from normalize import normalize_phone, normalize_email, normalize_skills

def parse_ats(filepath: str) -> list[dict[str, Any]]:
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    candidates = data.get("candidates", [])
    records = []
    
    for idx, c in enumerate(candidates):
        record = get_empty_canonical()
        record["candidate_id"] = f"ats_{idx}"
        
        if c.get("CandidateName"):
            record["full_name"] = c["CandidateName"].strip()
            record["provenance"].append({"field": "full_name", "source": "ATS", "method": "json_parser"})
            
        if c.get("CandidateEmail"):
            record["emails"].append(c["CandidateEmail"].strip())
            record["provenance"].append({"field": "emails", "source": "ATS", "method": "json_parser"})
                
        if c.get("CandidatePhone"):
            record["phones"].append(str(c["CandidatePhone"]).strip())
            record["provenance"].append({"field": "phones", "source": "ATS", "method": "json_parser"})
                
        if c.get("CandidateLocation"):
            loc = c["CandidateLocation"].split(",")
            if len(loc) >= 1:
                record["location"]["city"] = loc[0].strip()
            if len(loc) >= 2:
                record["location"]["region"] = loc[1].strip()
            if len(loc) >= 3:
                record["location"]["country"] = loc[2].strip()
            record["provenance"].append({"field": "location", "source": "ATS", "method": "json_parser"})
            
        if c.get("CandidateSkills"):
            for s in c["CandidateSkills"]:
                if s:
                    record["skills"].append({"name": s.strip(), "sources": ["ATS"]})
            record["provenance"].append({"field": "skills", "source": "ATS", "method": "json_parser"})
            
        if c.get("CandidateLinkedIn"):
            record["links"]["linkedin"] = c["CandidateLinkedIn"].strip()
            record["provenance"].append({"field": "links", "source": "ATS", "method": "json_parser"})
            
        records.append(record)
        
    return records
