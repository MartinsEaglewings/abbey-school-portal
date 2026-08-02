import os
import subprocess
from flask import Flask, render_template, request, redirect, url_for, flash, session

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'abbey_school_auth_key_2026')

# Sample data store
STUDENTS = [
    {"id": "STU001", "name": "Alex Johnson", "grade": "Grade 10", "status": "Active", "gpa": "3.8"},
    {"id": "STU002", "name": "Sarah Smith", "grade": "Grade 11", "status": "Active", "gpa": "3.9"}
]

TEACHERS = [
    {"id": "TCH001", "name": "Dr. Aris", "subject": "Mathematics", "department": "Science"},
    {"id": "TCH002", "name": "Prof. Clare", "subject": "Literature", "department": "Arts"}
]

ANNOUNCEMENTS = [
    {"title": "Mid-Term Examination Schedule", "content": "Exams begin next Monday at 8:00 AM.", "date": "2026-08-02", "author": "Admin Office"}
]

# Helper function to authenticate via C binary executable
def verify_credentials_c(email, password, pin=""):
    try:
        binary_path = os.path.abspath('cpp/auth_core')
        cmd = [binary_path, email, password, pin]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        output = result.stdout.strip()
        
        if output.startswith("AUTH_SUCCESS"):
            parts = output.split(":")
            return {"status": True, "role": parts[1], "name": parts[2]}
        else:
            reason = output.split(":", 1)[1] if ":" in output else "Authentication failed"
            return {"status": False, "reason": reason}
    except Exception as e:
        return {"status": False, "reason": f"C Auth Engine Error: {str(e)}"}

@app.route('/')
def home():
    return render_template('index.html', announcements=ANNOUNCEMENTS)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        pin = request.form.get('pin', '')

        # Pass authentication to C program core
        auth_result = verify_credentials_c(email, password, pin)

        if auth_result['status']:
            session['user'] = auth_result['name']
            session['role'] = auth_result['role']
            flash(f"Welcome back, {auth_result['name']}!", "success")
            
            if auth_result['role'] == 'student':
                return redirect(url_for('student_dashboard'))
            elif auth_result['role'] == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            elif auth_result['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
        else:
            flash(auth_result['reason'], "danger")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('home'))

@app.route('/dashboard/student')
def student_dashboard():
    if session.get('role') != 'student':
        flash('Student access required.', 'danger')
        return redirect(url_for('login'))
    return render_template('student_dashboard.html', students=STUDENTS, announcements=ANNOUNCEMENTS)

@app.route('/dashboard/teacher', methods=['GET', 'POST'])
def teacher_dashboard():
    if session.get('role') != 'teacher':
        flash('Teacher authorization required.', 'danger')
        return redirect(url_for('login'))
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        if title and content:
            ANNOUNCEMENTS.insert(0, {"title": title, "content": content, "date": "2026-08-02", "author": session.get('user')})
            flash('Announcement published!', 'success')
    return render_template('teacher_dashboard.html', students=STUDENTS, announcements=ANNOUNCEMENTS)

@app.route('/dashboard/admin')
def admin_dashboard():
    if session.get('role') != 'admin':
        flash('Admin authorization required.', 'danger')
        return redirect(url_for('login'))
    return render_template('admin_dashboard.html', students=STUDENTS, teachers=TEACHERS)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
