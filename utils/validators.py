"""Validation utilities for the AI Career Advisor"""

from typing import List

ALLOWED_RESUME_EXTENSIONS = {".pdf", ".docx"}


def is_valid_resume_filename(filename: str) -> bool:
    """Check that the uploaded resume has a supported extension"""
    return any(filename.lower().endswith(ext) for ext in ALLOWED_RESUME_EXTENSIONS)


def validate_skills_list(skills: List[str]) -> List[str]:
    """Clean and validate a list of skill strings"""
    return [s.strip() for s in skills if s and s.strip()]


def validate_hours_per_week(hours: int) -> int:
    """Clamp hours per week to a sane range"""
    return max(1, min(hours, 80))
