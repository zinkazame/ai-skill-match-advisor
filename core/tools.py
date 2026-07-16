"""Tools for the AI Career Advisor agents"""

from langchain.tools import Tool, StructuredTool
from langchain_community.tools import DuckDuckGoSearchRun
from pydantic import BaseModel, Field
from typing import List, Optional


# Tool Schemas
class SkillAnalysisInput(BaseModel):
    resume_text: str = Field(description="The text content of the resume")
    job_description: Optional[str] = Field(default=None, description="Target job description")


class JobSearchInput(BaseModel):
    skills: List[str] = Field(description="List of skills to match")
    location: Optional[str] = Field(default=None, description="Preferred location")
    experience_level: Optional[str] = Field(default=None, description="Experience level")


class GapAnalysisInput(BaseModel):
    current_skills: List[str] = Field(description="User's current skills")
    required_skills: List[str] = Field(description="Skills required for target job")


# Tool Functions
def analyze_skills(resume_text: str, job_description: str = None) -> dict:
    """Extract and categorize skills from resume"""
    # This would integrate with NLP models
    return {
        "technical_skills": [],
        "soft_skills": [],
        "certifications": [],
        "experience_level": "mid",
        "skill_gaps": [] if not job_description else []
    }


def search_jobs(skills: List[str], location: str = None, experience_level: str = None) -> List[dict]:
    """Search for matching jobs based on skills"""
    # This would integrate with job APIs
    return [
        {
            "title": "Sample Job",
            "company": "Sample Company",
            "match_score": 0.85,
            "required_skills": skills,
            "location": location or "Remote"
        }
    ]


def analyze_skill_gap(current_skills: List[str], required_skills: List[str]) -> dict:
    """Analyze gap between current and required skills"""
    missing = set(required_skills) - set(current_skills)
    overlap = set(current_skills) & set(required_skills)

    return {
        "missing_skills": list(missing),
        "matching_skills": list(overlap),
        "match_percentage": len(overlap) / len(required_skills) * 100 if required_skills else 0,
        "priority_skills": list(missing)[:5]
    }


def get_learning_resources(skill: str) -> List[dict]:
    """Get learning resources for a specific skill"""
    return [
        {
            "skill": skill,
            "resource_type": "course",
            "platform": "Coursera",
            "url": f"https://coursera.org/search?query={skill}",
            "duration": "4 weeks",
            "level": "intermediate"
        }
    ]


# Create Tool Instances
skill_analyzer_tool = StructuredTool.from_function(
    func=analyze_skills,
    name="skill_analyzer",
    description="Analyze skills from resume text and optionally compare with job requirements",
    args_schema=SkillAnalysisInput
)

job_search_tool = StructuredTool.from_function(
    func=search_jobs,
    name="job_search",
    description="Search for jobs matching given skills and preferences",
    args_schema=JobSearchInput
)

gap_analyzer_tool = StructuredTool.from_function(
    func=analyze_skill_gap,
    name="gap_analyzer",
    description="Analyze the gap between current skills and required skills",
    args_schema=GapAnalysisInput
)

web_search_tool = DuckDuckGoSearchRun()


def get_all_tools():
    """Get all available tools"""
    return [
        skill_analyzer_tool,
        job_search_tool,
        gap_analyzer_tool,
        Tool(
            name="web_search",
            func=web_search_tool.run,
            description="Search the web for job market trends, salary info, and career advice"
        )
    ]
