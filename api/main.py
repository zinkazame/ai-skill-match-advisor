"""FastAPI application for the Career Advisor"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn

from agents.orchestrator import CareerAdvisorOrchestrator
from utils.parsers import parse_resume


app = FastAPI(
    title="AI Career Advisor API",
    description="Agentic AI solution for skill-job mismatch",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrators = {}


class ChatRequest(BaseModel):
    user_id: str
    message: str


class ChatResponse(BaseModel):
    response: str
    agent_used: Optional[str] = None


class JobMatchRequest(BaseModel):
    user_id: str
    skills: List[str]
    preferences: Optional[dict] = None


def get_orchestrator(user_id: str) -> CareerAdvisorOrchestrator:
    """Get or create orchestrator for user"""
    if user_id not in orchestrators:
        orchestrators[user_id] = CareerAdvisorOrchestrator(user_id)
    return orchestrators[user_id]


@app.get("/")
async def root():
    return {"message": "AI Career Advisor API", "status": "running"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint"""
    try:
        orchestrator = get_orchestrator(request.user_id)
        response = await orchestrator.run_async(request.message)
        return ChatResponse(response=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze-resume")
async def analyze_resume(
    user_id: str,
    file: UploadFile = File(...),
    target_job: Optional[str] = None
):
    """Analyze uploaded resume"""
    try:
        content = await file.read()
        resume_text = parse_resume(content, file.filename)

        orchestrator = get_orchestrator(user_id)
        prompt = f"Analyze this resume and identify all skills:\n\n{resume_text}"
        if target_job:
            prompt += f"\n\nTarget job: {target_job}"

        response = await orchestrator.run_async(prompt)
        return {"analysis": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/find-jobs")
async def find_jobs(request: JobMatchRequest):
    """Find matching jobs"""
    try:
        orchestrator = get_orchestrator(request.user_id)
        skills_str = ", ".join(request.skills)
        prompt = f"Find job matches for these skills: {skills_str}"

        response = await orchestrator.run_async(prompt)
        return {"matches": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/learning-path")
async def create_learning_path(
    user_id: str,
    skills: List[str],
    hours_per_week: int = 10,
    timeline_months: int = 6
):
    """Create a learning path"""
    try:
        orchestrator = get_orchestrator(user_id)
        skills_str = ", ".join(skills)
        prompt = f"""Create a learning path for these skills: {skills_str}
        Available time: {hours_per_week} hours/week
        Target timeline: {timeline_months} months"""

        response = await orchestrator.run_async(prompt)
        return {"learning_path": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
