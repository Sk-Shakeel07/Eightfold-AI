import pytest
from merge.resolver import are_duplicates, merge_two_records, merge_records

def test_are_duplicates():
    rec1 = {"emails": ["test@example.com"], "full_name": "Test User"}
    rec2 = {"emails": ["test@example.com"], "full_name": "Test User 2"}
    rec3 = {"emails": ["other@example.com"], "full_name": "Test User"}
    
    assert are_duplicates(rec1, rec2) is True
    assert are_duplicates(rec1, rec3) is True # Matches on name
    
def test_merge_two_records():
    rec1 = {
        "candidate_id": "1",
        "full_name": "John Doe",
        "emails": ["john@test.com"],
        "skills": [{"name": "Python", "sources": ["ATS"]}],
        "provenance": [
            {"field": "full_name", "source": "ATS", "method": "json_parser"},
            {"field": "emails", "source": "ATS", "method": "json_parser"}
        ]
    }
    
    rec2 = {
        "candidate_id": "2",
        "full_name": "Johnathon Doe",
        "emails": ["john@test.com"],
        "skills": [{"name": "Docker", "sources": ["LinkedIn"]}, {"name": "Python", "sources": ["LinkedIn"]}],
        "provenance": [
            {"field": "full_name", "source": "LinkedIn", "method": "api"},
            {"field": "emails", "source": "LinkedIn", "method": "api"}
        ]
    }
    
    merged = merge_two_records(rec1, rec2)
    
    assert merged["full_name"] == "Johnathon Doe" # LinkedIn has higher priority
    
    skill_names = [s["name"] for s in merged["skills"]]
    assert "Python" in skill_names
    assert "Docker" in skill_names
    
    # Python should have multiple sources now
    python_skill = next(s for s in merged["skills"] if s["name"] == "Python")
    assert set(python_skill["sources"]) == {"ATS", "LinkedIn"}
    assert python_skill["confidence"] > 0.5
    
    prov_full_name = next(p for p in merged["provenance"] if p["field"] == "full_name")
    assert prov_full_name["source"] == "LinkedIn"
