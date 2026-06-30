import json
from typing import Any
from normalize.phones import normalize_phone
from normalize.skills import normalize_skill

def resolve_path(data: dict, path: str) -> Any:
    if not path:
        return data
        
    parts = path.replace('[', '.[').split('.')
    current = data
    
    for part in parts:
        if not part: continue
        if current is None:
            return None
            
        if part.startswith('[') and part.endswith(']'):
            try:
                idx = int(part[1:-1])
                if isinstance(current, list) and len(current) > idx:
                    current = current[idx]
                else:
                    return None
            except ValueError:
                return None
        else:
            if isinstance(current, dict):
                current = current.get(part)
            else:
                return None
                
    return current


def apply_normalization(val: Any, rule: str) -> Any:
    if not val:
        return val
    if rule == "E164":
        return normalize_phone(str(val))
    elif rule == "canonical":
        if isinstance(val, list):
            # val is a list of skill dicts: [{"name": "JS", "confidence": 0.9, "sources": []}]
            canonicalized_skills = []
            for s in val:
                norm_name = normalize_skill(s.get("name", ""))
                if norm_name:
                    conf = s.get("confidence", 0.0)
                    if conf == 0.0:
                        conf = min(0.5 + (len(s.get("sources", [])) * 0.2), 1.0)
                    canonicalized_skills.append({
                        "name": norm_name,
                        "confidence": conf,
                        "sources": s.get("sources", [])
                    })
            # Deduplicate after normalization
            dedup = {}
            for s in canonicalized_skills:
                n = s["name"]
                if n not in dedup:
                    dedup[n] = s
                else:
                    dedup[n]["sources"] = list(set(dedup[n]["sources"] + s["sources"]))
                    dedup[n]["confidence"] = max(dedup[n]["confidence"], s["confidence"])
            return list(dedup.values())
        elif isinstance(val, str):
            return normalize_skill(val)
    return val

def project_record(record: dict, config: dict) -> dict:
    if not config or "fields" not in config:
        return record
        
    projected = {}
    missing_value_policy = config.get("on_missing", "null")
    
    for field_conf in config["fields"]:
        target_path = field_conf.get("path")
        source_path = field_conf.get("from", target_path)
        normalize_rule = field_conf.get("normalize")
        
        val = resolve_path(record, source_path)
        
        if normalize_rule:
            val = apply_normalization(val, normalize_rule)
        
        if val is None or val == "" or val == []:
            if missing_value_policy == "omit":
                continue
            elif missing_value_policy == "error" and field_conf.get("required"):
                raise ValueError(f"Required field {target_path} is missing")
            else:
                projected[target_path] = None
        else:
            projected[target_path] = val
            
    if config.get("include_confidence"):
        projected["overall_confidence"] = record.get("overall_confidence")
        
    if config.get("include_provenance"):
        projected["provenance"] = record.get("provenance", [])
            
    return projected
