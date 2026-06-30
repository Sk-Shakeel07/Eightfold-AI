import re

SKILL_ALIASES = {
    "js": "JavaScript",
    "javascript": "JavaScript",
    "java script": "JavaScript",
    "ts": "TypeScript",
    "typescript": "TypeScript",
    "py": "Python",
    "python": "Python",
    "aws": "AWS",
    "amazon web services": "AWS",
    "node": "Node.js",
    "nodejs": "Node.js",
    "node.js": "Node.js"
}

def normalize_skill(skill_str: str) -> str:
    if not skill_str:
        return ""
    
    cleaned = skill_str.strip()
    lower_cleaned = cleaned.lower()
    
    if lower_cleaned in SKILL_ALIASES:
        return SKILL_ALIASES[lower_cleaned]
        
    # Default title casing for unknown skills
    # Except if it's already uppercase (like acronyms)
    if cleaned.isupper():
        return cleaned
        
    return cleaned.title()

def normalize_skills(skills_list: list[str]) -> list[str]:
    normalized = []
    seen = set()
    for s in skills_list:
        norm_s = normalize_skill(s)
        if norm_s and norm_s.lower() not in seen:
            seen.add(norm_s.lower())
            normalized.append(norm_s)
    return normalized
