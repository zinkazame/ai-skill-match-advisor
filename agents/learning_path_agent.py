"""Learning Path Agent - Creates personalized learning plans"""

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage
from core.llm_config import get_creative_llm
from core.tools import get_learning_resources
from langchain.tools import Tool
from typing import Dict, Any, List


LEARNING_PATH_PROMPT = """You are an expert Learning Path Designer Agent specializing in:
1. Creating personalized learning roadmaps
2. Recommending optimal learning resources
3. Designing efficient skill acquisition strategies
4. Balancing theory and practical application
5. Adapting to different learning styles and time constraints

When designing learning paths:
- Consider prerequisite skills and learning order
- Mix different resource types (courses, projects, books)
- Include hands-on projects and portfolio builders
- Set realistic milestones and checkpoints
- Account for the learner's available time

Always create actionable, time-bound learning plans."""


class LearningPathAgent:
    """Agent for creating personalized learning paths"""

    def __init__(self):
        self.llm = get_creative_llm()
        self.tools = [
            Tool(
                name="get_learning_resources",
                func=lambda x: get_learning_resources(x),
                description="Get learning resources for a specific skill"
            )
        ]
        self.prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=LEARNING_PATH_PROMPT),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])

        self.agent = create_openai_functions_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=self.prompt
        )

        self.executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True
        )

    def create_learning_path(
        self,
        skills_to_learn: List[str],
        current_level: str,
        available_hours_per_week: int,
        learning_style: str = "mixed",
        timeline_months: int = 6
    ) -> Dict[str, Any]:
        """Create a personalized learning path"""

        input_text = f"""Create a comprehensive learning path:

SKILLS TO LEARN:
{', '.join(skills_to_learn)}

LEARNER PROFILE:
- Current Level: {current_level}
- Available Hours/Week: {available_hours_per_week}
- Learning Style: {learning_style}
- Target Timeline: {timeline_months} months

Please provide:
1. Ordered learning roadmap with phases
2. Specific resources for each skill (courses, tutorials, books)
3. Hands-on projects for portfolio building
4. Weekly study schedule
5. Milestones and checkpoints
6. Assessment methods to track progress
7. Tips for maintaining motivation"""

        result = self.executor.invoke({"input": input_text})
        return self._parse_result(result)

    def _parse_result(self, result: Dict) -> Dict[str, Any]:
        """Parse agent result into structured format"""
        return {
            "raw_output": result.get("output", ""),
            "learning_path_created": True,
            "agent": "learning_path"
        }
