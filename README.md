# 🎯 AI Career Advisor — Agentic Solution for Skill-Job Mismatch

An intelligent, multi-agent AI system that helps solve the skill-job mismatch problem through personalized career guidance.

## 🌟 Features

- **🔍 Skill Analysis**: AI-powered extraction and assessment of skills from resumes
- **🎯 Job Matching**: Intelligent matching of skills to job opportunities
- **📊 Gap Analysis**: Identification of skill gaps for target roles
- **📚 Learning Paths**: Personalized learning roadmaps to close skill gaps
- **💬 Career Coaching**: Holistic career guidance and advice

## 🏗️ Architecture

This solution uses a **multi-agent architecture** powered by LangChain and LangGraph:

```
┌─────────────────────────────────────────────────────────────┐
│                     Orchestrator (LangGraph)                 │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │  Skill   │  │   Job    │  │   Gap    │  │ Learning │     │
│  │ Analyzer │  │ Matcher  │  │ Analyzer │  │   Path   │     │
│  │  Agent   │  │  Agent   │  │  Agent   │  │  Agent   │     │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘     │
│                      ┌──────────┐                            │
│                      │  Career  │                            │
│                      │  Coach   │                            │
│                      │  Agent   │                            │
│                      └──────────┘                            │
├─────────────────────────────────────────────────────────────┤
│                    Shared Memory & Tools                     │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- OpenAI API key

### Installation

```bash
git clone <YOUR_REPO_URL>
cd ai-skill-match-advisor

python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# Edit .env with your OPENAI_API_KEY
```

### Running the Application

```bash
# Start the API server
python -m api.main

# In another terminal, start the Streamlit frontend
streamlit run frontend/streamlit_app.py
```

### Using Docker

```bash
docker-compose up --build
```

## 📖 Usage

1. **Upload Your Resume**: Start by uploading your resume for AI analysis
2. **Review Extracted Skills**: See the skills identified from your profile
3. **Set Target Job**: Specify the job role you're targeting
4. **Get Job Matches**: Find jobs that match your skills
5. **View Gap Analysis**: Understand what skills you need to develop
6. **Follow Learning Path**: Get a personalized roadmap to close skill gaps

## 🛠️ API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/chat` | POST | Main chat interface |
| `/analyze-resume` | POST | Analyze uploaded resume |
| `/find-jobs` | POST | Find matching jobs |
| `/learning-path` | POST | Generate learning path |

## 🧠 Agent Details

### Skill Analyzer Agent
Extracts and categorizes skills from resumes, assessing proficiency levels.

### Job Matcher Agent
Matches user skills to job opportunities with fit scores.

### Gap Analyzer Agent
Identifies and prioritizes skill gaps between current state and target roles.

### Learning Path Agent
Creates personalized learning roadmaps with resources and timelines.

### Career Coach Agent
Provides holistic career guidance including interview prep and negotiation tips.

## 🧪 Testing

```bash
pytest tests/
```

## 🤝 Contributing

Contributions are welcome! Please open an issue or pull request.

## 📄 License

MIT License - see LICENSE file for details.
