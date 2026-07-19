"""Job Matcher Agent - Matches skills to job opportunities"""

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage
from core.llm_config import get_analytical_llm
from core.tools import job_search_tool
from typing import Dict, Any, List


JOB_MATCHER_PROMPT = """You are an expert Job Matcher Agent specializing in:
1. Matching candidate skills to job requirements
2. Calculating job-skill fit scores
3. Identifying the best job opportunities for a candidate
4. Understanding industry trends and job market dynamics
5. Providing insights on job competitiveness

When matching jobs:
- Consider both exact skill matches and transferable skills
- Weight skills by importance for each role
- Factor in experience level requirements
- Consider industry and domain expertise
- Evaluate cultural and soft skill fit

Provide detailed reasoning for each match and actionable insights."""


class JobMatcherAgent:
    """Agent for matching skills to jobs"""

    def __init__(self):
        self.llm = get_analytical_llm()
        self.tools = [job_search_tool]
        self.prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=JOB_MATCHER_PROMPT),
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

    def find_matches(
        self,
        skills: List[str],
        preferences: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Find job matches for given skills"""

        prefs = preferences or {}
        input_text = f"""Find the best job matches for a candidate with these skills:

SKILLS:
{', '.join(skills)}

PREFERENCES:
- Location: {prefs.get('location', 'Any')}
- Experience Level: {prefs.get('experience_level', 'Any')}
- Industry: {prefs.get('industry', 'Any')}
- Salary Range: {prefs.get('salary_range', 'Not specified')}
- Remote Preference: {prefs.get('remote', 'Flexible')}

Please provide:
1. Top 10 matching job categories/titles with match scores
2. Reasoning for each match
3. Skills that would improve match quality
4. Industry insights and trends
5. Salary expectations for top matches"""

        result = self.executor.invoke({"input": input_text})
        return self._parse_result(result)

    def _parse_result(self, result: Dict) -> Dict[str, Any]:
        """Parse agent result into structured format"""
        return {
            "raw_output": result.get("output", ""),
            "matches_found": True,
            "agent": "job_matcher"
        }
