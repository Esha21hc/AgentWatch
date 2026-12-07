
import mysql.connector

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="ROOT",
        database="agentwatch_db"
    )

    if connection.is_connected():
        print("Successfully connected to AgentWatch database!")

        cursor = connection.cursor()
        cursor.execute("SHOW TABLES")

        print("\nTables in AgentWatch database:")

        for table in cursor.fetchall():
            print(table[0])

        cursor.close()
        connection.close()

except mysql.connector.Error as error:
    print("Database connection failed:", error)

