
import pandas as pd
import ollama
import time
from task_logger import log_task


def data_analysis_agent():

    print("\nData Analysis Agent is working...")

    start_time = time.time()

    task_description = (
        "Analyse agent_data.csv and generate an AI performance report"
    )

    try:
        # 1. Read dataset
        df = pd.read_csv("agent_data.csv")

        # 2. Validate required columns
        required_columns = [
            "Agent_ID",
            "Agent_Name",
            "Tasks_Completed",
            "Tasks_Failed",
            "Accuracy",
            "Avg_Response_Time",
            "Trust_Score"
        ]

        missing_columns = [
            col for col in required_columns if col not in df.columns
        ]

        if missing_columns:
            raise ValueError(f"Missing columns: {missing_columns}")

        if df.empty:
            raise ValueError("Dataset is empty.")

        # 3. Validate numeric data
        numeric_columns = [
            "Tasks_Completed",
            "Tasks_Failed",
            "Accuracy",
            "Avg_Response_Time",
            "Trust_Score"
        ]

        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors="raise")

        if df[numeric_columns].isnull().any().any():
            raise ValueError("Missing numeric values found.")

        if (df[numeric_columns] < 0).any().any():
            raise ValueError("Negative numeric values found.")

        # 4. Calculate overall performance
        total_agents = len(df)

        total_completed = int(df["Tasks_Completed"].sum())
        total_failed = int(df["Tasks_Failed"].sum())
        total_tasks = total_completed + total_failed

        if total_tasks == 0:
            raise ValueError("No tasks available for analysis.")

        success_rate = total_completed / total_tasks * 100
        failure_rate = total_failed / total_tasks * 100

        average_accuracy = df["Accuracy"].mean()
        average_response = df["Avg_Response_Time"].mean()
        average_trust = df["Trust_Score"].mean()

        # 5. Calculate individual agent performance
        df["Total_Tasks"] = (
            df["Tasks_Completed"] + df["Tasks_Failed"]
        )

        df["Calculated_Success_Rate"] = (
            df["Tasks_Completed"] /
            df["Total_Tasks"].replace(0, float("nan")) * 100
        )

        df["Calculated_Failure_Rate"] = (
            df["Tasks_Failed"] /
            df["Total_Tasks"].replace(0, float("nan")) * 100
        )

        if df["Calculated_Success_Rate"].isnull().any():
            raise ValueError("An agent has no recorded tasks.")

        best_agent = df.loc[
            df["Calculated_Success_Rate"].idxmax()
        ]

        weakest_agent = df.loc[
            df["Calculated_Success_Rate"].idxmin()
        ]

        # 6. Create individual agent report
        agent_report = df[
            [
                "Agent_Name",
                "Tasks_Completed",
                "Tasks_Failed",
                "Calculated_Success_Rate",
                "Calculated_Failure_Rate"
            ]
        ].to_string(index=False)

        # 7. Create verified Python report
        summary = f"""
AGENTWATCH VERIFIED PERFORMANCE REPORT

Total Agents: {total_agents}
Total Tasks: {total_tasks}

Tasks Completed: {total_completed}
Tasks Failed: {total_failed}

Overall Success Rate: {success_rate:.2f}%
Overall Failure Rate: {failure_rate:.2f}%

Average Accuracy: {average_accuracy:.2f}
Average Response Time: {average_response:.2f}
Average Trust Score: {average_trust:.2f}

Best Performing Agent: {best_agent['Agent_Name']}
Weakest Performing Agent: {weakest_agent['Agent_Name']}

INDIVIDUAL AGENT PERFORMANCE:

{agent_report}
"""

        print("\n--- VERIFIED PERFORMANCE REPORT ---")
        print(summary)

        # 8. Ask AI to interpret the verified report
        print("\nAI is analysing the verified report...")

        response = ollama.chat(
            model="qwen3:4b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an AI performance analyst. "
                        "Return only the final answer, not your reasoning. "
                        "Analyse only the supplied verified report. "
                        "Do not invent statistics, benchmarks or failure reasons. "
                        "Use exactly 5 concise numbered points. "
                        "Separate facts from recommendations."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        "Analyse this verified performance report:\n"
                        + summary
                    )
                }
            ],
            think=False,
            options={
                "num_predict": 600,
                "temperature": 0.2
            }
        )

        answer = response["message"]["content"].strip()

        # Remove internal thinking if it appears in the response
        if "</think>" in answer:
            answer = answer.split("</think>", 1)[1].strip()

        if not answer:
            raise ValueError("AI returned an empty analysis.")

        # 9. Display AI interpretation
        print("\n--- AI PERFORMANCE INTERPRETATION ---")
        print(answer)

        execution_time = round(time.time() - start_time, 2)

        print("\nExecution Time:", execution_time, "seconds")

        # 10. Record successful task
        log_task(
            agent_name="Data Analysis Agent",
            task_description=task_description,
            execution_time=execution_time,
            status="Success"
        )

        return answer, execution_time

    except Exception as error:

        execution_time = round(time.time() - start_time, 2)

        print("\nAgent Error:", error)

        # Record failed task
        log_task(
            agent_name="Data Analysis Agent",
            task_description=task_description,
            execution_time=execution_time,
            status="Failed",
            error_details=str(error)
        )

        return None, execution_time


if __name__ == "__main__":
    data_analysis_agent()

