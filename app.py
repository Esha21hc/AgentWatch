
import re
import os
import mysql.connector
import pandas as pd
import streamlit as st
import plotly.express as px
import ollama
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AgentWatch | AI Agent Monitor",
    page_icon="🤖",
    layout="wide"
)


# ============================================================
# 2. CUSTOM DESIGN
# ============================================================

st.markdown("""
<style>
    .main {
        background-color: #f7f8fc;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    h1, h2, h3 {
        color: #202b45;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #e6e9f2;
        padding: 18px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #65718a;
    }

    div[data-testid="stMetricValue"] {
        color: #263653;
    }

    .subtitle {
        color: #718096;
        font-size: 15px;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. DATABASE CONNECTION
# ============================================================

def get_connection():

    if not os.getenv("MYSQL_PASSWORD"):
        raise ValueError(
            "MYSQL_PASSWORD is missing from the .env file."
        )

    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE", "agentwatch_db")
    )

# ============================================================
# 4. LOAD AGENT PERFORMANCE DATA
# ============================================================

@st.cache_data(ttl=30)
def load_agent_data():

    connection = get_connection()

    try:

        query = """
            SELECT
                Agent_ID,
                Agent_Name,
                Tasks_Completed,
                Tasks_Failed,
                Avg_Response_Time,
                Accuracy,
                Trust_Score,
                Success_Rate,
                Calculated_Trust_Score,
                Reliability_Level
            FROM agent_performance
        """

        df = pd.read_sql(query, connection)

    finally:
        connection.close()

    if not df.empty:

        df["Total_Tasks"] = (
            df["Tasks_Completed"] + df["Tasks_Failed"]
        )

        df["Success_Rate_Calculated"] = (
            df["Tasks_Completed"] /
            df["Total_Tasks"].replace(0, pd.NA) * 100
        ).fillna(0)

        df["Failure_Rate_Calculated"] = (
            df["Tasks_Failed"] /
            df["Total_Tasks"].replace(0, pd.NA) * 100
        ).fillna(0)

    return df


# ============================================================
# 5. LOAD TASK LOGS
# ============================================================

@st.cache_data(ttl=30)
def load_task_logs():

    connection = get_connection()

    try:

        query = """
            SELECT
                Task_ID,
                Agent_Name,
                Task_Description,
                Execution_Time,
                Status,
                Error_Details,
                Timestamp
            FROM task_logs
            ORDER BY Task_ID DESC
        """

        df = pd.read_sql(query, connection)

    finally:
        connection.close()

    return df


# ============================================================
# 6. GENERATE VERIFIED AI PERFORMANCE REPORT
# ============================================================

def generate_ai_insights(agents):

    if agents.empty:
        raise ValueError("No agent data is available.")

    # Calculate all important statistics using Python.

    total_completed = int(agents["Tasks_Completed"].sum())

    total_failed = int(agents["Tasks_Failed"].sum())

    total_tasks = total_completed + total_failed

    overall_success = (
        total_completed / total_tasks * 100
        if total_tasks else 0
    )

    overall_failure = (
        total_failed / total_tasks * 100
        if total_tasks else 0
    )

    average_response = agents["Avg_Response_Time"].mean()

    average_trust = agents["Calculated_Trust_Score"].mean()

    high_count = int(
        (agents["Reliability_Level"] == "High Reliability").sum()
    )

    moderate_count = int(
        (agents["Reliability_Level"] == "Moderate Reliability").sum()
    )

    low_count = int(
        (agents["Reliability_Level"] == "Low Reliability").sum()
    )

    best = agents.loc[
        agents["Calculated_Trust_Score"].idxmax()
    ]

    weakest = agents.loc[
        agents["Calculated_Trust_Score"].idxmin()
    ]

    highest_failure = agents.loc[
        agents["Failure_Rate_Calculated"].idxmax()
    ]

    slowest = agents.loc[
        agents["Avg_Response_Time"].idxmax()
    ]

    fastest = agents.loc[
        agents["Avg_Response_Time"].idxmin()
    ]

    # Create the report using verified Python calculations.

    verified_report = f"""
### AI Performance Report

1. **Strongest and weakest agents:** {best['Agent_Name']} has the highest calculated trust score ({best['Calculated_Trust_Score']:.1f}), while {weakest['Agent_Name']} has the lowest ({weakest['Calculated_Trust_Score']:.1f}).

2. **Failure and response-time performance:** {highest_failure['Agent_Name']} has the highest failure rate ({highest_failure['Failure_Rate_Calculated']:.1f}%). {slowest['Agent_Name']} has the longest average response time ({slowest['Avg_Response_Time']:.2f} seconds), while {fastest['Agent_Name']} has the shortest ({fastest['Avg_Response_Time']:.2f} seconds).

3. **Reliability classification:** {high_count} agents are classified as High Reliability, {moderate_count} as Moderate Reliability, and {low_count} as Low Reliability.

4. **Recommended improvement:** Prioritize reviewing failed tasks for {weakest['Agent_Name']} and investigate opportunities to improve its response time. Validate proposed improvements against subsequent task results.

5. **Overall performance:** The agents completed {total_completed} of {total_tasks} tasks, achieving an overall success rate of {overall_success:.2f}% and a failure rate of {overall_failure:.2f}%. The average calculated trust score is {average_trust:.2f}.
"""

    # Ask Ollama to polish the report without changing its facts.

    try:

        response = ollama.chat(
            model="qwen3:4b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an AI performance report editor. "
                        "Return only the supplied report. "
                        "Do not show reasoning or introductions. "
                        "Do not change any statistics, agent names, "
                        "or findings. Preserve all five numbered points."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        "Return this report with all facts unchanged:\n\n"
                        + verified_report
                    )
                }
            ],
            think=False,
            options={
                "num_predict": 1200,
                "temperature": 0
            }
        )

        answer = response["message"]["content"].strip()

        # Remove reasoning text if Qwen3 includes it.

        if "</think>" in answer:
            answer = answer.split("</think>", 1)[1].strip()

        # Check whether the model returned all five points.

        numbered_points = re.findall(
            r"(?m)^[1-5]\.\s",
            answer
        )

        if len(numbered_points) == 5:
            return answer

    except Exception:
        pass

    # If AI output is incomplete or unavailable,
    # return the complete Python-generated report.

    return verified_report


# ============================================================
# 7. SIDEBAR NAVIGATION
# ============================================================

st.sidebar.title("AgentWatch")

st.sidebar.markdown(
    "AI Agent Performance, Reliability & Trust Monitor"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Trust Monitoring",
        "Agent Performance",
        "Task Logs",
        "AI Insights"
    ]
)

st.sidebar.divider()

if st.sidebar.button(
    "Refresh Dashboard",
    use_container_width=True
):

    st.cache_data.clear()
    st.rerun()

st.sidebar.caption(
    "Powered by Python, MySQL, Streamlit & Ollama"
)


# ============================================================
# 8. LOAD DATABASE INFORMATION
# ============================================================

try:

    agents = load_agent_data()

    task_logs = load_task_logs()

except Exception as error:

    st.error("Unable to connect to the AgentWatch database.")

    st.write("Please check:")

    st.write("1. MySQL Server is running.")

    st.write("2. Database name is agentwatch_db.")

    st.write("3. Check your MySQL credentials in the .env file.")

    st.write("4. Required database tables exist.")

    st.exception(error)

    st.stop()


if agents.empty:

    st.warning("No agent performance records were found.")

    st.stop()


# ============================================================
# 9. DASHBOARD HEADER
# ============================================================

st.title("AgentWatch")

st.markdown(
    '<p class="subtitle">'
    'AI Agent Performance, Reliability & Trust Monitoring Dashboard'
    '</p>',
    unsafe_allow_html=True
)

st.divider()


# ============================================================
# 10. OVERVIEW PAGE
# ============================================================

if page == "Overview":

    st.header("Dashboard Overview")

    total_agents = len(agents)

    total_completed = agents["Tasks_Completed"].sum()

    total_failed = agents["Tasks_Failed"].sum()

    total_tasks = total_completed + total_failed

    overall_success = (
        total_completed / total_tasks * 100
        if total_tasks else 0
    )

    average_trust = agents["Calculated_Trust_Score"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Agents", total_agents)

    col2.metric("Total Tasks", int(total_tasks))

    col3.metric("Overall Success Rate", f"{overall_success:.2f}%")

    col4.metric("Average Trust Score", f"{average_trust:.2f}")

    st.divider()

    st.subheader("Task Completion Summary")

    completion_data = pd.DataFrame({
        "Task Status": ["Completed", "Failed"],
        "Tasks": [total_completed, total_failed]
    })

    fig = px.pie(
        completion_data,
        names="Task Status",
        values="Tasks",
        hole=0.45,
        title="Completed vs Failed Tasks"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Agent Trust Score Comparison")

    trust_chart = px.bar(
        agents,
        x="Agent_Name",
        y="Calculated_Trust_Score",
        color="Reliability_Level",
        title="Calculated Trust Score by Agent",
        labels={
            "Agent_Name": "AI Agent",
            "Calculated_Trust_Score": "Trust Score"
        }
    )

    st.plotly_chart(
        trust_chart,
        use_container_width=True
    )

    st.subheader("Agent Summary")

    st.dataframe(
        agents,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 11. TRUST MONITORING PAGE
# ============================================================

elif page == "Trust Monitoring":

    st.header("Trust & Reliability Monitoring")

    st.markdown(
        "Monitor calculated trust scores and reliability levels "
        "for each AI agent."
    )

    high_count = (
        agents["Reliability_Level"] == "High Reliability"
    ).sum()

    moderate_count = (
        agents["Reliability_Level"] == "Moderate Reliability"
    ).sum()

    low_count = (
        agents["Reliability_Level"] == "Low Reliability"
    ).sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("High Reliability", int(high_count))

    col2.metric("Moderate Reliability", int(moderate_count))

    col3.metric("Low Reliability", int(low_count))

    st.divider()

    trust_chart = px.bar(
        agents,
        x="Agent_Name",
        y="Calculated_Trust_Score",
        color="Reliability_Level",
        text_auto=".1f",
        title="Trust Score by Agent",
        labels={
            "Agent_Name": "AI Agent",
            "Calculated_Trust_Score": "Calculated Trust Score"
        }
    )

    trust_chart.update_layout(
        yaxis_range=[0, 100]
    )

    st.plotly_chart(
        trust_chart,
        use_container_width=True
    )

    st.subheader("Reliability Classification")

    st.dataframe(
        agents[[
            "Agent_Name",
            "Calculated_Trust_Score",
            "Reliability_Level"
        ]].sort_values(
            "Calculated_Trust_Score",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Trust scores and reliability thresholds are defined "
        "by this project's evaluation formula."
    )


# ============================================================
# 12. AGENT PERFORMANCE PAGE
# ============================================================

elif page == "Agent Performance":

    st.header("Agent Performance Analysis")

    st.markdown(
        "Compare task completion, accuracy, failures and response time."
    )

    st.subheader("Task Completion by Agent")

    completion_chart = px.bar(
        agents,
        x="Agent_Name",
        y=["Tasks_Completed", "Tasks_Failed"],
        barmode="group",
        title="Completed and Failed Tasks",
        labels={
            "Agent_Name": "AI Agent",
            "value": "Number of Tasks",
            "variable": "Task Status"
        }
    )

    st.plotly_chart(
        completion_chart,
        use_container_width=True
    )

    st.subheader("Accuracy Comparison")

    accuracy_chart = px.bar(
        agents,
        x="Agent_Name",
        y="Accuracy",
        color="Agent_Name",
        title="Agent Accuracy",
        labels={
            "Agent_Name": "AI Agent",
            "Accuracy": "Accuracy (%)"
        }
    )

    accuracy_chart.update_layout(
        yaxis_range=[0, 100]
    )

    st.plotly_chart(
        accuracy_chart,
        use_container_width=True
    )

    st.subheader("Average Response Time")

    response_chart = px.bar(
        agents,
        x="Agent_Name",
        y="Avg_Response_Time",
        color="Agent_Name",
        title="Average Response Time by Agent",
        labels={
            "Agent_Name": "AI Agent",
            "Avg_Response_Time": "Response Time (seconds)"
        }
    )

    st.plotly_chart(
        response_chart,
        use_container_width=True
    )

    st.subheader("Detailed Performance Table")

    st.dataframe(
        agents[[
            "Agent_Name",
            "Tasks_Completed",
            "Tasks_Failed",
            "Success_Rate_Calculated",
            "Failure_Rate_Calculated",
            "Accuracy",
            "Avg_Response_Time"
        ]],
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 13. TASK LOGS PAGE
# ============================================================

elif page == "Task Logs":

    st.header("Task Execution Logs")

    st.markdown(
        "View the execution history of tasks performed by AI agents."
    )

    if task_logs.empty:

        st.warning("No task logs are available yet.")

    else:

        total_logged = len(task_logs)

        successful_logs = (
            task_logs["Status"].str.lower() == "success"
        ).sum()

        failed_logs = (
            task_logs["Status"].str.lower() == "failed"
        ).sum()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Logged Tasks", total_logged)

        col2.metric("Successful Logs", int(successful_logs))

        col3.metric("Failed Logs", int(failed_logs))

        st.divider()

        st.subheader("Task Execution History")

        st.dataframe(
            task_logs,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Task Status Distribution")

        status_chart = px.pie(
            task_logs,
            names="Status",
            title="Successful vs Failed Task Logs",
            hole=0.4
        )

        st.plotly_chart(
            status_chart,
            use_container_width=True
        )

        st.subheader("Execution Time by Agent")

        execution_chart = px.bar(
            task_logs,
            x="Agent_Name",
            y="Execution_Time",
            color="Status",
            title="Task Execution Time",
            labels={
                "Agent_Name": "AI Agent",
                "Execution_Time": "Execution Time (seconds)"
            }
        )

        st.plotly_chart(
            execution_chart,
            use_container_width=True
        )


# ============================================================
# 14. AI INSIGHTS PAGE
# ============================================================

elif page == "AI Insights":

    st.header("AI-Powered Performance Insights")

    st.markdown(
        "Generate a performance analysis using your local AI model "
        "and verified database statistics."
    )

    st.info(
        "Local AI model: Ollama qwen3:4b"
    )

    if st.button(
        "Generate AI Performance Insights",
        type="primary"
    ):

        with st.spinner(
            "Generating your AgentWatch performance report..."
        ):

            ai_report = generate_ai_insights(agents)

        st.success(
            "Performance report generated."
        )

        st.markdown(ai_report)


# ============================================================
# 15. FOOTER
# ============================================================

st.divider()

st.caption(
    "AgentWatch | AI Agent Performance, Reliability & Trust Monitor"
)
