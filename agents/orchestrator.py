"""Orchestrator - Coordinates all agents using LangGraph"""

from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated, Sequence, Dict, Any, List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
import operator

from agents.skill_analyzer_agent import SkillAnalyzerAgent
from agents.job_matcher_agent import JobMatcherAgent
from agents.gap_analyzer_agent import GapAnalyzerAgent
from agents.learning_path_agent import LearningPathAgent
from agents.career_coach_agent import CareerCoachAgent
from core.memory import AgentMemory


class AgentState(TypedDict):
    """State shared between agents"""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    user_profile: Dict[str, Any]
    current_skills: List[str]
    target_job: str
    skill_gaps: List[str]
    job_matches: List[Dict]
    learning_path: Dict
    next_agent: str
    final_response: str


class CareerAdvisorOrchestrator:
    """Orchestrates the multi-agent career advisor system"""

    def __init__(self, user_id: str):
        self.user_id = user_id
        self.memory = AgentMemory(user_id)

        # Initialize agents
        self.skill_analyzer = SkillAnalyzerAgent()
        self.job_matcher = JobMatcherAgent()
        self.gap_analyzer = GapAnalyzerAgent()
        self.learning_path = LearningPathAgent()
        self.career_coach = CareerCoachAgent()

        # Build the graph
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""

        workflow = StateGraph(AgentState)

        workflow.add_node("router", self._route_request)
        workflow.add_node("skill_analysis", self._run_skill_analysis)
        workflow.add_node("job_matching", self._run_job_matching)
        workflow.add_node("gap_analysis", self._run_gap_analysis)
        workflow.add_node("learning_path_node", self._run_learning_path)
        workflow.add_node("career_coaching", self._run_career_coaching)
        workflow.add_node("synthesize", self._synthesize_response)

        workflow.set_entry_point("router")

        workflow.add_conditional_edges(
            "router",
            self._determine_next_agent,
            {
                "skill_analysis": "skill_analysis",
                "job_matching": "job_matching",
                "gap_analysis": "gap_analysis",
                "learning_path": "learning_path_node",
                "career_coaching": "career_coaching",
                "synthesize": "synthesize"
            }
        )

        for agent in ["skill_analysis", "job_matching", "gap_analysis",
                      "learning_path_node", "career_coaching"]:
            workflow.add_edge(agent, "synthesize")

        workflow.add_edge("synthesize", END)

        return workflow.compile()

    def _route_request(self, state: AgentState) -> AgentState:
        """Route the request to appropriate agent(s)"""
        messages = state.get("messages", [])
        if not messages:
            state["next_agent"] = "career_coaching"
            return state

        full_message = messages[-1].content.lower()

        # The frontend prepends context (resume analysis, skills, target job)
        # before the actual question. That context often contains words like
        # "skills" or "resume" many times over, which would otherwise hijack
        # routing. Only look at the part after "question:" for routing.
        if "question:" in full_message:
            last_message = full_message.split("question:")[-1]
        else:
            last_message = full_message

        if any(word in last_message for word in ["skills", "experience"]):
            state["next_agent"] = "skill_analysis"
        elif any(word in last_message for word in ["job", "position", "role", "opportunity"]):
            state["next_agent"] = "job_matching"
        elif any(word in last_message for word in ["gap", "missing", "need to learn"]):
            state["next_agent"] = "gap_analysis"
        elif any(word in last_message for word in ["learn", "course", "study", "roadmap"]):
            state["next_agent"] = "learning_path"
        else:
            state["next_agent"] = "career_coaching"

        return state

    def _determine_next_agent(self, state: AgentState) -> str:
        """Determine which agent to run next"""
        return state.get("next_agent", "career_coaching")

    def _run_skill_analysis(self, state: AgentState) -> AgentState:
        """Run skill analysis agent"""
        messages = state.get("messages", [])
        last_message = messages[-1].content if messages else ""

        result = self.skill_analyzer.analyze(last_message)
        state["messages"] = state.get("messages", []) + [
            AIMessage(content=result["raw_output"])
        ]
        return state

    def _run_job_matching(self, state: AgentState) -> AgentState:
        """Run job matching agent"""
        skills = state.get("current_skills", [])

        result = self.job_matcher.find_matches(skills)
        state["job_matches"] = result
        state["messages"] = state.get("messages", []) + [
            AIMessage(content=result["raw_output"])
        ]
        return state

    def _run_gap_analysis(self, state: AgentState) -> AgentState:
        """Run gap analysis agent"""
        current_skills = state.get("current_skills", [])
        target_job = state.get("target_job", "")

        result = self.gap_analyzer.analyze_gaps(
            current_skills=current_skills,
            target_job=target_job,
            required_skills=[]
        )
        state["skill_gaps"] = result
        state["messages"] = state.get("messages", []) + [
            AIMessage(content=result["raw_output"])
        ]
        return state

    def _run_learning_path(self, state: AgentState) -> AgentState:
        """Run learning path agent"""
        skill_gaps = state.get("skill_gaps", {})
        skills_to_learn = skill_gaps.get("missing_skills", []) if isinstance(skill_gaps, dict) else []

        result = self.learning_path.create_learning_path(
            skills_to_learn=skills_to_learn[:5],
            current_level="intermediate",
            available_hours_per_week=10
        )
        state["learning_path"] = result
        state["messages"] = state.get("messages", []) + [
            AIMessage(content=result["raw_output"])
        ]
        return state

    def _run_career_coaching(self, state: AgentState) -> AgentState:
        """Run career coaching agent"""
        messages = state.get("messages", [])
        last_message = messages[-1].content if messages else ""

        context = self.memory.get_context()
        result = self.career_coach.coach(last_message, context)

        state["messages"] = state.get("messages", []) + [
            AIMessage(content=result["raw_output"])
        ]
        return state

    def _synthesize_response(self, state: AgentState) -> AgentState:
        """Synthesize final response"""
        messages = state.get("messages", [])
        if messages:
            state["final_response"] = messages[-1].content
        return state

    def run(self, user_input: str) -> str:
        """Run the orchestrator with user input"""
        initial_state: AgentState = {
            "messages": [HumanMessage(content=user_input)],
            "user_profile": self.memory.user_profile,
            "current_skills": [],
            "target_job": "",
            "skill_gaps": [],
            "job_matches": [],
            "learning_path": {},
            "next_agent": "",
            "final_response": ""
        }

        result = self.graph.invoke(initial_state)
        return result.get("final_response", "I apologize, but I couldn't process your request.")

    async def run_async(self, user_input: str) -> str:
        """Run the orchestrator asynchronously"""
        initial_state: AgentState = {
            "messages": [HumanMessage(content=user_input)],
            "user_profile": self.memory.user_profile,
            "current_skills": [],
            "target_job": "",
            "skill_gaps": [],
            "job_matches": [],
            "learning_path": {},
            "next_agent": "",
            "final_response": ""
        }

        result = await self.graph.ainvoke(initial_state)
        return result.get("final_response", "I apologize, but I couldn't process your request.")