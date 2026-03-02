# app.py
print("THIS FILE IS EXECUTING")

from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

# ----------------- MySQL Connection -----------------
try:
    db = mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="Aarith@2016",
        database="schooldb1",
        port=3306
    )
    if db.is_connected():
        print("✅ MySQL Connected Successfully")
        cursor = db.cursor(dictionary=True)
except Error as e:
    print("❌ MySQL Connection Error:", e)

# ----------------- TASK 12 - LOGIN -----------------
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        query = "SELECT * FROM users WHERE username=%s AND password=%s"
        cursor.execute(query, (username, password))
        user = cursor.fetchone()

        if user:
            return redirect('/dashboard')
        else:
            return "<h3>Invalid Credentials</h3>"

    return render_template("login.html")

# ----------------- DASHBOARD -----------------
@app.route('/dashboard')
def dashboard():
    return render_template("dashboard.html")

# ----------------- TASK 13 - ADD STUDENT -----------------
@app.route('/add_student', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        course = request.form['course']

        query = "INSERT INTO students (name, age, course) VALUES (%s, %s, %s)"
        cursor.execute(query, (name, age, course))
        db.commit()

        return redirect('/students')

    return render_template("add_student.html")

# ----------------- TASK 14/17/18 - VIEW STUDENTS WITH SEARCH & PAGINATION -----------------
@app.route('/students')
def students():
    search = request.args.get('search', '')
    page = int(request.args.get('page', 1))
    per_page = 5
    offset = (page - 1) * per_page

    # Count total
    if search:
        cursor.execute("SELECT COUNT(*) as total FROM students WHERE name LIKE %s", ('%' + search + '%',))
        total = cursor.fetchone()['total']
        cursor.execute("SELECT * FROM students WHERE name LIKE %s LIMIT %s OFFSET %s", ('%' + search + '%', per_page, offset))
    else:
        cursor.execute("SELECT COUNT(*) as total FROM students")
        total = cursor.fetchone()['total']
        cursor.execute("SELECT * FROM students LIMIT %s OFFSET %s", (per_page, offset))

    students_list = cursor.fetchall()
    total_pages = (total + per_page - 1) // per_page

    return render_template("students.html", students=students_list, search=search, page=page, total_pages=total_pages)

# ----------------- TASK 15 - EDIT STUDENT -----------------
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        course = request.form['course']

        query = "UPDATE students SET name=%s, age=%s, course=%s WHERE id=%s"
        cursor.execute(query, (name, age, course, id))
        db.commit()

        return redirect('/students')

    cursor.execute("SELECT * FROM students WHERE id=%s", (id,))
    student = cursor.fetchone()
    return render_template("edit_student.html", student=student)

# ------------- ---- TASK 16 - DELETE STUDENT -----------------
@app.route('/delete/<int:id>')
def delete_student(id):
    query = "DELETE FROM students WHERE id=%s"
    cursor.execute(query, (id,))
    db.commit()
    return redirect('/students')

# ----------------- TASK 19 - FEEDBACK -----------------
@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        name = request.form['name']
        message = request.form['message']

        query = "INSERT INTO feedback (name, message) VALUES (%s, %s)"
        cursor.execute(query, (name, message))
        db.commit()

        return "<h3>Feedback Submitted Successfully</h3><a href='/dashboard'>Back to Dashboard</a>"

    return render_template("feedback.html")

# ----------------- TASK 20 - CONTACT -----------------
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']

        query = "INSERT INTO contact (name, email, message) VALUES (%s, %s, %s)"
        cursor.execute(query, (name, email, message))
        db.commit()

        return "<h3>Message Sent Successfully</h3><a href='/dashboard'>Back to Dashboard</a>"

    return render_template("contact.html")

# ----------------- RUN SERVER -----------------
if __name__ == "__main__":
    print("Starting Flask Server....")
    app.run(debug=True)