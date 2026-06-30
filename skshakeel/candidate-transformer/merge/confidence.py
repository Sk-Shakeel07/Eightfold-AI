SOURCE_CONFIDENCE_MAP = {
    "GitHub": 0.95,
    "LinkedIn": 0.95,
    "ATS": 0.90,
    "CSV": 0.85,
    "Resume": 0.70,
    "Recruiter Notes": 0.45
}

def calculate_field_confidence(field_value, provenance_info: dict) -> float:
    if not field_value:
        return 0.0
        
    source = provenance_info.get("source", "Unknown")
    base_confidence = SOURCE_CONFIDENCE_MAP.get(source, 0.5)
    
    # We could add more complex logic here based on parsing method, normalization success, etc.
    return base_confidence

def calculate_overall_confidence(record: dict) -> float:
    fields_to_score = ["full_name", "emails", "phones", "location", "links", "headline", "skills", "experience", "education"]
    total_confidence = 0.0
    populated_fields = 0
    
    provenances_list = record.get("provenance", [])
    provenances = {p.get("field"): p for p in provenances_list if isinstance(p, dict)}
    
    for field in fields_to_score:
        val = record.get(field)
        # Check if field is populated (non-empty string, list, or dict with values)
        is_populated = False
        if isinstance(val, (list, str)) and val:
            is_populated = True
        elif isinstance(val, dict) and any(val.values()):
            is_populated = True
            
        if is_populated:
            prov = provenances.get(field, {})
            conf = calculate_field_confidence(val, prov)
            total_confidence += conf
            populated_fields += 1
            
    if populated_fields == 0:
        return 0.0
        
    return round(total_confidence / populated_fields, 2)
