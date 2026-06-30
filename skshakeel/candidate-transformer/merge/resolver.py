from typing import Any
from .confidence import calculate_overall_confidence, SOURCE_CONFIDENCE_MAP

def get_source_priority(source: str) -> int:
    # Higher is better
    priority = {
        "LinkedIn": 10,
        "GitHub": 9,
        "ATS": 8,
        "CSV": 7,
        "Resume": 5,
        "Recruiter Notes": 3,
        "Unknown": 0
    }
    return priority.get(source, 0)

def are_duplicates(rec1: dict, rec2: dict) -> bool:
    # 1. Email overlap
    emails1 = set(rec1.get("emails", []))
    emails2 = set(rec2.get("emails", []))
    if emails1 and emails2 and emails1.intersection(emails2):
        return True
        
    # 2. Phone overlap
    phones1 = set(rec1.get("phones", []))
    phones2 = set(rec2.get("phones", []))
    if phones1 and phones2 and phones1.intersection(phones2):
        return True
        
    # 3. GitHub overlap
    gh1 = rec1.get("links", {}).get("github")
    gh2 = rec2.get("links", {}).get("github")
    if gh1 and gh2 and gh1 == gh2:
        return True
        
    # 4. LinkedIn overlap
    li1 = rec1.get("links", {}).get("linkedin")
    li2 = rec2.get("links", {}).get("linkedin")
    if li1 and li2 and li1 == li2:
        return True
        
    # 5. Name exact match (simplified version of Name + Company)
    name1 = rec1.get("full_name")
    name2 = rec2.get("full_name")
    if name1 and name2 and name1.lower() == name2.lower():
        # In a real app we'd check company too, but for simplicity we match on name if no emails/phones present
        return True
        
    return False

def resolve_conflict_single_value(val1, val2, prov1: dict, prov2: dict):
    if not val1:
        return val2, prov2
    if not val2:
        return val1, prov1
        
    if val1 == val2:
        return val1, prov1
        
    # Use priority
    p1 = get_source_priority(prov1.get("source", ""))
    p2 = get_source_priority(prov2.get("source", ""))
    
    if p1 >= p2:
        return val1, prov1
    else:
        return val2, prov2

def resolve_conflict_list(list1: list, list2: list, prov1: dict, prov2: dict, field_name: str = ""):
    if field_name == "skills":
        # special merging for skills list of dicts
        merged_skills = {}
        for s in list1:
            name = s.get("name", "").lower()
            merged_skills[name] = {"name": s.get("name"), "sources": set(s.get("sources", []))}
        for s in list2:
            name = s.get("name", "").lower()
            if name in merged_skills:
                merged_skills[name]["sources"].update(s.get("sources", []))
            else:
                merged_skills[name] = {"name": s.get("name"), "sources": set(s.get("sources", []))}
                
        # Calculate confidence per skill
        final_skills = []
        for v in merged_skills.values():
            sources = list(v["sources"])
            # simple confidence: base 0.5 + 0.2 per source
            conf = min(0.5 + (len(sources) * 0.2), 1.0)
            final_skills.append({"name": v["name"], "confidence": conf, "sources": sources})
            
        p1 = get_source_priority(prov1.get("source", ""))
        p2 = get_source_priority(prov2.get("source", ""))
        return final_skills, prov1 if p1 >= p2 else prov2
        
    # For lists like emails, we take union
    merged_list = []
    merged_list.extend(list1)
    
    # We'll just append unique items from list2
    if list1 and isinstance(list1[0], str):
        existing_lower = {str(x).lower() for x in list1}
        for item in list2:
            if str(item).lower() not in existing_lower:
                merged_list.append(item)
    else:
        # Just concat for dicts (like experience) for simplicity
        merged_list.extend(list2)
        
    p1 = get_source_priority(prov1.get("source", ""))
    p2 = get_source_priority(prov2.get("source", ""))
    return merged_list, prov1 if p1 >= p2 else prov2

def prov_list_to_dict(prov_list: list) -> dict:
    return {p.get("field"): p for p in prov_list}

def merge_two_records(rec1: dict, rec2: dict) -> dict:
    merged = {
        "candidate_id": f"{rec1.get('candidate_id')}_{rec2.get('candidate_id')}",
        "provenance": [],
        "location": {},
        "links": {}
    }
    
    prov1 = prov_list_to_dict(rec1.get("provenance", []))
    prov2 = prov_list_to_dict(rec2.get("provenance", []))
    
    # Merge primitive fields
    for field in ["full_name", "headline", "years_experience"]:
        v1, v2 = rec1.get(field), rec2.get(field)
        p1, p2 = prov1.get(field, {}), prov2.get(field, {})
        v_merged, p_merged = resolve_conflict_single_value(v1, v2, p1, p2)
        merged[field] = v_merged
        if p_merged and v_merged is not None:
            p_merged["field"] = field
            merged["provenance"].append(p_merged)
            
    # Merge dict fields
    for d_field in ["location", "links"]:
        d1, d2 = rec1.get(d_field, {}), rec2.get(d_field, {})
        p1, p2 = prov1.get(d_field, {}), prov2.get(d_field, {})
        
        for k in set(d1.keys()).union(d2.keys()):
            if k == "other": continue
            v_merged, _ = resolve_conflict_single_value(d1.get(k), d2.get(k), p1, p2)
            merged[d_field][k] = v_merged
            
        winning_prov = p1 if get_source_priority(p1.get("source", "")) >= get_source_priority(p2.get("source", "")) else p2
        if winning_prov and any(merged[d_field].values()):
            winning_prov["field"] = d_field
            merged["provenance"].append(winning_prov)
            
    # Merge list fields
    for l_field in ["emails", "phones", "skills", "experience", "education"]:
        l1, l2 = rec1.get(l_field, []), rec2.get(l_field, [])
        p1, p2 = prov1.get(l_field, {}), prov2.get(l_field, {})
        v_merged, p_merged = resolve_conflict_list(l1, l2, p1, p2, l_field)
        merged[l_field] = v_merged
        if p_merged and v_merged:
            p_merged["field"] = l_field
            merged["provenance"].append(p_merged)
            
    # Recalculate overall confidence
    merged["overall_confidence"] = calculate_overall_confidence(merged)
    return merged

def merge_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    merged_records = []
    
    for new_rec in records:
        matched = False
        for i, existing_rec in enumerate(merged_records):
            if are_duplicates(existing_rec, new_rec):
                merged_records[i] = merge_two_records(existing_rec, new_rec)
                matched = True
                break
        if not matched:
            new_rec["overall_confidence"] = calculate_overall_confidence(new_rec)
            merged_records.append(new_rec)
            
    return merged_records
