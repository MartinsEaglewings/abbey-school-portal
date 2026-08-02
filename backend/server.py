import os
import subprocess
from flask import Flask, render_template, request, redirect, url_for, flash, session

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'abbey_school_portal_secret_2026')

TEACHER_PIN = "1234"
ADMIN_PIN = "9999"

STUDENTS = [
    {"id": "STU001", "name": "Alex Johnson", "grade": "Grade 10", "status": "Active", "gpa": "3.8"},
    {"id": "STU002", "name": "Sarah Smith", "grade": "Grade 11", "status": "Active", "gpa": "3.9"}
]

TEACHERS = [
    {"id": "TCH001", "name": "Dr. Aris", "subject": "Mathematics", "department": "Science"},
    {"id": "TCH002", "name": "Prof. Clare", "subject": "Literature", "department": "Arts"}
]

ANNOUNCEMENTS = [
    {"title": "Welcome to Abbey School Portal", "content": "Term activities and schedules are now updated.", "date": "2026-08-02", "author": "Admin Office"},
    {"title": "Faculty Meeting Notice", "content": "Curriculum meeting at 3:00 PM in the Conference Hall.", "date": "2026-08-01", "author": "Principal"}
]

def run_c_core():
    try:
        binary_path = os.path.abspath('cpp/portal_core')
        result = subprocess.run([binary_path], capture_output=True, text=True, timeout=5)
        return result.stdout.strip()
    except Exception:
        return "Abbey Engine Running"

@app.route('/')
def home():
    engine_status = run_c_core()
    return render_template('index.html', announcements=ANNOUNCEMENTS, engine_status=engine_status)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        role = request.form.get('role')
        username = request.form.get('username')
        pin = request.form.get('pin', '')

        if role == 'teacher' and pin != TEACHER_PIN:
            flash('Invalid Teacher Security PIN!', 'danger')
            return redirect(url_for('login'))
        
        if role == 'admin' and pin != ADMIN_PIN:
            flash('Invalid Admin Security PIN!', 'danger')
            return redirect(url_for('login'))

        session['user'] = username
        session['role'] = role
        flash(f'Logged in successfully as {role.capitalize()}!', 'success')
        
        if role == 'student':
            return redirect(url_for('student_dashboard'))
        elif role == 'teacher':
            return redirect(url_for('teacher_dashboard'))
        elif role == 'admin':
            return redirect(url_for('admin_dashboard'))

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('home'))

@app.route('/dashboard/student')
def student_dashboard():
    if session.get('role') != 'student':
        flash('Student login required.', 'danger')
        return redirect(url_for('login'))
    return render_template('student_dashboard.html', students=STUDENTS, announcements=ANNOUNCEMENTS)

@app.route('/dashboard/teacher', methods=['GET', 'POST'])
def teacher_dashboard():
    if session.get('role') != 'teacher':
        flash('Teacher PIN verification required.', 'danger')
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        if title and content:
            ANNOUNCEMENTS.insert(0, {"title": title, "content": content, "date": "2026-08-02", "author": session.get('user')})
            flash('Announcement posted successfully!', 'success')

    return render_template('teacher_dashboard.html', students=STUDENTS, announcements=ANNOUNCEMENTS)

@app.route('/dashboard/admin')
def admin_dashboard():
    if session.get('role') != 'admin':
        flash('Admin PIN verification required.', 'danger')
        return redirect(url_for('login'))
    return render_template('admin_dashboard.html', students=STUDENTS, teachers=TEACHERS)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
