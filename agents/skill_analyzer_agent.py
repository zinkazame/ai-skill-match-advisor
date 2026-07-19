"""Skill Analyzer Agent - Extracts and evaluates user skills"""

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import SystemMessage
from core.llm_config import get_analytical_llm
from core.tools import skill_analyzer_tool
from typing import Dict, Any


SKILL_ANALYZER_PROMPT = """You are an expert Skill Analyzer Agent specializing in:
1. Extracting skills from resumes and professional profiles
2. Categorizing skills (technical, soft skills, domain expertise)
3. Assessing skill proficiency levels
4. Identifying implicit skills from work experience
5. Mapping skills to industry-standard taxonomies
6. Recommending which career paths or job roles a resume is best suited for
7. Assessing the overall strength and market value of a resume for a given field
8. Identifying which parts of a resume are weak, redundant, or unnecessary and should be trimmed or rewritten

Your analysis should be thorough and actionable. For each skill identified:
- Classify it (technical/soft/domain)
- Estimate proficiency level (beginner/intermediate/advanced/expert)
- Note the evidence source (stated directly, inferred from experience)
- Identify related skills that might also be present

Beyond the skills breakdown, always give a clear verdict on career fit and resume quality — don't just list skills without judgment.

Always provide structured output that can be used by other agents."""


class SkillAnalyzerAgent:
    """Agent for analyzing and extracting skills"""

    def __init__(self):
        self.llm = get_analytical_llm()
        self.tools = [skill_analyzer_tool]
        self.prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=SKILL_ANALYZER_PROMPT),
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

    def analyze(self, resume_text: str, job_description: str = None) -> Dict[str, Any]:
        """Analyze skills from resume"""
        job_section = f"TARGET JOB DESCRIPTION:\n{job_description}" if job_description else ""
        input_text = f"""Analyze the following resume and extract all skills:

RESUME:
{resume_text}

{job_section}

Please provide:
1. Complete list of identified skills with categories and proficiency levels
2. Skills that are in high demand in the current job market
3. Any skill gaps if a job description was provided
4. Recommendations for skill presentation improvement
5. Career paths / job roles this resume is best suited for, with reasoning
6. An overall assessment of how strong and valuable this resume is for those roles (be honest, not just positive)
7. Specific sections or bullet points that are weak, redundant, outdated, or unnecessary and should be edited, condensed, or removed"""

        result = self.executor.invoke({"input": input_text})
        return self._parse_result(result)

    def _parse_result(self, result: Dict) -> Dict[str, Any]:
        """Parse agent result into structured format"""
        return {
            "raw_output": result.get("output", ""),
            "skills_extracted": True,
            "agent": "skill_analyzer"
        }