
import ollama
import time
from task_logger import log_task


def record_task(agent_name, task_description, execution_time, status, error_details=None):
    """Record the task without allowing a logging error to hide the agent result."""
    try:
        log_task(
            agent_name=agent_name,
            task_description=task_description,
            execution_time=execution_time,
            status=status,
            error_details=error_details
        )
    except Exception as logging_error:
        print("\nDatabase Logging Error:", logging_error)


def research_agent(question):

    print("\nResearch Agent is working...")

    start_time = time.time()

    try:
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Research question cannot be empty.")

        response = ollama.chat(
            model="qwen3:4b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional research assistant. "
                        "Give clear, factual and structured answers. "
                        "Do not include internal reasoning or thinking. "
                        "Provide only the final answer."
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ],
            options={"num_predict": 500}
        )

        raw_answer = response.get("message", {}).get("content", "")

        if not isinstance(raw_answer, str):
            raise ValueError("AI returned an invalid response format.")

        # Remove Qwen3 internal reasoning and retain only its final answer.
        lower_answer = raw_answer.lower()

        if "<think>" in lower_answer:
            closing_position = lower_answer.rfind("</think>")

            if closing_position == -1:
                raise ValueError(
                    "AI returned incomplete reasoning without a final answer."
                )

            raw_answer = raw_answer[closing_position + len("</think>"):]

        elif "</think>" in lower_answer:
            raw_answer = raw_answer.rsplit("</think>", 1)[-1]

        answer = raw_answer.strip()

        # Reject empty or reasoning-only responses.
        if not answer:
            raise ValueError(
                "AI did not generate a usable final answer."
            )

        if "<think>" in answer.lower() or "</think>" in answer.lower():
            raise ValueError(
                "AI response contains unfinished reasoning."
            )

        execution_time = round(time.time() - start_time, 2)

        print("\n--- RESEARCH AGENT REPORT ---")
        print(answer)

        print("\nExecution Time:", execution_time, "seconds")

        record_task(
            agent_name="Research Agent",
            task_description=question,
            execution_time=execution_time,
            status="Success"
        )

        print("\nTask Status: Success")

        return answer, execution_time

    except Exception as error:

        execution_time = round(time.time() - start_time, 2)

        print("\nAgent Error:", error)
        print("\nTask Status: Failed")

        record_task(
            agent_name="Research Agent",
            task_description=question,
            execution_time=execution_time,
            status="Failed",
            error_details=str(error)
        )

        return None, execution_time


if __name__ == "__main__":

    question = input("Enter your research question: ")

    research_agent(question)
