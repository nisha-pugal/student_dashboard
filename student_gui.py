import tkinter as tk
from tkinter import messagebox
import mysql.connector
import matplotlib.pyplot as plt
import hashlib

# ===== DATABASE CONNECTION =====
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="nishapugal9788",
        database="student_db"
    )

# ===== PASSWORD HASH FUNCTION =====
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ===== CENTER WINDOW FUNCTION =====
def center_window(win, w, h):
    win.update_idletasks()
    screen_w = win.winfo_screenwidth()
    screen_h = win.winfo_screenheight()
    x = int((screen_w/2) - (w/2))
    y = int((screen_h/2) - (h/2))
    win.geometry(f"{w}x{h}+{x}+{y}")

# ===== MAIN SYSTEM WINDOW =====
def open_main_window():

    root = tk.Toplevel()
    root.title("Student Performance System - Dashboard")
    center_window(root, 420, 550)
    root.resizable(False, False)

    conn = get_connection()
    cursor = conn.cursor()

    # ===== CLEAR FIELDS =====
    def clear_fields():
        entry_id.delete(0, tk.END)
        entry_name.delete(0, tk.END)
        entry_dept.delete(0, tk.END)
        entry_python.delete(0, tk.END)
        entry_java.delete(0, tk.END)
        entry_dbms.delete(0, tk.END)
        entry_maths.delete(0, tk.END)

    # ===== ADD STUDENT =====
    def add_student():
        try:
            if (entry_id.get()=="" or entry_name.get()=="" or
                entry_dept.get()=="" or entry_python.get()=="" or
                entry_java.get()=="" or entry_dbms.get()=="" or
                entry_maths.get()==""):
                messagebox.showerror("Error", "All fields are required")
                return

            sid = int(entry_id.get())
            name = entry_name.get()
            dept = entry_dept.get()
            python = int(entry_python.get())
            java = int(entry_java.get())
            dbms = int(entry_dbms.get())
            maths = int(entry_maths.get())

            total = python + java + dbms + maths
            percentage = total / 4

            if percentage >= 90:
                grade = "A+"
            elif percentage >= 80:
                grade = "A"
            elif percentage >= 70:
                grade = "B"
            elif percentage >= 60:
                grade = "C"
            else:
                grade = "Fail"

            cursor.execute("""
                INSERT INTO student
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (sid, name, dept, python, java,
                  dbms, maths, total, percentage, grade))

            conn.commit()
            messagebox.showinfo("Success", "Student Added Successfully")
            clear_fields()

        except mysql.connector.IntegrityError:
            messagebox.showerror("Error", "Student ID already exists")
        except ValueError:
            messagebox.showerror("Error", "ID & Marks must be numbers only")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ===== DASHBOARD =====
    def show_dashboard():
        cursor.execute("SELECT COUNT(*) FROM student")
        total_students = cursor.fetchone()[0]

        if total_students == 0:
            messagebox.showinfo("Dashboard", "No student data available")
            return

        cursor.execute("SELECT name, percentage FROM student ORDER BY percentage DESC LIMIT 1")
        topper = cursor.fetchone()

        cursor.execute("SELECT AVG(percentage) FROM student")
        avg_percentage = cursor.fetchone()[0]

        dashboard_text = f"""
Total Students : {total_students}

Topper : {topper[0]} ({round(topper[1],2)}%)

Average Percentage : {round(avg_percentage,2)}%
"""
        messagebox.showinfo("Dashboard Stats", dashboard_text)

        # ===== BAR CHART =====
        cursor.execute("SELECT name, percentage FROM student ORDER BY percentage DESC")
        data = cursor.fetchall()

        names = [row[0] for row in data]
        percentages = [float(row[1]) for row in data]

        plt.figure()
        plt.bar(names, percentages)
        plt.xlabel("Student Name")
        plt.ylabel("Percentage")
        plt.title("Student Performance Overview")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    # ===== LOGOUT =====
    def logout():
        conn.close()
        root.destroy()
        login_window.deiconify()

    # ===== CLOSE DB SAFELY =====
    def on_close():
        conn.close()
        root.destroy()
        login_window.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)

    # ===== GUI =====
    tk.Label(root, text="Student Performance System",
             font=("Arial", 14, "bold")).pack(pady=10)

    labels = ["ID", "Name", "Department",
              "Python Marks", "Java Marks",
              "DBMS Marks", "Maths Marks"]

    entries = []

    for label in labels:
        tk.Label(root, text=label).pack()
        entry = tk.Entry(root)
        entry.pack()
        entries.append(entry)

    (entry_id, entry_name, entry_dept,
     entry_python, entry_java,
     entry_dbms, entry_maths) = entries

    tk.Button(root, text="Add Student", command=add_student).pack(pady=8)
    tk.Button(root, text="Show Dashboard", command=show_dashboard).pack(pady=5)
    tk.Button(root, text="Logout", command=logout, bg="red", fg="white").pack(pady=5)

# ===== LOGIN CHECK =====
def check_login():
    username = entry_username.get()
    password = entry_password.get()

    hashed_pass = hash_password(password)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s",
                   (username, hashed_pass))
    user = cursor.fetchone()

    if user:
        open_main_window()
        login_window.withdraw()
    else:
        messagebox.showerror("Login Failed", "Invalid Username or Password")

    conn.close()

# ===== SIGNUP =====
def signup():
    username = entry_username.get()
    password = entry_password.get()

    if username == "" or password == "":
        messagebox.showerror("Error", "Username & Password required")
        return

    hashed_pass = hash_password(password)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (%s,%s)",
                       (username, hashed_pass))
        conn.commit()
        messagebox.showinfo("Success", "Account Created")
    except:
        messagebox.showerror("Error", "Username already exists")

    conn.close()

# ===== LOGIN WINDOW =====
login_window = tk.Tk()
login_window.title("Secure Login System")
center_window(login_window, 320, 260)
login_window.resizable(False, False)

tk.Label(login_window, text="Login / Signup",
         font=("Arial", 14, "bold")).pack(pady=10)

tk.Label(login_window, text="Username").pack()
entry_username = tk.Entry(login_window)
entry_username.pack()

tk.Label(login_window, text="Password").pack()
entry_password = tk.Entry(login_window, show="*")
entry_password.pack()

tk.Button(login_window, text="Login", command=check_login).pack(pady=5)
tk.Button(login_window, text="Signup", command=signup).pack(pady=5)

login_window.mainloop()