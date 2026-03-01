from flask import Flask, request, redirect, session, send_file
import mysql.connector
import io
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter

app = Flask(__name__)
app.secret_key = "super_secret"

# ================= DATABASE =================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="nishapugal9788",
    database="student_db"
)
cursor = db.cursor(dictionary=True)

# ================= CALCULATION =================
def calculate_fields(python, java, dbms, maths):
    total = python + java + dbms + maths
    percentage = round(total / 4, 2)

    if percentage >= 90:
        grade = "A+"
    elif percentage >= 75:
        grade = "A"
    elif percentage >= 60:
        grade = "B"
    elif percentage >= 50:
        grade = "C"
    else:
        grade = "D"

    result = "PASS" if percentage >= 50 else "FAIL"
    return total, percentage, grade, result

# ================= HOME =================
@app.route("/")
def home():
    return """
    <script src="https://cdn.tailwindcss.com"></script>
    <body class="bg-gradient-to-br from-indigo-300 via-purple-300 to-pink-300 min-h-screen flex items-center justify-center">
    <div class="bg-white p-12 rounded-3xl shadow-2xl text-center space-y-6">
        <h1 class="text-3xl font-bold">🎓 Student Management</h1>
        <a href="/user_login" class="block bg-indigo-600 text-white px-8 py-3 rounded-xl">USER DASHBOARD</a>
        <a href="/admin_login" class="block bg-purple-600 text-white px-8 py-3 rounded-xl">ADMIN DASHBOARD</a>
    </div>
    </body>
    """

# ================= USER LOGIN =================
@app.route("/user_login", methods=["GET","POST"])
def user_login():
    if request.method == "POST":
        rollno = request.form["rollno"]
        name = request.form["name"]

        cursor.execute("SELECT * FROM student WHERE rollno=%s AND name=%s",(rollno,name))
        student = cursor.fetchone()

        if student:
            session["student_roll"] = student["rollno"]
            return redirect("/user_dashboard")
        else:
            return "Invalid Login"

    return """
    <script src="https://cdn.tailwindcss.com"></script>
    <body class="bg-indigo-200 min-h-screen flex items-center justify-center">
    <div class="bg-white p-10 rounded-3xl shadow-xl w-96 text-center">
        <h2 class="text-xl font-bold mb-4">User Login</h2>
        <form method="POST" class="space-y-4">
            <input name="rollno" placeholder="Roll No" class="w-full p-3 border rounded-xl">
            <input name="name" placeholder="Name" class="w-full p-3 border rounded-xl">
            <button class="w-full bg-indigo-600 text-white py-3 rounded-xl">Login</button>
        </form>
    </div>
    </body>
    """

# ================= USER DASHBOARD =================
@app.route("/user_dashboard")
def user_dashboard():
    if "student_roll" not in session:
        return redirect("/")

    rollno = session["student_roll"]
    cursor.execute("SELECT * FROM student WHERE rollno=%s", (rollno,))
    student = cursor.fetchone()

    return f"""
    <script src="https://cdn.tailwindcss.com"></script>
    <body class="bg-blue-100 min-h-screen flex items-center justify-center">
    <div class="bg-white p-10 rounded-3xl shadow-2xl w-[500px] space-y-4">
        <h2 class="text-2xl font-bold text-center text-indigo-600">Student Dashboard</h2>

        <p><b>Roll No:</b> {student['rollno']}</p>
        <p><b>Name:</b> {student['name']}</p>
        <p><b>Department:</b> {student['department']}</p>
        <p><b>Total:</b> {student['total']}</p>
        <p><b>Percentage:</b> {student['percentage']}%</p>
        <p><b>Grade:</b> {student['grade']}</p>
        <p><b>Result:</b> {student['result']}</p>
        <p><b>Attendance:</b> {student['attendance']}%</p>

        <div class="w-full bg-gray-200 rounded-full h-3">
            <div class="bg-green-500 h-3 rounded-full" style="width:{student['attendance']}%"></div>
        </div>

        <a href="/logout" class="block bg-red-500 text-white text-center py-2 rounded-xl">Logout</a>
    </div>
    </body>
    """

# ================= ADMIN LOGIN =================
@app.route("/admin_login", methods=["GET","POST"])
def admin_login():
    if request.form.get("username")=="admin" and request.form.get("password")=="admin":
        session["admin"]=True
        return redirect("/admin_dashboard")

    return """
    <script src="https://cdn.tailwindcss.com"></script>
    <body class="bg-purple-200 min-h-screen flex items-center justify-center">
    <div class="bg-white p-10 rounded-3xl shadow-xl w-96 text-center">
        <h2 class="text-xl font-bold mb-4">Admin Login</h2>
        <form method="POST" class="space-y-4">
            <input name="username" placeholder="Username" class="w-full p-3 border rounded-xl">
            <input type="password" name="password" placeholder="Password" class="w-full p-3 border rounded-xl">
            <button class="w-full bg-purple-600 text-white py-3 rounded-xl">Login</button>
        </form>
    </div>
    </body>
    """

# ================= ADMIN DASHBOARD =================
@app.route("/admin_dashboard")
def admin_dashboard():
    if "admin" not in session:
        return redirect("/")

    cursor.execute("SELECT * FROM student ORDER BY percentage DESC")
    students = cursor.fetchall()

    rows=""
    rank=1
    for s in students:
        rows+=f"""
        <tr class="border-b">
        <td>{rank}</td>
        <td>{s['rollno']}</td>
        <td>{s['name']}</td>
        <td>{s['percentage']}%</td>
        <td>
        <a href="/edit/{s['id']}" class="text-blue-500">Edit</a> |
        <a href="/delete/{s['id']}" class="text-red-500">Delete</a>
        </td>
        </tr>
        """
        rank+=1

    return f"""
    <script src="https://cdn.tailwindcss.com"></script>
    <body class="bg-gray-100 p-10">
    <div class="bg-white p-10 rounded-3xl shadow-2xl">
        <div class="flex justify-between mb-4">
            <h2 class="text-2xl font-bold">Admin Dashboard</h2>
            <button onclick="toggleDark()" 
class="bg-black text-black px-4 py-2 rounded-xl ml-4">
🌙 Dark Mode
</button>
            <div class="space-x-4">
                <a href="/add_student" class="bg-green-500 text-white px-4 py-2 rounded-xl">Add</a>
                <a href="/analysis" class="bg-purple-500 text-white px-4 py-2 rounded-xl">Analysis</a>
                <a href="/export_pdf" class="bg-indigo-500 text-white px-4 py-2 rounded-xl">PDF</a>
                <a href="/logout" class="bg-red-500 text-white px-4 py-2 rounded-xl">Logout</a>
            </div>
        </div>
        <input type="text" id="searchInput"
placeholder="Search student..."
class="border p-2 rounded-xl mb-4 w-64"
onkeyup="searchStudent()">
        <table class="w-full text-center">
        <div class="mt-4 space-x-4">
<button onclick="prevPage()" 
class="bg-gray-500 text-white px-4 py-2 rounded-xl">
Prev
</button>

<button onclick="nextPage()" 
class="bg-gray-500 text-white px-4 py-2 rounded-xl">
Next
</button>
</div>
        <tr class="bg-indigo-500 text-white">
        <th>Rank</th><th>Roll No</th><th>Name</th><th>Percentage</th><th>Action</th>
        </tr>
        {rows}
        </table>
    </div>
   <script>
function searchStudent() {{
  let input = document.getElementById("searchInput").value.toLowerCase();
  let rows = document.querySelectorAll("table tr");

  rows.forEach((row, index) => {{
    if(index === 0) return;

    row.style.display =
      row.innerText.toLowerCase().includes(input)
      ? ""
      : "none";
  }});
}}
</script>
<script>
let rows = document.querySelectorAll("table tr");
let rowsPerPage = 5;
let currentPage = 1;

function showPage(page) {{
  rows.forEach((row, index) => {{
    if(index === 0) return; // skip header

    row.style.display =
      (index > (page-1)*rowsPerPage &&
       index <= page*rowsPerPage)
      ? ""
      : "none";
  }});
}}

function nextPage() {{
  if(currentPage*rowsPerPage < rows.length-1) {{
    currentPage++;
    showPage(currentPage);
  }}
}}

function prevPage() {{
  if(currentPage > 1) {{
    currentPage--;
    showPage(currentPage);
  }}
}}

showPage(1);
</script>
<script>
function toggleDark() {{
  document.body.classList.toggle("bg-gray-900");
  document.body.classList.toggle("text-black");
}}
</script>
    </body>
    """
# ================= EDIT STUDENT =================
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):
    if "admin" not in session:
        return redirect("/")

    cursor.execute("SELECT * FROM student WHERE id=%s", (id,))
    student = cursor.fetchone()

    # If student not found
    if not student:
        return "<h2>Student Not Found</h2>"

    if request.method == "POST":
        rollno = request.form["rollno"]
        name = request.form["name"]
        department = request.form["department"]
        python = int(request.form["python"])
        java = int(request.form["java"])
        dbms = int(request.form["dbms"])
        maths = int(request.form["maths"])
        attendance = int(request.form["attendance"])

        total, percentage, grade, result = calculate_fields(
            python, java, dbms, maths
        )

        cursor.execute("""
            UPDATE student SET 
            rollno=%s,
            name=%s,
            department=%s,
            python=%s,
            java=%s,
            dbms=%s,
            maths=%s,
            total=%s,
            percentage=%s,
            grade=%s,
            result=%s,
            attendance=%s
            WHERE id=%s
        """, (
            rollno, name, department,
            python, java, dbms, maths,
            total, percentage, grade, result,
            attendance, id
        ))

        db.commit()
        return redirect("/admin_dashboard")

    return f"""
    <script src="https://cdn.tailwindcss.com"></script>
    <body class="bg-yellow-100 min-h-screen flex items-center justify-center">
    <div class="bg-white p-10 rounded-3xl shadow-xl w-[500px]">
        <h2 class="text-2xl font-bold text-center mb-6">Edit Student</h2>

        <form method="POST" class="space-y-3">
            <input name="rollno" value="{student.get('rollno','')}" class="w-full p-3 border rounded-xl" required>
            <input name="name" value="{student.get('name','')}" class="w-full p-3 border rounded-xl" required>
            <input name="department" value="{student.get('department','')}" class="w-full p-3 border rounded-xl" required>

            <input type="number" name="python" value="{student.get('python',0)}" class="w-full p-3 border rounded-xl" required>
            <input type="number" name="java" value="{student.get('java',0)}" class="w-full p-3 border rounded-xl" required>
            <input type="number" name="dbms" value="{student.get('dbms',0)}" class="w-full p-3 border rounded-xl" required>
            <input type="number" name="maths" value="{student.get('maths',0)}" class="w-full p-3 border rounded-xl" required>

            <input type="number" name="attendance" value="{student.get('attendance',0)}" class="w-full p-3 border rounded-xl" required>

            <button class="w-full bg-yellow-500 text-white py-3 rounded-xl">
                Update Student
            </button>
        </form>
    </div>
    </body>
    """
# ================= ADD STUDENT =================
@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if "admin" not in session:
        return redirect("/")

    if request.method == "POST":
        rollno = request.form["rollno"]
        name = request.form["name"]
        department = request.form["department"]
        python = int(request.form["python"])
        java = int(request.form["java"])
        dbms = int(request.form["dbms"])
        maths = int(request.form["maths"])
        attendance = int(request.form["attendance"])

        total, percentage, grade, result = calculate_fields(python, java, dbms, maths)

        cursor.execute("""
        INSERT INTO student 
        (rollno, name, department, python, java, dbms, maths, total, percentage, grade, result, attendance)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (rollno, name, department, python, java, dbms, maths,
              total, percentage, grade, result, attendance))

        db.commit()
        return redirect("/admin_dashboard")

    return """
    <script src="https://cdn.tailwindcss.com"></script>
    <body class="bg-green-100 min-h-screen flex items-center justify-center">
    <div class="bg-white p-10 rounded-3xl shadow-xl w-[500px]">
        <h2 class="text-2xl font-bold text-center mb-6">Add Student</h2>

        <form method="POST" class="space-y-3">
            <input name="rollno" placeholder="Roll No" class="w-full p-3 border rounded-xl" required>
            <input name="name" placeholder="Name" class="w-full p-3 border rounded-xl" required>
            <input name="department" placeholder="Department" class="w-full p-3 border rounded-xl" required>

            <input type="number" name="python" placeholder="Python Mark" class="w-full p-3 border rounded-xl" required>
            <input type="number" name="java" placeholder="Java Mark" class="w-full p-3 border rounded-xl" required>
            <input type="number" name="dbms" placeholder="DBMS Mark" class="w-full p-3 border rounded-xl" required>
            <input type="number" name="maths" placeholder="Maths Mark" class="w-full p-3 border rounded-xl" required>

            <input type="number" name="attendance" placeholder="Attendance %" class="w-full p-3 border rounded-xl" required>

            <button class="w-full bg-green-600 text-white py-3 rounded-xl">
                Add Student
            </button>
        </form>
    </div>
    </body>
    """
# ================= DELETE =================
@app.route("/delete/<int:id>")
def delete(id):
    cursor.execute("DELETE FROM student WHERE id=%s",(id,))
    db.commit()
    return redirect("/admin_dashboard")

# ================= ANALYSIS =================
@app.route("/analysis")
def analysis():

    # Pass / Fail Count
    cursor.execute("SELECT COUNT(*) c FROM student WHERE result='PASS'")
    pass_count = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) c FROM student WHERE result='FAIL'")
    fail_count = cursor.fetchone()["c"]

    # Total Students
    cursor.execute("SELECT COUNT(*) c FROM student")
    total_students = cursor.fetchone()["c"]

    # Attendance
    cursor.execute("SELECT AVG(attendance) a FROM student")
    avg_attendance = round(cursor.fetchone()["a"] or 0, 2)

    cursor.execute("SELECT COUNT(*) c FROM student WHERE attendance >= 75")
    good_attendance = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) c FROM student WHERE attendance < 75")
    low_attendance = cursor.fetchone()["c"]

    # Subject Averages
    cursor.execute("""
        SELECT AVG(Python) p,
               AVG(Java) j,
               AVG(Dbms) d,
               AVG(Maths) m
        FROM student
    """)
    data = cursor.fetchone()

    avg_python = round(data["p"] or 0, 2)
    avg_java   = round(data["j"] or 0, 2)
    avg_dbms   = round(data["d"] or 0, 2)
    avg_maths  = round(data["m"] or 0, 2)

    # Distribution
    cursor.execute("SELECT COUNT(*) c FROM student WHERE percentage >= 75")
    distinction = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) c FROM student WHERE percentage >= 60 AND percentage < 75")
    first_class = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) c FROM student WHERE percentage >= 50 AND percentage < 60")
    second_class = cursor.fetchone()["c"]

    fail = fail_count

    return f"""
<!DOCTYPE html>
<html>
<head>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>

<body class="bg-gray-100 p-6">

<div class="max-w-4xl mx-auto bg-white p-6 rounded-3xl shadow-xl">
    <h2 class="text-2xl font-bold mb-6 text-center">
        📊 Advanced Result Analysis
    </h2>

    <div class="text-right mb-4">
    <a href="/export_excel"
       class="bg-green-600 text-white px-4 py-2 rounded-lg shadow hover:bg-green-700">
       📥 Export to Excel
    </a>
</div>
    <!-- Stats Cards -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8 text-center">
        <div class="bg-blue-100 p-4 rounded-xl shadow">
            <h4>Total</h4>
            <p class="text-2xl font-bold">{total_students}</p>
        </div>

        <div class="bg-green-100 p-4 rounded-xl shadow">
            <h4>Pass</h4>
            <p class="text-2xl font-bold">{pass_count}</p>
        </div>

        <div class="bg-red-100 p-4 rounded-xl shadow">
            <h4>Fail</h4>
            <p class="text-2xl font-bold">{fail_count}</p>
        </div>

        <div class="bg-yellow-100 p-4 rounded-xl shadow">
            <h4>Avg Attendance</h4>
            <p class="text-2xl font-bold">{avg_attendance}%</p>
        </div>
    </div>

    <!-- Charts -->
    <div class="grid md:grid-cols-2 gap-6">

        <div class="h-48">
            <canvas id="passChart"></canvas>
        </div>

        <div class="h-48">
            <canvas id="attendanceChart"></canvas>
        </div>

        <div class="h-48">
            <canvas id="subjectChart"></canvas>
        </div>

        <div class="h-48">
            <canvas id="distributionChart"></canvas>
        </div>

    </div>

    <div class="text-center mt-8">
        <a href="/admin_dashboard"
           class="text-indigo-600 font-semibold hover:underline">
           🔙 Back
        </a>
    </div>
</div>

<script>

// Pass / Fail
new Chart(document.getElementById('passChart'), {{
    type: 'bar',
    data: {{
        labels: ['Pass','Fail'],
        datasets: [{{
            data: [{pass_count},{fail_count}],
            backgroundColor: ['#22c55e','#ef4444']
        }}]
    }},
    options: {{
        responsive: true,
        maintainAspectRatio: false,
        plugins: {{ legend: {{ display:false }} }}
    }}
}});

// Attendance
new Chart(document.getElementById('attendanceChart'), {{
    type: 'doughnut',
    data: {{
        labels: ['Good','Low'],
        datasets: [{{
            data: [{good_attendance},{low_attendance}]
        }}]
    }},
    options: {{
        responsive: true,
        maintainAspectRatio: false
    }}
}});

// Subject Average
new Chart(document.getElementById('subjectChart'), {{
    type: 'bar',
    data: {{
        labels: ['Python','Java','DBMS','Maths'],
        datasets: [{{
            label: 'Average Marks',
            data: [{avg_python},{avg_java},{avg_dbms},{avg_maths}]
        }}]
    }},
    options: {{
        responsive: true,
        maintainAspectRatio: false
    }}
}});

// Distribution
new Chart(document.getElementById('distributionChart'), {{
    type: 'pie',
    data: {{
        labels: ['Distinction','First Class','Second Class','Fail'],
        datasets: [{{
            data: [{distinction},{first_class},{second_class},{fail}]
        }}]
    }},
    options: {{
        responsive: true,
        maintainAspectRatio: false
    }}
}});

</script>

</body>
</html>
"""

import pandas as pd
from flask import send_file
import io

@app.route("/export_excel")
def export_excel():

    # 📌 Get full student data
    cursor.execute("SELECT * FROM student")
    students = cursor.fetchall()
    df_students = pd.DataFrame(students)

    # 📊 Result Analysis
    cursor.execute("SELECT COUNT(*) c FROM student WHERE result='PASS'")
    pass_count = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) c FROM student WHERE result='FAIL'")
    fail_count = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) c FROM student")
    total_students = cursor.fetchone()["c"]

    cursor.execute("SELECT AVG(attendance) a FROM student")
    avg_attendance = round(cursor.fetchone()["a"] or 0, 2)

    df_analysis = pd.DataFrame({
        "Metric": ["Total Students", "Pass Count", "Fail Count", "Average Attendance"],
        "Value": [total_students, pass_count, fail_count, avg_attendance]
    })

    # 📅 Attendance Report
    cursor.execute("""
        SELECT name, attendance
        FROM student
        ORDER BY attendance DESC
    """)
    attendance_data = cursor.fetchall()
    df_attendance = pd.DataFrame(attendance_data)

    # 📂 Create Excel in memory
    output = io.BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_students.to_excel(writer, index=False, sheet_name='Students Data')
        df_analysis.to_excel(writer, index=False, sheet_name='Result Analysis')
        df_attendance.to_excel(writer, index=False, sheet_name='Attendance Report')

    output.seek(0)

    return send_file(
        output,
        download_name="Student_Report.xlsx",
        as_attachment=True
    )
# ================= PDF EXPORT =================
@app.route("/export_pdf")
def export_pdf():
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements=[]
    styles=getSampleStyleSheet()

    cursor.execute("SELECT * FROM student")
    students=cursor.fetchall()

    for s in students:
        elements.append(Paragraph(f"{s['rollno']} - {s['name']} - {s['percentage']}%", styles["Normal"]))
        elements.append(Spacer(1,12))

    doc.build(elements)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="students.pdf", mimetype="application/pdf")

# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)