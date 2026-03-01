import mysql.connector

print("Starting test...")

try:
    conn = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="nishapugal9788",
        database="student_db",
        connection_timeout=5
    )
    print("✅ Connected successfully!")
    conn.close()

except Exception as e:
    print("❌ Error is:", e)

print("Test finished.")