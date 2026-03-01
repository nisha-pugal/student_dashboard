print("Program started")

import mysql.connector

print("Import done")

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="nishapugal9788",
        database="student_db"
    )

    print("Connected successfully!")

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student")

    rows = cursor.fetchall()

    print("Data:")
    for row in rows:
        print(row)

    conn.close()
    print("Program finished")

except mysql.connector.Error as err:
    print("Error:", err)