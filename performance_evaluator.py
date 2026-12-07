
import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv

# Load credentials from the private .env file
load_dotenv()

RESPONSE_TIME_TARGET = 5.0


def get_connection():

    if not os.getenv("MYSQL_PASSWORD"):
        raise ValueError("MYSQL_PASSWORD is missing from the .env file.")

    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE", "agentwatch_db")
    )


def evaluate_performance():

    print("\nAGENTWATCH TRUST & PERFORMANCE EVALUATION")
    print("=" * 55)

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query = """
        SELECT
            Agent_ID,
            Agent_Name,
            Tasks_Completed,
            Tasks_Failed,
            Avg_Response_Time,
            Accuracy,
            Trust_Score
        FROM agent_performance
        """

        df = pd.read_sql(query, connection)

        if df.empty:
            raise ValueError("No agent records found.")

        numeric_columns = [
            "Tasks_Completed",
            "Tasks_Failed",
            "Avg_Response_Time",
            "Accuracy",
            "Trust_Score"
        ]

        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors="raise")

        if df[numeric_columns].isnull().any().any():
            raise ValueError("Missing numeric values found.")

        if (df[numeric_columns] < 0).any().any():
            raise ValueError("Negative values found.")

        if (df["Accuracy"] > 100).any():
            raise ValueError("Accuracy cannot exceed 100.")

        if (df["Trust_Score"] > 100).any():
            raise ValueError("Trust score cannot exceed 100.")

        if (df["Avg_Response_Time"] <= 0).any():
            raise ValueError("Response time must be greater than zero.")

        df["Total_Tasks"] = (
            df["Tasks_Completed"] + df["Tasks_Failed"]
        )

        if (df["Total_Tasks"] <= 0).any():
            raise ValueError("An agent has no recorded tasks.")

        df["Success_Rate"] = (
            df["Tasks_Completed"] / df["Total_Tasks"] * 100
        )

        df["Failure_Rate"] = (
            df["Tasks_Failed"] / df["Total_Tasks"] * 100
        )

        df["Response_Time_Score"] = (
            RESPONSE_TIME_TARGET / df["Avg_Response_Time"] * 100
        ).clip(upper=100)

        df["Calculated_Trust_Score"] = (
            df["Success_Rate"] * 0.50
            + df["Accuracy"] * 0.30
            + df["Response_Time_Score"] * 0.20
        ).round(2)

        def classify_trust(score):
            if score >= 90:
                return "High Reliability"
            elif score >= 75:
                return "Moderate Reliability"
            else:
                return "Low Reliability"

        df["Reliability_Level"] = (
            df["Calculated_Trust_Score"].apply(classify_trust)
        )

        print("\nINDIVIDUAL TRUST EVALUATION")
        print("-" * 55)

        columns = [
            "Agent_Name",
            "Success_Rate",
            "Failure_Rate",
            "Accuracy",
            "Avg_Response_Time",
            "Response_Time_Score",
            "Calculated_Trust_Score",
            "Reliability_Level"
        ]

        print(df[columns].round(2).to_string(index=False))

        update_query = """
        UPDATE agent_performance
        SET Calculated_Trust_Score = %s,
            Reliability_Level = %s
        WHERE Agent_ID = %s
        """

        values = [
            (
                float(row["Calculated_Trust_Score"]),
                row["Reliability_Level"],
                row["Agent_ID"]
            )
            for _, row in df.iterrows()
        ]

        cursor.executemany(update_query, values)
        connection.commit()

        print("\nDATABASE UPDATE SUCCESSFUL!")
        print("Updated agent records:", cursor.rowcount)

        best_agent = df.loc[
            df["Calculated_Trust_Score"].idxmax()
        ]

        weakest_agent = df.loc[
            df["Calculated_Trust_Score"].idxmin()
        ]

        print("\nBEST TRUST SCORE:")
        print(
            best_agent["Agent_Name"],
            "-",
            best_agent["Calculated_Trust_Score"]
        )

        print("\nLOWEST TRUST SCORE:")
        print(
            weakest_agent["Agent_Name"],
            "-",
            weakest_agent["Calculated_Trust_Score"]
        )

        print("\nTRUST EVALUATION COMPLETED!")

        return df

    except Exception as error:

        if connection and connection.is_connected():
            connection.rollback()

        print("\nEvaluation Error:", error)
        return None

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    evaluate_performance()
