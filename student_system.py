import mysql.connector
import matplotlib.pyplot as plt

print("PROGRAM STARTED")

# ===== DATABASE CONNECTION =====
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="nishapugal9788",
        database="student_db"
    )
    print("✅ Database Connected Successfully\n")
except mysql.connector.Error as err:
    print("❌ Database Connection Failed:", err)
    exit()

cursor = conn.cursor()


# ===== GRADE FUNCTION =====
def calculate_grade(percentage):
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    else:
        return "Fail"


# ===== ADD STUDENT =====
def add_student():
    try:
        id = int(input("Enter ID: "))
        name = input("Enter Name: ")
        dept = input("Enter Department: ")

        python = int(input("Enter Python Marks: "))
        java = int(input("Enter Java Marks: "))
        dbms = int(input("Enter DBMS Marks: "))
        maths = int(input("Enter Maths Marks: "))

        total = python + java + dbms + maths
        percentage = total / 4
        grade = calculate_grade(percentage)

        query = """INSERT INTO student 
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""

        values = (id, name, dept, python, java, dbms, maths, total, percentage, grade)

        cursor.execute(query, values)
        conn.commit()

        print("✅ Student Added Successfully\n")

    except Exception as e:
        print("❌ Error:", e)


# ===== VIEW STUDENTS =====
def view_students():
    cursor.execute("SELECT * FROM student ORDER BY percentage DESC")
    rows = cursor.fetchall()

    if not rows:
        print("No student records found.\n")
        return

    print("\n--- Student List (Rank Wise) ---")
    rank = 1
    for row in rows:
        print(f"""Rank {rank} | ID:{row[0]} | Name:{row[1]} | Dept:{row[2]}
Total:{row[7]} | Percentage:{round(row[8],2)} | Grade:{row[9]}\n""")
        rank += 1


# ===== HORIZONTAL BAR CHART =====
def show_horizontal_chart():
    cursor.execute("SELECT name, percentage FROM student ORDER BY percentage DESC")
    data = cursor.fetchall()

    if not data:
        print("No student data available.\n")
        return

    names = [row[0] for row in data]
    percentages = [float(row[1]) for row in data]

    plt.figure()
    bars = plt.barh(names, percentages)

    plt.xlabel("Percentage")
    plt.title("Student Performance (Horizontal Chart)")

    for bar in bars:
        width = bar.get_width()
        plt.text(width, bar.get_y() + bar.get_height()/2,
                 f'{round(width,1)}%',
                 va='center')

    plt.tight_layout()
    plt.show()


# ===== PIE CHART (GRADE DISTRIBUTION) =====
def show_pie_chart():
    cursor.execute("SELECT grade, COUNT(*) FROM student GROUP BY grade")
    data = cursor.fetchall()

    if not data:
        print("No student data available.\n")
        return

    grades = [row[0] for row in data]
    counts = [row[1] for row in data]

    plt.figure()
    plt.pie(counts, labels=grades, autopct='%1.1f%%')
    plt.title("Grade Distribution")
    plt.tight_layout()
    plt.show()


# ===== MAIN MENU =====
while True:
    print("====== Advanced Student Performance System ======")
    print("1. Add Student")
    print("2. View Students (Rank Wise)")
    print("3. Show Horizontal Chart")
    print("4. Show Grade Pie Chart")
    print("5. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        add_student()
    elif choice == "2":
        view_students()
    elif choice == "3":
        show_horizontal_chart()
    elif choice == "4":
        show_pie_chart()
    elif choice == "5":
        print("Exiting...")
        break
    else:
        print("Invalid Choice\n")

conn.close()