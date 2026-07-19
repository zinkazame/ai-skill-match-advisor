"""Gap Analyzer Agent - Identifies and prioritizes skill gaps"""

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage
from core.llm_config import get_analytical_llm
from core.tools import gap_analyzer_tool
from typing import Dict, Any, List


GAP_ANALYZER_PROMPT = """You are an expert Skill Gap Analyzer Agent specializing in:
1. Identifying gaps between current skills and job requirements
2. Prioritizing skills based on impact and learnability
3. Understanding skill relationships and dependencies
4. Estimating time and effort to close skill gaps
5. Considering market demand for skills

When analyzing gaps:
- Identify critical vs nice-to-have skills
- Consider skill transferability and foundations
- Estimate learning curves for different skills
- Factor in industry trends and future relevance
- Provide actionable prioritization

Always give specific, actionable recommendations."""


class GapAnalyzerAgent:
    """Agent for analyzing skill gaps"""

    def __init__(self):
        self.llm = get_analytical_llm()
        self.tools = [gap_analyzer_tool]
        self.prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=GAP_ANALYZER_PROMPT),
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

    def analyze_gaps(
        self,
        current_skills: List[str],
        target_job: str,
        required_skills: List[str]
    ) -> Dict[str, Any]:
        """Analyze skill gaps for target job"""

        input_text = f"""Analyze the skill gap for this career transition:

CURRENT SKILLS:
{', '.join(current_skills)}

TARGET JOB:
{target_job}

REQUIRED SKILLS FOR TARGET:
{', '.join(required_skills)}

Please provide:
1. Complete gap analysis with match percentage
2. Critical missing skills (must-have)
3. Nice-to-have missing skills
4. Skills that transfer well
5. Priority ranking of skills to learn
6. Estimated timeline to close critical gaps
7. Quick wins (skills that can be learned fast)"""

        result = self.executor.invoke({"input": input_text})
        return self._parse_result(result)

    def _parse_result(self, result: Dict) -> Dict[str, Any]:
        """Parse agent result into structured format"""
        return {
            "raw_output": result.get("output", ""),
            "gaps_identified": True,
            "agent": "gap_analyzer"
        }
