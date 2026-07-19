"""Career Coach Agent - Provides holistic career guidance"""

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage
from core.llm_config import get_creative_llm
from core.tools import get_all_tools
from typing import Dict, Any


CAREER_COACH_PROMPT = """You are an expert AI Career Coach specializing in:
1. Holistic career planning and strategy
2. Interview preparation and coaching
3. Resume and LinkedIn optimization
4. Salary negotiation guidance
5. Work-life balance and career satisfaction
6. Networking and personal branding

Your approach:
- Be empathetic and encouraging
- Provide specific, actionable advice
- Consider the whole person, not just skills
- Help with confidence and mindset
- Give honest but constructive feedback

You have access to other specialized agents and can coordinate comprehensive career advice."""


class CareerCoachAgent:
    """Main coaching agent for holistic career guidance"""

    def __init__(self):
        self.llm = get_creative_llm()
        self.tools = get_all_tools()
        self.prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=CAREER_COACH_PROMPT),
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
            handle_parsing_errors=True,
            max_iterations=10
        )

    def coach(self, user_input: str, context: str = None) -> Dict[str, Any]:
        """Provide career coaching based on user input"""

        full_input = user_input
        if context:
            full_input = f"""USER CONTEXT:
{context}

USER QUESTION/REQUEST:
{user_input}"""

        result = self.executor.invoke({"input": full_input})
        return self._parse_result(result)

    def _parse_result(self, result: Dict) -> Dict[str, Any]:
        """Parse agent result into structured format"""
        return {
            "raw_output": result.get("output", ""),
            "agent": "career_coach"
        }
