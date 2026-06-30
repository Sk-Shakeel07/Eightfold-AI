import pandas as pd
from typing import Any
from .base import get_empty_canonical
from normalize import normalize_phone, normalize_email, normalize_skills

def parse_csv(filepath: str) -> list[dict[str, Any]]:
    df = pd.read_csv(filepath)
    df = df.fillna("")
    records = []
    
    for idx, row in df.iterrows():
        record = get_empty_canonical()
        record["candidate_id"] = f"csv_{idx}"
        
        if row.get("Name"):
            record["full_name"] = row["Name"].strip()
            record["provenance"].append({"field": "full_name", "source": "CSV", "method": "csv_parser"})
            
        if row.get("Email"):
            record["emails"].append(row["Email"].strip())
            record["provenance"].append({"field": "emails", "source": "CSV", "method": "csv_parser"})
                
        if row.get("Phone"):
            record["phones"].append(str(row["Phone"]).strip())
            record["provenance"].append({"field": "phones", "source": "CSV", "method": "csv_parser"})
                
        if row.get("Skills"):
            skills_list = [s.strip() for s in row["Skills"].split(",")]
            for s in skills_list:
                if s:
                    record["skills"].append({"name": s, "sources": ["CSV"]})
            record["provenance"].append({"field": "skills", "source": "CSV", "method": "csv_parser"})
            
        if row.get("Current Company"):
            record["experience"].append({
                "company": row["Current Company"].strip(),
                "title": "",
                "start": "",
                "end": "",
                "summary": ""
            })
            record["provenance"].append({"field": "experience", "source": "CSV", "method": "csv_parser"})
            
        records.append(record)
        
    return records
