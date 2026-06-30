from typing import Any

def get_empty_canonical() -> dict[str, Any]:
    return {
        "candidate_id": "",
        "full_name": "",
        "emails": [],
        "phones": [],
        "location": {
            "city": "",
            "region": "",
            "country": ""
        },
        "links": {
            "linkedin": "",
            "github": "",
            "portfolio": "",
            "other": []
        },
        "headline": None,
        "years_experience": None,
        "skills": [],
        "experience": [],
        "education": [],
        "provenance": [],
        "overall_confidence": 0.0
    }
