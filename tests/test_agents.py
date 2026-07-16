"""Basic tests for the Career Advisor core logic (no live LLM calls)"""

from core.tools import analyze_skill_gap
from utils.validators import validate_skills_list, validate_hours_per_week


def test_analyze_skill_gap_basic():
    result = analyze_skill_gap(
        current_skills=["Python", "SQL"],
        required_skills=["Python", "SQL", "Docker", "Kubernetes"]
    )
    assert result["match_percentage"] == 50.0
    assert "Docker" in result["missing_skills"]
    assert "Kubernetes" in result["missing_skills"]
    assert "Python" in result["matching_skills"]


def test_analyze_skill_gap_no_requirements():
    result = analyze_skill_gap(current_skills=["Python"], required_skills=[])
    assert result["match_percentage"] == 0


def test_validate_skills_list():
    assert validate_skills_list([" Python ", "", "SQL", None]) == ["Python", "SQL"]


def test_validate_hours_per_week():
    assert validate_hours_per_week(0) == 1
    assert validate_hours_per_week(200) == 80
    assert validate_hours_per_week(20) == 20
