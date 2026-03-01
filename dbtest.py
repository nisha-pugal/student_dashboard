import mysql.connector

print("Import Success 🔥")

try:
    db = mysql.connector.connect(
        host="127.0.0.1",   # localhost ku badhil 127.0.0.1 use pannrom
        user="root",
        password="nishapugal9788",
        database="student_db",
        connection_timeout=5   # 👈 very important
    )

    print("DB Connected 🔥")

except Exception as e:
    print("DB Connection Failed ❌")
    print("Error:", e)