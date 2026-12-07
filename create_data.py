
import pandas as pd

data = {
    "Agent_ID": ["A001", "A002", "A003", "A004", "A005"],
    "Agent_Name": [
        "Research Agent",
        "Customer Support Agent",
        "Data Analyst Agent",
        "Recruitment Agent",
        "Finance Agent"
    ],
    "Tasks_Completed": [95, 88, 92, 76, 90],
    "Tasks_Failed": [5, 12, 8, 24, 10],
    "Avg_Response_Time": [2.1, 3.5, 2.8, 4.2, 2.5],
    "Accuracy": [94, 89, 92, 78, 91],
    "Trust_Score": [95, 87, 91, 75, 90]
}

df = pd.DataFrame(data)

df["Success_Rate"] = (
    df["Tasks_Completed"] /
    (df["Tasks_Completed"] + df["Tasks_Failed"])
) * 100

df.to_csv("agent_data.csv", index=False)

print("AgentWatch dataset created successfully!")
print(df)
