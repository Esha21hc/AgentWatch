# AgentWatch – AI Agent Performance & Trust Monitor

An AI-powered monitoring dashboard designed to evaluate, track, and interpret the performance, reliability, and trustworthiness of AI agents.

## Project Overview

AgentWatch is a Python-based application that monitors multiple AI agents, records task execution details, calculates reliability scores, and presents performance insights through an interactive Streamlit dashboard.

The project combines AI, data analytics, database management, and visualization to demonstrate how AI agent performance can be monitored systematically.

## Key Features

- **Multi-Agent Monitoring:** Tracks the performance of five AI agents.
- **Performance Evaluation:** Measures task completion, failures, accuracy, and response time.
- **Trust Score Calculation:** Calculates project-defined trust scores using performance indicators.
- **Reliability Classification:** Categorizes agents into High, Moderate, and Low Reliability.
- **Task Logging:** Records task descriptions, execution times, statuses, and errors in MySQL.
- **AI-Powered Insights:** Uses a locally hosted Ollama model to interpret performance reports.
- **Interactive Dashboard:** Presents monitoring results through Streamlit and Plotly visualizations.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| AI Model Runtime | Ollama |
| Language Model | Qwen3:4B |
| Database | MySQL |
| Dashboard | Streamlit |
| Data Processing | Pandas |
| Visualization | Plotly |
| Version Control | Git and GitHub |

## Monitored AI Agents

1. Research Agent
2. Customer Support Agent
3. Data Analyst Agent
4. Recruitment Agent
5. Finance Agent

## Trust Score Methodology

AgentWatch uses a project-defined weighted formula:

**Trust Score = (Success Rate × 0.50) + (Accuracy × 0.30) + (Response Time Score × 0.20)**

Response Time Score is calculated using a target response time of 5 seconds:

**Response Time Score = min(5 / Average Response Time × 100, 100)**

Reliability classification:

- High Reliability: 90 and above
- Moderate Reliability: 75–89.99
- Low Reliability: Below 75

These weights, response-time target, and thresholds are design choices for this project, not an industry-standard trust framework.

## Dashboard Screenshots

### 1. Overview
![AgentWatch Overview](screenshots/overview.png)

### 2. Trust Monitoring
![Trust Monitoring](screenshots/trust_monitoring.png)

### 3. Agent Performance
![Agent Performance](screenshots/agent_performance.png)

### 4. Task Logs
![Task Logs](screenshots/task_logs.png)

### 5. AI Insights
![AI Insights](screenshots/ai_insights.png)

## Project Structure

```text
AgentWatch/
├── app.py
├── research_agent.py
├── data_analysis_agent.py
├── task_logger.py
├── performance_evaluator.py
├── test_connection.py
├── requirements.txt
├── README.md
├── .gitignore
└── screenshots/
```

## Installation and Setup

### Prerequisites

- Python installed
- MySQL Server and MySQL Workbench
- Ollama installed
- Git installed

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AgentWatch
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project directory:

```env
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=YOUR_MYSQL_PASSWORD
MYSQL_DATABASE=agentwatch_db
```

Never upload your `.env` file or database credentials to GitHub.

### 5. Configure MySQL

Create the `agentwatch_db` database and configure the required project tables before running the application.

### 6. Configure Ollama

Install Ollama and download the required model:

```bash
ollama pull qwen3:4b
```

Ensure Ollama is running locally.

### 7. Run the dashboard

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

`http://localhost:8501`

## Project Scope and Limitations

- This is a portfolio and demonstration project.
- The agent performance dataset includes synthetic demonstration data.
- Trust scores are calculated using the project's own weighted methodology.
- AI-generated interpretations depend on the local language model's output.
- The application is designed for local execution and is not a production monitoring platform.

## Future Enhancements

- Real-time monitoring of deployed AI agents.
- Advanced anomaly and failure detection.
- Historical performance comparisons.
- More detailed agent evaluation metrics.
- Enhanced AI-driven recommendations.

## Author

**Esha H Chhangani**

BBA (Hons) Business Analytics | PES University

Interested in Business Analytics, AI, Data Analytics, and Intelligent Automation.
