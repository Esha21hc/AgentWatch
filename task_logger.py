
import os
import mysql.connector
from datetime import datetime
from dotenv import load_dotenv

# Load private database credentials from .env
load_dotenv()


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE", "agentwatch_db")
    )


def log_task(agent_name, task_description, execution_time, status, error_details=None):

    connection = None
    cursor = None

    try:
        if not os.getenv("MYSQL_PASSWORD"):
            raise ValueError("MYSQL_PASSWORD is missing from the .env file.")

        connection = get_connection()
        cursor = connection.cursor()

        query = """
        CREATE TABLE IF NOT EXISTS task_logs (
            Task_ID INT AUTO_INCREMENT PRIMARY KEY,
            Agent_Name VARCHAR(100),
            Task_Description TEXT,
            Execution_Time FLOAT,
            Status VARCHAR(20),
            Error_Details TEXT,
            Timestamp DATETIME
        )
        """

        cursor.execute(query)

        insert_query = """
        INSERT INTO task_logs
        (Agent_Name, Task_Description, Execution_Time,
         Status, Error_Details, Timestamp)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            agent_name,
            task_description,
            execution_time,
            status,
            error_details,
            datetime.now()
        )

        cursor.execute(insert_query, values)
        connection.commit()

        print("Task successfully recorded!")
        print("Task ID:", cursor.lastrowid)

    except Exception as error:
        print("Database logging error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":

    log_task(
        agent_name="Research Agent",
        task_description="Test task logging system",
        execution_time=5.2,
        status="Success"
    )
