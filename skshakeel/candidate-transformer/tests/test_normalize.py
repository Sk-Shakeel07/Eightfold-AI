import pytest
from normalize.phones import normalize_phone
from normalize.emails import normalize_email
from normalize.skills import normalize_skill, normalize_skills
from normalize.dates import normalize_date

def test_normalize_phone():
    assert normalize_phone("(555) 123-4567") == "+15551234567"
    assert normalize_phone("+1 555 987 6543") == "+15559876543"
    assert normalize_phone("invalid") is None

def test_normalize_email():
    assert normalize_email("John@Google.Com") == "john@google.com"
    assert normalize_email("invalid_email") is None

def test_normalize_skill():
    assert normalize_skill("JS") == "JavaScript"
    assert normalize_skill("java script") == "JavaScript"
    assert normalize_skill("AWS") == "AWS"
    assert normalize_skill("java") == "Java"
    
def test_normalize_skills():
    assert normalize_skills(["JS", "Python", "javascript", "PYTHON", "Docker"]) == ["JavaScript", "Python", "Docker"]

def test_normalize_date():
    assert normalize_date("Jan 2022") == "2022-01"
    assert normalize_date("2022-01-15") == "2022-01"
    assert normalize_date("01/2022") == "2022-01"
